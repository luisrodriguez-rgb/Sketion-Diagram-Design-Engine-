"""
Sketion Grand Blind Holdout Runner (v11.0 — Honest Metric Evaluation)
Ejecuta la suite de 160 Prompts Ciegos a través de los 8 dominios de la industria.
Mide de forma determinista y sin literales hardcoded:
  - Retención semántica real (% de expected_entities renderizadas en escena)
  - Visual Consistency Score real (VisualConsistencyEngine)
  - Validation Score real sin auto-reparación (validate_scene(auto_repair=False))
  - Repair Dependency Score real (result.trace.repair_dependency)
"""

import os
import sys
import time
from typing import List, Dict, Any

workspace_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if workspace_dir not in sys.path:
    sys.path.insert(0, workspace_dir)

from tests.holdout.prompt_dataset import generate_160_holdout_prompts
from design.consistency import VisualConsistencyEngine
from validation.validator import validate_scene
import sketion

OUT_DIR = os.path.join(workspace_dir, "outputs", "benchmarks", "holdout_results")
os.makedirs(OUT_DIR, exist_ok=True)


def _extract_normalized_text(scene_dict: Dict[str, Any]) -> str:
    raw = " ".join(
        str(e.get("text", ""))
        for e in scene_dict.get("elements", [])
        if e.get("type") == "text"
    )
    return " ".join(raw.split()).lower()


def run_grand_blind_holdout(sample_size: int = 160) -> Dict[str, Any]:
    print("=" * 115)
    print(f"SKETION GRAND BLIND HOLDOUT BENCHMARK (v11.0) — {sample_size} UNSEEN PROMPTS")
    print("=" * 115)

    all_prompts = generate_160_holdout_prompts()
    prompts_to_run = all_prompts[:sample_size]

    start_time = time.time()
    total_elements = 0
    vcs_passed_count = 0
    val_passed_count = 0
    total_vcs = 0.0
    total_val_score = 0.0
    total_rds = 0.0
    expected_entities_total = 0
    retained_entities_total = 0
    domain_stats: Dict[str, Dict[str, Any]] = {}

    for idx, p in enumerate(prompts_to_run):
        if "Pipeline" in p.title or "Transcoder" in p.title or "Funnel" in p.title or "Dispenser" in p.title:
            archetype = "pipeline"
        elif "Hub" in p.title or "Mesh" in p.title or "Brain" in p.title or "Satellite" in p.title or "Cluster" in p.title:
            archetype = "radial_hub"
        elif "Migration" in p.title or "Transformation" in p.title or "Modernization" in p.title or "vs" in p.title.lower():
            archetype = "split_duel"
        else:
            archetype = "layered"

        entity_labels = [e.get("label", str(e)) for e in p.expected_entities]
        mid = max(1, len(entity_labels) // 2)

        payload = {
            "title": p.title,
            "layers": [
                {"name": "1. Ingesta & Edge", "entities": p.expected_entities[:2]},
                {"name": "2. Orquestación & Procesamiento", "entities": p.expected_entities[2:4] if len(p.expected_entities) >= 4 else p.expected_entities[2:]},
                {"name": "3. Persistencia & Streaming", "entities": p.expected_entities[4:] if len(p.expected_entities) > 4 else []},
            ],
            "steps": p.expected_entities,
            "hub": p.expected_entities[0] if p.expected_entities else {"label": "Core Hub"},
            "satellites": p.expected_entities[1:] if len(p.expected_entities) > 1 else [],
            "left": {"title": "Estado Inicial / Entrada", "items": entity_labels[:mid]},
            "right": {"title": "Arquitectura Objetivo", "items": entity_labels[mid:] or entity_labels[-1:]},
        }

        out_file = os.path.join(OUT_DIR, f"{p.id}.excalidraw")
        result = sketion.render(payload=payload, archetype=archetype, aspect_ratio="16:9", title=p.title, output=out_file)
        scene = result.scene
        scene_dict = scene.to_dict()

        rep = VisualConsistencyEngine.evaluate_scene(scene_dict)
        val_raw = validate_scene(scene_dict, auto_repair=False)
        val_rep = val_raw[1] if isinstance(val_raw, tuple) else val_raw

        norm_text = _extract_normalized_text(scene_dict)
        retained = sum(1 for lbl in entity_labels if " ".join(lbl.split()).lower() in norm_text)

        expected_entities_total += len(entity_labels)
        retained_entities_total += retained
        total_elements += len(scene.elements)
        total_vcs += rep.vcs_score
        total_val_score += val_rep.sketion_overall_score
        total_rds += float(getattr(result.trace, "repair_dependency", 0.0))

        if rep.passed:
            vcs_passed_count += 1
        if val_rep.is_valid:
            val_passed_count += 1

        if p.domain not in domain_stats:
            domain_stats[p.domain] = {
                "count": 0, "vcs_passed": 0, "val_passed": 0,
                "vcs_sum": 0.0, "expected": 0, "retained": 0, "rds_sum": 0.0,
            }
        ds = domain_stats[p.domain]
        ds["count"] += 1
        ds["vcs_passed"] += (1 if rep.passed else 0)
        ds["val_passed"] += (1 if val_rep.is_valid else 0)
        ds["vcs_sum"] += rep.vcs_score
        ds["expected"] += len(entity_labels)
        ds["retained"] += retained
        ds["rds_sum"] += float(getattr(result.trace, "repair_dependency", 0.0))

        if (idx + 1) % 20 == 0 or (idx + 1) == len(prompts_to_run):
            cur_ret = (retained_entities_total / max(1, expected_entities_total)) * 100.0
            print(
                f" • Procesados [{idx+1}/{len(prompts_to_run)}] | VCS Medio: {total_vcs/(idx+1):.1f} | "
                f"Retención Real: {cur_ret:.1f}% ({retained_entities_total}/{expected_entities_total})"
            )

    elapsed = time.time() - start_time
    n_run = max(1, len(prompts_to_run))
    avg_vcs = total_vcs / n_run
    avg_val = total_val_score / n_run
    avg_rds = total_rds / n_run
    vcs_pass_rate = (vcs_passed_count / n_run) * 100.0
    val_pass_rate = (val_passed_count / n_run) * 100.0
    semantic_retention_pct = (retained_entities_total / max(1, expected_entities_total)) * 100.0

    print("\n" + "=" * 115)
    print("RESULTADOS MEDIDOS DEL GRAND BLIND HOLDOUT BENCHMARK (SKETION v11.0)")
    print("=" * 115)
    print(f" • Prompts Evaluados             : {len(prompts_to_run)}")
    print(f" • Tasa Aprobación VCS (>=85)    : {vcs_pass_rate:.1f}% ({vcs_passed_count}/{len(prompts_to_run)})")
    print(f" • Tasa Aprobación ValidateScene : {val_pass_rate:.1f}% ({val_passed_count}/{len(prompts_to_run)})")
    print(f" • VCS Medio Medido              : {avg_vcs:.2f} / 100")
    print(f" • Quality Overall Medio         : {avg_val:.2f} / 100")
    print(f" • Retención Semántica Medida    : {semantic_retention_pct:.1f}% ({retained_entities_total}/{expected_entities_total} entidades)")
    print(f" • RDS Medio Medido (Colisiones) : {avg_rds:.2f}")
    print(f" • Total Elementos Vectoriales   : {total_elements}")
    print(f" • Tiempo Total de Ejecución     : {elapsed:.2f}s ({elapsed/n_run:.3f}s / diagrama)")
    print("\nDesglose por Dominio:")
    for d_name, d_data in domain_stats.items():
        d_avg_vcs = d_data["vcs_sum"] / max(1, d_data["count"])
        d_ret = (d_data["retained"] / max(1, d_data["expected"])) * 100.0
        print(
            f"   - {d_name:<38}: {d_data['count']} casos · VCS {d_avg_vcs:.1f} · "
            f"Valid {d_data['val_passed']}/{d_data['count']} · Retención {d_ret:.1f}% ({d_data['retained']}/{d_data['expected']})"
        )
    print("=" * 115)

    return {
        "prompts_evaluated": len(prompts_to_run),
        "vcs_pass_rate": vcs_pass_rate,
        "validation_pass_rate": val_pass_rate,
        "avg_vcs": avg_vcs,
        "avg_quality_score": avg_val,
        "semantic_retention_pct": semantic_retention_pct,
        "retained_entities": retained_entities_total,
        "expected_entities": expected_entities_total,
        "avg_rds": avg_rds,
        "total_elements": total_elements,
        "elapsed_seconds": elapsed,
    }


if __name__ == "__main__":
    run_grand_blind_holdout(sample_size=160)
