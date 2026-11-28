"""
Sketion Engine vs. Naive Flat-Box Baseline — Objective Comparative Benchmark (v11.0)
Evalúa 50 prompts reales comparando la escena generada por Sketion frente a un
baseline real construido con cajas rectangulares planas uniformes en fila única,
ejecutando exactamente los mismos evaluadores reales sobre ambas escenas:
  1. VisualConsistencyEngine (VCS real)
  2. validate_scene(auto_repair=False) (Quality Score & Valid Gate real)
  3. DiversityJudge (similitud de plantilla / polimorfismo real)
  4. Retención semántica medida sobre el texto renderizado
"""

import os
import sys
import random
from typing import Dict, Any, List, Tuple

workspace_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if workspace_dir not in sys.path:
    sys.path.insert(0, workspace_dir)

from tests.holdout.prompt_dataset import generate_160_holdout_prompts
from design.consistency import VisualConsistencyEngine
from validation.validator import validate_scene
from composition.composition_patterns import CompositionPattern
from composition.diversity_judge import DiversityJudge
from semantic.content_model import ContentModel, SystemNodeSpec
from render.excalidraw_builder import ExcalidrawScene
import sketion

OUT_DIR = os.path.join(workspace_dir, "outputs", "benchmarks", "comparative_results")
os.makedirs(OUT_DIR, exist_ok=True)


def _build_flat_box_baseline(title: str, entities: List[Dict[str, Any]]) -> ExcalidrawScene:
    """Construye una escena baseline real con rectángulos blancos planos uniformes en una sola fila."""
    scene = ExcalidrawScene(roughness=0, bg_color="#FFFFFF")
    fid = scene.add_frame(title, 20.0, 20.0, 1440.0, 420.0)
    scene.add_text(45.0, 40.0, title, font_size=18, font_family=2, color="#0F172A", frame_id=fid)

    n = max(1, len(entities))
    gap = 20.0
    box_w = max(170.0, (1340.0 - (n - 1) * gap) / n)
    for i, ent in enumerate(entities):
        lbl = ent.get("label", str(ent))
        bx = 45.0 + i * (box_w + gap)
        scene.add_bound_card(
            bx, 130.0, box_w, 95.0,
            lbl,
            bg="#FFFFFF",
            stroke="#94A3B8",
            text_color="#0F172A",
            font_size=12,
            font_family=2,
            align="center",
            stroke_w=1.2,
            frame_id=fid,
        )
    return scene


def _measure_scene(
    scene: ExcalidrawScene,
    title: str,
    entities: List[Dict[str, Any]],
) -> Dict[str, float]:
    scene_dict = scene.to_dict()
    elems = scene_dict.get("elements", [])

    vcs_rep = VisualConsistencyEngine.evaluate_scene(scene_dict)
    val_raw = validate_scene(scene_dict, auto_repair=False)
    val_rep = val_raw[1] if isinstance(val_raw, tuple) else val_raw

    cm = ContentModel(title=title, goal=title, domain="software")
    for i, ent in enumerate(entities):
        cm.systems.append(SystemNodeSpec(id=f"n_{i}", label=ent.get("label", str(ent))))

    rects = sum(1 for e in elems if e.get("type") == "rectangle" and float(e.get("height", 0)) > 25.0)
    ellipses = sum(1 for e in elems if e.get("type") == "ellipse")
    diamonds = sum(1 for e in elems if e.get("type") == "diamond")
    arrows = sum(1 for e in elems if e.get("type") in ("arrow", "line"))
    images = sum(1 for e in elems if e.get("type") == "image")
    total_shapes = max(1, rects + ellipses + diamonds)
    distinct_prims = sum([
        1 if rects else 0,
        1 if ellipses else 0,
        1 if diamonds else 0,
        1 if arrows else 0,
        1 if images else 0,
    ])
    div_rep = DiversityJudge.evaluate(
        pattern=CompositionPattern.LAYERED_ARCHITECTURE,
        content=cm,
        scene=scene,
        card_count=rects,
        total_shapes=total_shapes,
        connector_count=arrows,
        distinct_primitives=distinct_prims,
    )

    norm_text = " ".join(
        " ".join(str(e.get("text", "")).split()).lower()
        for e in elems
        if e.get("type") == "text"
    )
    retained = sum(
        1 for ent in entities
        if " ".join(str(ent.get("label", str(ent))).split()).lower() in norm_text
    )
    retention_pct = (retained / max(1, len(entities))) * 100.0

    # Escala de diversidad real (100 - template_similarity_score + bono si pasa gate)
    structural_diversity = max(0.0, min(100.0, 100.0 - div_rep.template_similarity_score + (35.0 if div_rep.is_valid else 0.0)))

    return {
        "vcs_score": float(vcs_rep.vcs_score),
        "vcs_passed": 100.0 if vcs_rep.passed else 0.0,
        "quality_score": float(val_rep.sketion_overall_score),
        "validation_passed": 100.0 if val_rep.is_valid else 0.0,
        "diversity_passed": 100.0 if div_rep.is_valid else 0.0,
        "structural_diversity": float(structural_diversity),
        "semantic_retention": float(retention_pct),
        "distinct_primitives": float(distinct_prims),
    }


def run_comparative_benchmark(sample_size: int = 50) -> Dict[str, Any]:
    print("=" * 115)
    print(f"SKETION ENGINE vs NAIVE FLAT-BOX BASELINE — MEASURED BENCHMARK ({sample_size} CASOS)")
    print("=" * 115)

    all_prompts = generate_160_holdout_prompts()
    random.seed(42)
    selected_prompts = random.sample(all_prompts, sample_size)

    metric_keys = [
        "vcs_score",
        "vcs_passed",
        "quality_score",
        "validation_passed",
        "diversity_passed",
        "structural_diversity",
        "semantic_retention",
        "distinct_primitives",
    ]
    sk_totals = {k: 0.0 for k in metric_keys}
    base_totals = {k: 0.0 for k in metric_keys}

    sketion_wins = 0
    baseline_wins = 0
    ties = 0

    for p in selected_prompts:
        payload = {
            "title": p.title,
            "layers": [
                {"name": "1. Entrada & Edge", "entities": p.expected_entities[:2]},
                {"name": "2. Core & Orquestación", "entities": p.expected_entities[2:4] if len(p.expected_entities) >= 4 else p.expected_entities[2:]},
                {"name": "3. Persistencia", "entities": p.expected_entities[4:] if len(p.expected_entities) > 4 else []},
            ],
        }
        out_sketion = os.path.join(OUT_DIR, f"sketion_{p.id}.excalidraw")
        res_sketion = sketion.render(payload=payload, archetype="layered", aspect_ratio="16:9", title=p.title, output=out_sketion)

        baseline_scene = _build_flat_box_baseline(p.title, p.expected_entities)

        sk_m = _measure_scene(res_sketion.scene, p.title, p.expected_entities)
        bs_m = _measure_scene(baseline_scene, p.title, p.expected_entities)

        for k in metric_keys:
            sk_totals[k] += sk_m[k]
            base_totals[k] += bs_m[k]

        sk_agg = sk_m["vcs_score"] + sk_m["quality_score"] + sk_m["structural_diversity"] + sk_m["semantic_retention"]
        bs_agg = bs_m["vcs_score"] + bs_m["quality_score"] + bs_m["structural_diversity"] + bs_m["semantic_retention"]
        if sk_agg > bs_agg + 10.0:
            sketion_wins += 1
        elif bs_agg > sk_agg + 10.0:
            baseline_wins += 1
        else:
            ties += 1

    n = max(1, sample_size)
    print("\n" + "=" * 115)
    print("RESULTADOS MEDIDOS CON EVALUADORES REALES (SKETION vs FLAT-BOX BASELINE)")
    print("=" * 115)
    print(f"{'MÉTRICA MEDIDA':<34} | {'FLAT-BOX BASELINE':<20} | {'SKETION ENGINE':<20} | {'DELTA':<10}")
    print("-" * 115)
    for k in metric_keys:
        bs_val = base_totals[k] / n
        sk_val = sk_totals[k] / n
        delta = sk_val - bs_val
        sign = "+" if delta >= 0 else ""
        label = k.replace("_", " ").title()
        print(f"{label:<34} | {bs_val:>8.2f}            | {sk_val:>8.2f}            | {sign}{delta:>6.2f}")

    print("=" * 115)
    print(f" Victorias Objetivas Sketion  : {sketion_wins}/{n} ({(sketion_wins/n)*100:.1f}%)")
    print(f" Victorias Flat-Box Baseline  : {baseline_wins}/{n} ({(baseline_wins/n)*100:.1f}%)")
    print(f" Empates Técnicos             : {ties}/{n} ({(ties/n)*100:.1f}%)")
    print("=" * 115)

    return {
        "sample_size": sample_size,
        "sketion_wins": sketion_wins,
        "baseline_wins": baseline_wins,
        "ties": ties,
        "sketion_avg": {k: sk_totals[k] / n for k in metric_keys},
        "baseline_avg": {k: base_totals[k] / n for k in metric_keys},
    }


if __name__ == "__main__":
    run_comparative_benchmark(sample_size=50)
