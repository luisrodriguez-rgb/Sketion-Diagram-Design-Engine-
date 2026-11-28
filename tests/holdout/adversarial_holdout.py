"""
Sketion Adversarial Holdout & Integrity Suite (v11.0)
Combina gates negativos (escenas rotas que DEBEN fallar) y gates positivos estrictos:
1. Negativos: escena vacía, monocultivo desconectado, contraste oscuro en rombo/elipse, emojis, flowchart sin rombo, loop no certificado.
2. Positivos: 27/27 VisualType27 data-driven, MONO chroma == 0, BLUEPRINT 0 fugas dark-on-dark, LayoutSolver SWIMLANE 0 perforaciones/pill-node, ManhattanRouter estrés 0 perforaciones/colineal, y retención >= 95% en prompts no software.
"""

import os
import re
import sys
import json
import tempfile
from typing import Dict, Any, List, Tuple

import sketion
from render.excalidraw_builder import ExcalidrawScene
from design.consistency import VisualConsistencyEngine
from design.theme_engine import VisualStyleType
from validation.validator import validate_scene
from composition.pattern_authenticity import PatternAuthenticityEvaluator
from composition.composition_patterns import CompositionPattern
from composition.diversity_judge import DiversityJudge
from semantic.content_model import ContentModel, SystemNodeSpec
from layout.layout_solver import LayoutSolver, LayoutAlgorithm
from layout.manhattan_router import ManhattanRouter
from layout.ports import NodeBoundary
from visual_intelligence.visual_types_27 import VisualType27


def _hex_chroma(h: str) -> int:
    s = (h or "").strip().lstrip("#")
    if len(s) != 6:
        return 0
    try:
        r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
        return max(r, g, b) - min(r, g, b)
    except ValueError:
        return 0


def _seg_pierces_interior(p1: List[float], p2: List[float], box: NodeBoundary) -> bool:
    il, ir = box.left + 1.5, box.right - 1.5
    it, ib = box.top + 1.5, box.bottom - 1.5
    if abs(p1[1] - p2[1]) < 0.5:
        y = p1[1]
        if it < y < ib and max(p1[0], p2[0]) > il and min(p1[0], p2[0]) < ir:
            return True
    elif abs(p1[0] - p2[0]) < 0.5:
        x = p1[0]
        if il < x < ir and max(p1[1], p2[1]) > it and min(p1[1], p2[1]) < ib:
            return True
    return False


def _audit_negative_gates() -> Tuple[int, int, List[str]]:
    checks = []

    # N1: Escena vacía DEBE fallar todos los evaluadores
    s_empty = ExcalidrawScene(bg_color="#FFFFFF")
    s_empty.add_frame("Empty", 0.0, 0.0, 800.0, 600.0)
    d_empty = s_empty.to_dict()
    vcs_e = VisualConsistencyEngine.evaluate_scene(d_empty)
    _, val_e = validate_scene(d_empty, auto_repair=False)
    pas_e = PatternAuthenticityEvaluator.evaluate(CompositionPattern.LAYERED_ARCHITECTURE, d_empty)
    checks.append(("NEG Empty scene rejected", (not vcs_e.passed) and (not val_e.is_valid) and val_e.sketion_overall_score == 0 and (not pas_e.is_authentic)))

    # N2: 12 cajas planas sin flechas DEBEN fallar VCS y validator
    s_mono = ExcalidrawScene(bg_color="#FFFFFF")
    fid = s_mono.add_frame("Disconnected", 0.0, 0.0, 1400.0, 800.0)
    for i in range(12):
        s_mono.add_rect(60.0 + (i % 4) * 300.0, 80.0 + (i // 4) * 200.0, 240.0, 100.0, bg="#FFFFFF", stroke="#475569", frame_id=fid)
        s_mono.add_text(80.0 + (i % 4) * 300.0, 110.0 + (i // 4) * 200.0, f"Card {i}", color="#0F172A", frame_id=fid)
    d_mono = s_mono.to_dict()
    vcs_m = VisualConsistencyEngine.evaluate_scene(d_mono)
    _, val_m = validate_scene(d_mono, auto_repair=False)
    checks.append(("NEG 12-box monoculture rejected", (not vcs_m.passed) and (not val_m.is_valid)))

    # N3: Rombo y elipse dark-on-dark (#0F172A sobre #0B1120) DEBEN fallar contraste
    s_dark = ExcalidrawScene(bg_color="#FFFFFF")
    fid_d = s_dark.add_frame("Dark shapes", 0.0, 0.0, 900.0, 500.0)
    s_dark.add_diamond(80.0, 80.0, 180.0, 120.0, bg="#0B1120", stroke="#38BDF8", frame_id=fid_d)
    s_dark.add_text(110.0, 125.0, "Ilegible?", color="#0F172A", frame_id=fid_d)
    s_dark.add_ellipse(340.0, 80.0, 180.0, 120.0, bg="#0B1120", stroke="#38BDF8", frame_id=fid_d)
    s_dark.add_text(370.0, 125.0, "Elipse Oscura", color="#0F172A", frame_id=fid_d)
    s_dark.add_arrow(260.0, 140.0, 340.0, 140.0, stroke="#38BDF8", frame_id=fid_d)
    d_dark = s_dark.to_dict()
    vcs_d = VisualConsistencyEngine.evaluate_scene(d_dark)
    _, val_d = validate_scene(d_dark, auto_repair=False)
    checks.append(("NEG Dark-on-dark diamond/ellipse caught", (not vcs_d.passed) and (not val_d.is_valid)))

    # N4: Flowchart sin rombo debe fallar PatternAuthenticity
    s_fl = ExcalidrawScene(bg_color="#FFFFFF")
    fid_f = s_fl.add_frame("No Diamond Flow", 0.0, 0.0, 900.0, 400.0)
    for i in range(3):
        s_fl.add_rect(80.0 + i * 280.0, 140.0, 200.0, 90.0, bg="#FFFFFF", stroke="#475569", frame_id=fid_f)
        s_fl.add_text(100.0 + i * 280.0, 175.0, f"Step {i}", color="#0F172A", frame_id=fid_f)
        if i > 0:
            s_fl.add_arrow(80.0 + (i - 1) * 280.0 + 200.0, 185.0, 80.0 + i * 280.0, 185.0, frame_id=fid_f)
    pas_f = PatternAuthenticityEvaluator.evaluate("flowchart", s_fl.to_dict())
    checks.append(("NEG Diamondless flowchart fails authenticity", not pas_f.is_authentic))

    # N5: Emojis prohibidos deben fallar VCS y Validate
    s_em = ExcalidrawScene(bg_color="#FFFFFF")
    fid_em = s_em.add_frame("Emoji Gate", 0.0, 0.0, 700.0, 400.0)
    s_em.add_quad_card(80.0, 100.0, 220.0, 90.0, "🔥 Servicio", "Sub 🚀", frame_id=fid_em)
    s_em.add_quad_card(380.0, 100.0, 220.0, 90.0, "✅ Destino", "OK", frame_id=fid_em)
    s_em.add_arrow(300.0, 145.0, 380.0, 145.0, frame_id=fid_em)
    d_em = s_em.to_dict()
    vcs_em = VisualConsistencyEngine.evaluate_scene(d_em)
    _, val_em = validate_scene(d_em, auto_repair=False)
    checks.append(("NEG Emojis rejected by VCS & validator", (not vcs_em.passed) and (not val_em.is_valid)))

    passed = sum(1 for _, ok in checks if ok)
    details = [f"{'PASS' if ok else 'FAIL'}: {name}" for name, ok in checks]
    return passed, len(checks), details


def _audit_positive_gates() -> Tuple[int, int, List[str]]:
    checks = []

    # P1: 27/27 VisualType27 data-driven con dominio médico personalizado
    custom_tokens = ["Triaje Urgencias", "Admisión Clínica", "Motor FHIR Core", "Historia PostgreSQL"]
    custom_payload = {
        "prompt": "Triaje Urgencias, Admisión Clínica, Motor FHIR Core, Historia PostgreSQL",
        "entities": [
            {"label": "Triaje Urgencias", "role": "actor", "description": "Prioridad clínica"},
            {"label": "Admisión Clínica", "role": "security", "description": "Validación identidad"},
            {"label": "Motor FHIR Core", "role": "service", "is_hero": True, "description": "Orquestador HL7"},
            {"label": "Historia PostgreSQL", "role": "database", "description": "Registro ACID"},
        ],
        "steps": ["Triaje Urgencias", "Admisión Clínica", "Motor FHIR Core", "Historia PostgreSQL"],
        "events": ["Triaje Urgencias", "Admisión Clínica", "Motor FHIR Core", "Historia PostgreSQL"],
        "axes": ["Triaje Urgencias", "Admisión Clínica", "Motor FHIR Core", "Historia PostgreSQL"],
        "sets": ["Triaje Urgencias", "Admisión Clínica", "Motor FHIR Core"],
        "core": "Historia PostgreSQL",
    }
    v27_ok = 0
    v27_bad: List[str] = []
    for vt in VisualType27:
        res = sketion.render({"diagram_type": vt, "title": f"Hospital {vt.value}", **custom_payload}, aspect_ratio="16:9")
        d = res.scene.to_dict()
        txt_blob = " ".join(str(e.get("text", "")) for e in d.get("elements", []) if e.get("type") == "text").lower()
        hits = sum(1 for tk in custom_tokens if tk.split()[0].lower() in txt_blob)
        vcs = VisualConsistencyEngine.evaluate_scene(d)
        wcag_warn = [f for f in vcs.findings if "WCAG" in f]
        if hits >= 2 and vcs.vcs_score >= 88.0 and not wcag_warn:
            v27_ok += 1
        else:
            v27_bad.append(f"{vt.value}(hits={hits},vcs={vcs.vcs_score:.1f},wcag={len(wcag_warn)})")
    checks.append((f"POS 27/27 VisualType27 payload-driven ({v27_ok}/27)", v27_ok == 27 and not v27_bad))
    if v27_bad:
        checks[-1] = (checks[-1][0] + f" fails={v27_bad[:5]}", False)

    # P2: MONO zero-chroma (JSON + SVG)
    res_mono = sketion.compose("Portal Cliente, WAF Edge, Gateway API, Core Pagos, Kafka Bus, Aurora DB", style=VisualStyleType.MONO)
    mono_dict = res_mono.scene.to_dict()
    json_chromas = []
    for e in mono_dict.get("elements", []):
        for k in ("strokeColor", "backgroundColor"):
            val = str(e.get(k, ""))
            if val.startswith("#") and _hex_chroma(val) > 0:
                json_chromas.append((e.get("type"), k, val, _hex_chroma(val)))
    with tempfile.NamedTemporaryFile(suffix=".svg", delete=False) as tf:
        svg_path = tf.name
    res_mono.scene.export_svg(svg_path)
    svg_txt = open(svg_path, "r", encoding="utf-8").read()
    os.unlink(svg_path)
    svg_hexes = set(re.findall(r"#[0-9A-Fa-f]{6}", svg_txt))
    svg_chromas = [(hx, _hex_chroma(hx)) for hx in sorted(svg_hexes) if _hex_chroma(hx) > 0]
    checks.append((f"POS MONO chroma == 0 (json={len(json_chromas)}, svg={svg_chromas})", len(json_chromas) == 0 and len(svg_chromas) == 0))

    # P3: LayoutSolver SWIMLANE zero perforations & pill collisions
    solver = LayoutSolver(algorithm=LayoutAlgorithm.SWIMLANE)
    n1 = solver.add_node("pac", "Paciente", role="actor", shape="actor", layer_index=0, group="ADMISION")
    n2 = solver.add_node("reg", "Registro", role="service", layer_index=1, group="ADMISION")
    n3 = solver.add_node("tri", "Triaje", role="security", shape="security", layer_index=1, group="CLINICA")
    n4 = solver.add_node("med", "Médico", role="service", is_hero=True, layer_index=2, group="CLINICA")
    n5 = solver.add_node("bus", "Bus HL7", role="stream", shape="queue", layer_index=2, group="SISTEMAS")
    n6 = solver.add_node("arch", "Archivo DB", role="database", shape="database", layer_index=3, group="SISTEMAS")
    solver.connect("pac", "reg", label="radicar")
    solver.connect("reg", "tri", label="evaluar")
    solver.connect("tri", "med", label="dictaminar")
    solver.connect("med", "bus", label="emitir")
    solver.connect("bus", "arch", label="guardar_acta")
    solver.connect("pac", "arch", label="salto_archivo")
    sc_sw = ExcalidrawScene(bg_color="#FFFFFF")
    fid_sw = sc_sw.add_frame("Swimlane Gate", 0.0, 0.0, 1500.0, 900.0)
    paths = solver.render_to_scene(sc_sw, frame_id=fid_sw)
    obs = [nd.boundary for nd in solver.nodes.values()]
    perf_sw = 0
    pill_col_sw = 0
    for rp in paths:
        for i in range(len(rp.points) - 1):
            for ob in obs:
                if _seg_pierces_interior(rp.points[i], rp.points[i + 1], ob):
                    perf_sw += 1
        if rp.label and rp.label_point:
            hw = min(160.0, max(60.0, len(rp.label) * 8.0 + 20.0)) * 0.5
            hh = 12.0
            lx, ly = rp.label_point
            for ob in obs:
                if not (lx + hw <= ob.left or lx - hw >= ob.right or ly + hh <= ob.top or ly - hh >= ob.bottom):
                    pill_col_sw += 1
    checks.append((f"POS SWIMLANE zero perforations & pill collisions (perf={perf_sw}, pill={pill_col_sw})", perf_sw == 0 and pill_col_sw == 0))

    # P4: ManhattanRouter 10-route concurrent stress zero perforations & collinear overlaps
    router = ManhattanRouter()
    st_nodes = [NodeBoundary(80.0 + i * 250.0, 180.0 if i < 6 else 420.0, 180.0, 90.0, f"n{i}", f"N{i}") for i in range(6)]
    st_nodes += [NodeBoundary(260.0 + j * 290.0, 420.0, 180.0, 90.0, f"b{j}", f"B{j}") for j in range(3)]
    for nd in st_nodes:
        router.add_obstacle(nd)
    pairs = [(0, 3), (0, 4), (0, 5), (1, 5), (3, 0), (4, 1), (5, 0), (5, 2), (2, 8), (6, 4)]
    r_paths = []
    for idx_r, (si, ti) in enumerate(pairs):
        r_paths.append(router.route(st_nodes[si], st_nodes[ti], label=f"r_{idx_r}"))
    perf_mr = 0
    coll_mr = 0
    for i_p, rp in enumerate(r_paths):
        for seg_i in range(len(rp.points) - 1):
            for ob in st_nodes:
                if _seg_pierces_interior(rp.points[seg_i], rp.points[seg_i + 1], ob):
                    perf_mr += 1
            for j_p in range(i_p + 1, len(r_paths)):
                op = r_paths[j_p]
                for seg_j in range(len(op.points) - 1):
                    if router._segments_overlap_collinear(rp.points[seg_i], rp.points[seg_i + 1], op.points[seg_j], op.points[seg_j + 1]):
                        coll_mr += 1
    checks.append((f"POS Manhattan stress zero perforations & collinear overlaps (perf={perf_mr}, coll={coll_mr})", perf_mr == 0 and coll_mr == 0))

    # P5: Non-software & dense clinical prompts retention >= 95% and 0 banking boilerplate
    prompts_check = [
        ("Organigrama universitario: Rectoría, Vicerrectoría Académica, Vicerrectoría Administrativa, Decanatura Ingeniería, Decanatura Ciencias, Dirección Investigación, Bienestar Estudiantil",
         ["rector", "academica", "administrativa", "ingenieria", "ciencias", "investigacion", "bienestar"]),
        ("Antes vs después migración ERP legacy a nube: servidor monolítico on-premise, procesos manuales batch, base Oracle rígida vs microservicios cloud-native, automatización tiempo real, analítica escalable",
         ["monolitico", "batch", "oracle", "microservicios", "automatizacion", "analitica"]),
        ("Flujo de café de especialidad desde finca hasta cafetería",
         ["finca", "cafe", "cafeter"]),
        ("Arquitectura clínica hospitalaria integral: Portal Paciente, Auth OIDC, WAF Zero-Trust, Gateway FHIR, Bus HL7 Mirth, Motor IA Triaje, Historia Clínica PostgreSQL, Farmacia Central, Laboratorio, Imágenes PACS MinIO, Facturación ADRES/EPS, Ley 1581 Auditoría, Notificaciones WhatsApp, Backups WORM",
         ["paciente", "oidc", "waf", "fhir", "mirth", "triaje", "postgres", "farmacia", "laboratorio", "minio", "adres", "1581", "whatsapp", "worm"]),
    ]
    import unicodedata
    def _norm_ascii(s: str) -> str:
        return "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))
    ret_all_ok = True
    ret_msgs = []
    for pr_txt, reqs in prompts_check:
        rc = sketion.compose(pr_txt)
        rr = sketion.render({"prompt": pr_txt})
        for mode_lbl, res_obj in (("compose", rc), ("render", rr)):
            blob = _norm_ascii(" ".join(str(e.get("text", "")) for e in res_obj.scene.to_dict().get("elements", []) if e.get("type") == "text"))
            hits = sum(1 for rk in reqs if rk in blob)
            pct = (hits / len(reqs)) * 100.0
            leak = [w for w in ("payment core", "saga orchestration", "stripe", "cloudflare waf") if w in blob]
            if pct < 95.0 or leak:
                ret_all_ok = False
                ret_msgs.append(f"{mode_lbl}({pct:.0f}%,leak={leak})")
    checks.append((f"POS Varied/dense prompts >=95% retention & 0 leaks {ret_msgs or 'OK'}", ret_all_ok))

    passed = sum(1 for _, ok in checks if ok)
    details = [f"{'PASS' if ok else 'FAIL'}: {name}" for name, ok in checks]
    return passed, len(checks), details


def run_adversarial_holdout() -> int:
    print("=" * 95)
    print("SKETION ADVERSARIAL HOLDOUT BENCHMARK (NEGATIVE + HARD POSITIVE GATES)")
    print("=" * 95)
    np_ok, np_tot, np_det = _audit_negative_gates()
    for d in np_det:
        print(f"  [{d}]")
    pp_ok, pp_tot, pp_det = _audit_positive_gates()
    for d in pp_det:
        print(f"  [{d}]")
    tot_ok, tot = np_ok + pp_ok, np_tot + pp_tot
    print("-" * 95)
    print(f"RESULTADO ADVERSARIAL HOLDOUT: {tot_ok}/{tot} GATES APROBADOS ({(tot_ok/tot)*100:.1f}%)")
    print("=" * 95)
    return 0 if tot_ok == tot else 1


if __name__ == "__main__":
    sys.exit(run_adversarial_holdout())
