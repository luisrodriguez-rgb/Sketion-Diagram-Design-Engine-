"""
Sketion E2E Regression & Continuous Integration Test Suite (v10.0 GA)
Verifica integralmente todas las capas de inteligencia de Sketion:
1. Vector Iconography & Zero Emojis Compliance
2. Brand Registry (46+ Brands)
3. Semantic Morphological Shapes (Cylinders, Pipes, WAF, Pills, Diamonds)
4. Visual Matrix & 4 Spatial Archetypes (Layered, Pipeline, Radial Hub, Split Duel)
5. Design System Tokens & Component Registry
6. Visual Consistency Engine & VCS Score (>= 90/100)
7. Adaptive Aspect Ratios (16:9, 4:3, 1:1, 3:4)
8. Visual Language Engine (4 Dialects)
9. Explainability Engine (`result.explain()`)
10. Export Intelligence (SVG & Excalidraw)
"""

import os
import sys
import json
import time

workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, workspace_dir)

import sketion
from visual_intelligence.iconography import SemanticIconRegistry
from visual_intelligence.brand_registry import BrandRegistry
from visual_intelligence.semantic_shapes import SemanticShapeClassifier, SemanticShapeType
from visual_intelligence.visual_language import VisualLanguageEngine, VisualLanguageDialect
from design import ComponentRegistry, ImportanceLevel, AudienceProfile
from design.theme_engine import VisualStyleType
from visual_intelligence.visual_types_27 import VisualType27
from export import export_scene

OUT_DIR = os.path.join(workspace_dir, "tests", "artifacts", "pruebas_v7", "ci_artifacts")
os.makedirs(OUT_DIR, exist_ok=True)


def run_full_ci_suite():
    print("=" * 115)
    print(f"🚀 SKETION {sketion.__version__} — E2E REGRESSION & CONTINUOUS INTEGRATION CERTIFICATION")
    print("=" * 115)

    start_time = time.time()
    tests_run = 0
    tests_passed = 0

    def assert_test(name: str, condition: bool, detail: str = ""):
        nonlocal tests_run, tests_passed
        tests_run += 1
        if condition:
            tests_passed += 1
            print(f"  ✅ [PASS] {name} {detail}")
        else:
            print(f"  ❌ [FAIL] {name} {detail}")
            raise AssertionError(f"Fallo en prueba: {name} - {detail}")

    # TEST 1: Icon Registry & Zero Emojis
    print("\n • [1/10] Verificando Iconografía Vectorial Pura (0 Emojis)...")
    icons = SemanticIconRegistry.list_icons()
    assert_test("Icon Count >= 150", len(icons) >= 150, f"({len(icons)} iconos registrados)")
    assert_test("Icon Database Resolve", SemanticIconRegistry.resolve_icon("postgres database") == "database")
    assert_test("Icon Shield Resolve", SemanticIconRegistry.resolve_icon("firewall waf perimeter") == "shield")

    # TEST 2: Brand Registry
    print("\n • [2/10] Verificando Brand Registry (46+ Tecnologías)...")
    b_pg = BrandRegistry.match_brand("Aurora PostgreSQL")
    assert_test("Match PostgreSQL", b_pg is not None and "PostgreSQL" in b_pg.display_name)
    b_kf = BrandRegistry.match_brand("Kafka Cluster")
    assert_test("Match Kafka", b_kf is not None and "Kafka" in b_kf.display_name)
    b_st = BrandRegistry.match_brand("Stripe Payments")
    assert_test("Match Stripe", b_st is not None and "Stripe" in b_st.display_name)

    # TEST 3: Semantic Morphological Shapes
    print("\n • [3/10] Verificando Clasificador Morfológico de Formas...")
    sh_db = SemanticShapeClassifier.classify_entity("Postgres DB")
    assert_test("Shape Database Cylinder", sh_db.shape_type == SemanticShapeType.DATABASE_CYLINDER)
    sh_pipe = SemanticShapeClassifier.classify_entity("Kafka Event Queue")
    assert_test("Shape Streaming Pipe", sh_pipe.shape_type == SemanticShapeType.STREAMING_PIPE)
    sh_waf = SemanticShapeClassifier.classify_entity("Cloudflare WAF Firewall")
    assert_test("Shape Security Barrier", sh_waf.shape_type == SemanticShapeType.SECURITY_BARRIER)

    # TEST 4: Design System & Component Registry
    print("\n • [4/10] Verificando Design System Tokens & Component Registry...")
    comp_hero = ComponentRegistry.resolve("Core Settlement", role="service", importance=ImportanceLevel.HERO)
    assert_test("Hero Component Token", comp_hero.is_hero is True and comp_hero.badge == "HERO CORE")
    comp_exec = ComponentRegistry.resolve("Data Warehouse", role="database", audience=AudienceProfile.EXECUTIVE)
    assert_test("Executive Audience Adaptation", comp_exec.shape_type == SemanticShapeType.DATABASE_CYLINDER)

    # TEST 5: Visual Language Dialects
    print("\n • [5/10] Verificando Visual Language Engine (4 Dialectos)...")
    theme_exec = VisualLanguageEngine.resolve_theme(audience="CEO")
    assert_test("Theme Executive Strategy", theme_exec.dialect == VisualLanguageDialect.EXECUTIVE_STRATEGY)
    theme_sec = VisualLanguageEngine.resolve_theme(audience="Auditor", domain_hint="Zero-Trust HIPAA")
    assert_test("Theme Security Compliance", theme_sec.dialect == VisualLanguageDialect.SECURITY_COMPLIANCE)

    # TEST 6: Visual Matrix (All 4 Spatial Archetypes)
    print("\n • [6/10] Verificando Renderizado de los 4 Arquetipos Espaciales...")
    test_payload = {
        "title": "Fintech Clearinghouse",
        "layers": [
            {"name": "Ingesta", "entities": [{"label": "Cloudflare WAF", "role": "security"}, {"label": "Web Client", "role": "actor"}]},
            {"name": "Core", "entities": [{"label": "Payment Saga Core", "role": "service", "is_hero": True}]},
            {"name": "Storage", "entities": [{"label": "PostgreSQL", "role": "database"}, {"label": "Kafka", "role": "stream"}]}
        ],
        "steps": [{"label": "Auth"}, {"label": "Saga Core", "is_hero": True}, {"label": "Settle"}],
        "hub": {"label": "Master Brain", "is_hero": True},
        "satellites": [{"label": "Stripe"}, {"label": "Postgres"}, {"label": "Kafka"}],
        "left": {"title": "Legacy", "items": ["Monolith", "Locks"]},
        "right": {"title": "Target", "items": ["Microservices", "ACID"]}
    }

    for arch in ["layered", "pipeline", "radial_hub", "split_duel"]:
        res = sketion.render(payload=test_payload, archetype=arch, aspect_ratio="16:9")
        assert_test(f"Archetype Render [{arch.upper()}]", len(res.scene.elements) > 0)

    # TEST 7: Adaptive Aspect Ratios
    print("\n • [7/10] Verificando Adaptabilidad de Ratios de Aspecto...")
    for ratio in ["16:9", "4:3", "1:1", "3:4"]:
        res_r = sketion.render(payload=test_payload, archetype="layered", aspect_ratio=ratio)
        assert_test(f"Aspect Ratio [{ratio}]", res_r.vcs_score >= 90.0, f"(VCS: {res_r.vcs_score:.1f})")

    # TEST 8: Explainability Engine
    print("\n • [8/10] Verificando Explainability Engine (result.explain())...")
    res_exp = sketion.render(payload=test_payload, archetype="auto", audience="executive")
    expl_text = res_exp.explain()
    assert_test("Explainability Output Generated", "SKETION DESIGN DECISION TRACE" in expl_text)
    assert_test("Explainability Rationale Present", "Selected Archetype" in expl_text)

    # TEST 9: Export Intelligence (SVG & Excalidraw)
    print("\n • [9/10] Verificando Export Intelligence (SVG y Excalidraw)...")
    svg_out = os.path.join(OUT_DIR, "ci_test_export.svg")
    excal_out = os.path.join(OUT_DIR, "ci_test_export.excalidraw")
    
    res_exp.export(svg_out, format="svg")
    assert_test("Export SVG File Created", os.path.exists(svg_out) and os.path.getsize(svg_out) > 500)
    res_exp.export(excal_out, format="excalidraw")
    assert_test("Export Excalidraw File Created", os.path.exists(excal_out) and os.path.getsize(excal_out) > 500)

    # TEST 10: Overall Quality & VCS Certification
    print("\n • [10/10] Verificando Métricas de Calidad Global y VCS...")
    assert_test("VCS Overall >= 93.0", res_exp.vcs_score >= 93.0, f"(Score: {res_exp.vcs_score:.1f}/100)")
    assert_test("RDS Autonomy == 0.00", res_exp.trace.repair_dependency == 0.0, "(100% Autonomía)")

    # TEST 11: sketion.compose() across diverse domains & BLUEPRINT dark theme
    print("\n • [11/15] Verificando sketion.compose() Multi-Dominio & Dark BLUEPRINT...")
    from design.theme_engine import VisualStyleType
    from composition.composition_patterns import CompositionPattern
    from composition.pattern_authenticity import PatternAuthenticityEvaluator
    from composition.diversity_judge import DiversityJudge
    from semantic.content_model import ContentModel, SystemNodeSpec
    from design.consistency import VisualConsistencyEngine
    from validation.validator import validate_scene
    from layout.layout_solver import LayoutSolver, LayoutAlgorithm
    from render.excalidraw_builder import ExcalidrawScene
    from export.miro_exporter import MiroExporter

    def _norm_texts(s_dict):
        return " ".join(" ".join(str(e.get("text", "")).split()).lower() for e in s_dict.get("elements", []) if e.get("type") == "text")

    org_res = sketion.compose("Organigrama universitario con rectoria, vicerrectoria academica, facultad de ingenieria y bienestar estudiantil", style=VisualStyleType.TECH)
    org_txt = _norm_texts(org_res.scene.to_dict())
    assert_test("compose() avoids security_barrier hijack on org chart", org_res.pattern != CompositionPattern.SECURITY_BARRIER, f"(pattern={org_res.pattern.value})")
    assert_test("compose() preserves org chart entities", all(k in org_txt for k in ("rectoria", "ingenieria", "bienestar")))

    bp_res = sketion.compose("Embudo B2B SaaS de adquisicion, activacion, retencion e ingresos recurrentes", style=VisualStyleType.BLUEPRINT)
    bp_dict = bp_res.scene.to_dict()
    bp_txt = _norm_texts(bp_dict)
    assert_test("compose(BLUEPRINT) dark canvas #0B1120", bp_dict.get("appState", {}).get("viewBackgroundColor", "").upper() == "#0B1120")
    assert_test("compose(BLUEPRINT) preserves domain entities", all(k in bp_txt for k in ("adquisicion", "activacion", "retencion")))

    # TEST 12: VisualTypes27Engine payload-aware via string
    print("\n • [12/15] Verificando VisualTypes27Engine Payload-Aware...")
    er_res = sketion.render(
        payload={"title": "Modelo ER Custom", "entities": [{"name": "Users", "fields": ["id UUID", "email VARCHAR"]}, {"name": "Orders", "fields": ["id UUID", "user_id FK"]}]},
        archetype="er_data_model",
    )
    er_txt = _norm_texts(er_res.scene.to_dict())
    assert_test("VisualType27 er_data_model renders custom tables", "users" in er_txt and "orders" in er_txt and "email" in er_txt)

    fc_res = sketion.render(
        payload={"title": "Flujo Decision", "steps": ["Solicitud", "Validar Riesgo?", "Aprobar"]},
        archetype="flowchart",
    )
    fc_dict = fc_res.scene.to_dict()
    fc_txt = _norm_texts(fc_dict)
    assert_test("VisualType27 flowchart emits diamond + custom steps", any(e.get("type") == "diamond" for e in fc_dict["elements"]) and all(k in fc_txt for k in ("solicitud", "validar riesgo", "aprobar")))

    # TEST 13: LayoutSolver (diamond, SWIMLANE, NETWORK) & ManhattanRouter obstacle bypass
    print("\n • [13/15] Verificando LayoutSolver (Swimlane, Network, Diamond) & ManhattanRouter...")
    sc_sw = ExcalidrawScene(roughness=0, bg_color="#FFFFFF")
    fid_sw = sc_sw.add_frame("CI Swimlane", 20.0, 20.0, 1400.0, 620.0)
    solver_sw = LayoutSolver(algorithm=LayoutAlgorithm.SWIMLANE)
    solver_sw.add_node("s1", "Captura Lead", group="Comercial", layer_index=0)
    solver_sw.add_node("s2", "Validacion KYC", group="Riesgo", layer_index=1, shape="diamond", width=160.0, height=110.0)
    solver_sw.add_node("s3", "Activacion Core", group="Comercial", layer_index=2, is_hero=True)
    solver_sw.connect("s1", "s2")
    solver_sw.connect("s2", "s3")
    paths_sw = solver_sw.render_to_scene(sc_sw, frame_id=fid_sw)
    assert_test("LayoutSolver SWIMLANE creates 2 real lane tracks", len(solver_sw._computed_lanes) == 2 and any(e.get("type") == "diamond" for e in sc_sw.elements))

    solver_net = LayoutSolver(algorithm=LayoutAlgorithm.NETWORK)
    for ni in range(5):
        solver_net.add_node(f"m_{ni}", f"Mesh Node {ni}", is_hero=(ni == 2))
    solver_net.solve()
    net_ys = {round(n.y, 1) for n in solver_net.nodes.values()}
    assert_test("LayoutSolver NETWORK uses multi-row mesh", len(net_ys) >= 2 and solver_net.nodes["m_0"].x != solver_net.nodes["m_1"].x)

    # TEST 14: Image embedding, SVG/Miro Export fidelity, BrandRegistry precision
    print("\n • [14/15] Verificando Imágenes, SVG/Miro Fidelity y BrandRegistry...")
    ci_tmp_dir = os.path.join(workspace_dir, "outputs", "benchmarks", "ci_artifacts")
    os.makedirs(ci_tmp_dir, exist_ok=True)
    sc_media = ExcalidrawScene(roughness=0, bg_color="#FFFFFF")
    fid_m = sc_media.add_frame("CI Media", 20.0, 20.0, 900.0, 400.0)
    logo_png = os.path.join(workspace_dir, "assets", "logo.png")
    sc_media.add_image(logo_png, 50.0, 60.0, w=80.0, h=80.0, frame_id=fid_m)
    sc_media.add_icon("shield", 160.0, 75.0, size=40.0, color="#059669", frame_id=fid_m)
    sc_media.add_bound_card(240.0, 60.0, 220.0, 28.0, "BADGE COMPACT", bg="#FEF08A", stroke="#CA8A04", font_size=11, align="center", frame_id=fid_m)
    sc_media.add_diamond(500.0, 60.0, 120.0, 80.0, frame_id=fid_m)

    svg_media = os.path.join(ci_tmp_dir, "ci_media.svg")
    miro_media = os.path.join(ci_tmp_dir, "ci_media_miro.json")
    sc_media.export_svg(svg_media)
    MiroExporter.export(sc_media.to_dict(), miro_media)
    with open(svg_media, "r", encoding="utf-8") as fm:
        svg_m_txt = fm.read()
    with open(miro_media, "r", encoding="utf-8") as fj:
        miro_m_txt = fj.read()
    assert_test("SVGExporter embeds <image> + <svg> + Inter + zero Comic Sans", ("<image " in svg_m_txt and svg_m_txt.count("<svg ") >= 2 and "Inter" in svg_m_txt and "Comic Sans" not in svg_m_txt))
    assert_test("MiroExporter exports image + rhombus + no badge->sticky_note", ('"image"' in miro_m_txt and '"rhombus"' in miro_m_txt and '"sticky_note"' not in miro_m_txt))
    assert_test("BrandRegistry LatAm precision & zero ambiguous false matches", (
        getattr(BrandRegistry.match_brand("Bancolombia API Core"), "brand_id", None) == "bancolombia"
        and BrandRegistry.match_brand("Expansion comercial en Colombia") is None
        and BrandRegistry.match_brand("Checkout de hoteleria") is None
    ))

    # TEST 15: Negative Evaluator Integrity Gate (Must reject broken scenes)
    print("\n • [15/15] Verificando Gate Negativo de Evaluadores...")
    bad_scene = ExcalidrawScene(roughness=0, bg_color="#FFFFFF")
    fid_bad = bad_scene.add_frame("🚀 PESADILLA CI", 20.0, 20.0, 900.0, 600.0)
    bad_colors = [("#FFB3BA", "#E11D48"), ("#FFDFBA", "#EA580C"), ("#FFFFBA", "#CA8A04"), ("#BAFFC9", "#16A34A"), ("#BAE1FF", "#0284C7"), ("#E2BAFF", "#9333EA")]
    bullets = "• Line 1\n• Line 2\n• Line 3\n• Line 4\n• Line 5\n• Line 6"
    for bi, (bbg, bst) in enumerate(bad_colors):
        bad_scene.add_bound_card(40.0 + bi * 90.0, 80.0 + (bi % 2) * 40.0, 240.0, 110.0, f"🔥 Box {bi}\n{bullets}", bg=bbg, stroke=bst, frame_id=fid_bad)
    bad_dict = bad_scene.to_dict()
    bad_vcs = VisualConsistencyEngine.evaluate_scene(bad_dict)
    bad_val_raw = validate_scene(bad_dict, auto_repair=False)
    bad_val = bad_val_raw[1] if isinstance(bad_val_raw, tuple) else bad_val_raw
    bad_pas = PatternAuthenticityEvaluator.evaluate(CompositionPattern.LAYERED_ARCHITECTURE, bad_dict)
    cm_bad = ContentModel(title="Bad", goal="Bad", domain="software")
    for bi in range(6):
        cm_bad.systems.append(SystemNodeSpec(id=f"b_{bi}", label=f"Box {bi}"))
    bad_div = DiversityJudge.evaluate(CompositionPattern.LAYERED_ARCHITECTURE, cm_bad, bad_scene, card_count=6, total_shapes=6, connector_count=0, distinct_primitives=1)
    assert_test("Evaluators reject broken nightmare scene (VCS/Val/PAS/Div)", (not bad_vcs.passed) and (not bad_val.is_valid) and (not bad_pas.is_authentic) and (not bad_div.is_valid), f"(VCS={bad_vcs.vcs_score:.1f}, Val={bad_val.sketion_overall_score}, PAS={bad_pas.authenticity_score:.1f}, DivSim={bad_div.template_similarity_score})")

    # TEST 16: Full 27/27 VisualTypes27 Payload Wiring
    print("\n • [16/18] Verificando Cobertura Data-Driven 27/27 en VisualTypes27...")
    v27_payload = {
        "prompt": "Admisión Clínica, Motor FHIR, Base PostgreSQL, Portal Paciente",
        "entities": [
            {"label": "Admisión Clínica", "role": "actor", "description": "Ingreso"},
            {"label": "Motor FHIR", "role": "service", "is_hero": True, "description": "Orquestador"},
            {"label": "Base PostgreSQL", "role": "database", "description": "Ledger"},
            {"label": "Portal Paciente", "role": "actor", "description": "Canal Web"},
        ],
        "steps": ["Admisión Clínica", "Motor FHIR", "Base PostgreSQL", "Portal Paciente"],
        "events": ["Admisión Clínica", "Motor FHIR", "Base PostgreSQL", "Portal Paciente"],
        "axes": ["Admisión Clínica", "Motor FHIR", "Base PostgreSQL", "Portal Paciente"],
        "sets": ["Admisión Clínica", "Motor FHIR", "Base PostgreSQL"],
        "core": "Portal Paciente",
    }
    v27_driven = 0
    for vt in VisualType27:
        r_v27 = sketion.render({"diagram_type": vt, "title": f"Hospital {vt.value}", **v27_payload})
        t_blob = " ".join(str(e.get("text", "")) for e in r_v27.scene.to_dict().get("elements", []) if e.get("type") == "text").lower()
        hits = sum(1 for tok in ("admisión", "fhir", "postgresql", "paciente") if tok in t_blob)
        if hits >= 2:
            v27_driven += 1
    assert_test("VisualTypes27Engine 27/27 consume user payload dynamically", v27_driven == 27, f"({v27_driven}/27)")

    # TEST 17: Strict Zero-Chroma MONO Theme (JSON + SVG)
    print("\n • [17/18] Verificando MONO Strict Achromatic (Chroma == 0)...")
    res_mono_ci = sketion.compose("Portal Cliente, WAF Edge, Gateway API, Core Pagos, Kafka Bus, Aurora DB", style=VisualStyleType.MONO)
    mono_svg_path = os.path.join(ci_tmp_dir, "ci_mono.svg")
    res_mono_ci.scene.export_svg(mono_svg_path)
    mono_svg_txt = open(mono_svg_path, "r", encoding="utf-8").read()
    import re as _re_ci
    def _is_chroma_zero(hex_str: str) -> bool:
        s = hex_str.strip().lstrip("#")
        if len(s) != 6:
            return True
        r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
        return r == g == b
    mono_hexes = set(_re_ci.findall(r"#[0-9A-Fa-f]{6}", mono_svg_txt))
    non_gray_svg = [hx for hx in mono_hexes if not _is_chroma_zero(hx)]
    assert_test("MONO SVG has 0 chromatic/slate colors (chroma == 0)", len(non_gray_svg) == 0, f"(non_gray={non_gray_svg})")

    # TEST 18: Prompt Extraction Precision ("vs" & ":" preamble) + Zero Swimlane Perforations
    print("\n • [18/18] Verificando Extracción ('vs'/':') y 0 Perforaciones Swimlane...")
    from semantic.retrieval import extract_prompt_entities
    erp_ents = extract_prompt_entities("Antes vs después migración ERP legacy a nube: servidor monolítico on-premise, procesos manuales batch, base Oracle rígida vs microservicios cloud-native, automatización tiempo real, analítica escalable", max_entities=12)
    erp_blob = " ".join(e["label"].lower() for e in erp_ents)
    assert_test("extract_prompt_entities splits 'vs' & strips preamble before ':'", ("monolítico" in erp_blob and "oracle" in erp_blob and "microservicios" in erp_blob), f"(labels={[e['label'] for e in erp_ents]})")
    from layout.manhattan_router import RoutedPath
    sw_obs = [n.boundary for n in solver_sw.nodes.values()]
    sw_perfs = 0
    for rp in paths_sw:
        for i in range(len(rp.points) - 1):
            p1, p2 = rp.points[i], rp.points[i + 1]
            for ob in sw_obs:
                il, ir, it, ib = ob.left + 1.5, ob.right - 1.5, ob.top + 1.5, ob.bottom - 1.5
                if abs(p1[1] - p2[1]) < 0.5 and it < p1[1] < ib and max(p1[0], p2[0]) > il and min(p1[0], p2[0]) < ir:
                    sw_perfs += 1
                elif abs(p1[0] - p2[0]) < 0.5 and il < p1[0] < ir and max(p1[1], p2[1]) > it and min(p1[1], p2[1]) < ib:
                    sw_perfs += 1
    assert_test("LayoutSolver SWIMLANE routes with 0 node interior perforations", sw_perfs == 0, f"(perfs={sw_perfs})")

    # TEST 19: RemoteAssetResolver (SVGL/Iconify/MONO/Sanitizer), SVG ID Scoping & Swimlane Tight Width (F09)
    print("\n • [19/19] Verificando Assets Vectoriales Offline, ID Scoping y Swimlane Tight Width...")
    from render.remote_assets import RemoteAssetResolver, sanitize_svg
    from export.svg_exporter import _render_embedded_svg
    import base64 as _b64_ci

    dirty_svg = '<svg width="24" height="24" onload="alert(1)"><script>evil()</script><path fill="#FF0055" d="M0 0h24v24H0z"/></svg>'
    mono_clean = sanitize_svg(dirty_svg, monochrome_color="#333333")
    assert_test("sanitize_svg strips XSS & enforces MONO chroma == 0", bool(mono_clean and "script" not in mono_clean and "onload" not in mono_clean and "#FF0055" not in mono_clean.upper()))

    prev_off = os.environ.get("SKETION_OFFLINE")
    os.environ["SKETION_OFFLINE"] = "1"
    try:
        t_off_0 = time.time()
        st_svg = RemoteAssetResolver.resolve_asset("brand:stripe", monochrome=False)
        st_mono_svg = RemoteAssetResolver.resolve_asset("brand:stripe", color="#333333", monochrome=True)
        ico_svg = RemoteAssetResolver.resolve_asset("iconoir:brain", color="#0F172A")
        missing_off = RemoteAssetResolver.resolve_asset("svgl:nonexistent_slug_xyz_999")
        dt_off = time.time() - t_off_0
    finally:
        if prev_off is None:
            os.environ.pop("SKETION_OFFLINE", None)
        else:
            os.environ["SKETION_OFFLINE"] = prev_off

    mono_brand_non_gray = [hx for hx in _re_ci.findall(r"#[0-9A-Fa-f]{6}", st_mono_svg or "") if not _is_chroma_zero(hx)]
    assert_test("Offline brand & iconoir pack resolves fast with MONO chroma=0", bool(st_svg and ico_svg and not mono_brand_non_gray and missing_off is None and dt_off < 0.2), f"(dt={dt_off:.3f}s)")

    grad_svg = '<svg viewBox="0 0 24 24"><defs><linearGradient id="a"><stop stop-color="#2563EB"/></linearGradient></defs><rect width="24" height="24" fill="url(#a)"/></svg>'
    grad_b64 = "data:image/svg+xml;base64," + _b64_ci.b64encode(grad_svg.encode("utf-8")).decode("ascii")
    s1 = _render_embedded_svg(grad_b64, 10.0, 10.0, 24.0, 24.0, "")
    s2 = _render_embedded_svg(grad_b64, 90.0, 10.0, 24.0, 24.0, "")
    id1 = _re_ci.search(r'id="(emb_[^"]+)"', s1)
    id2 = _re_ci.search(r'id="(emb_[^"]+)"', s2)
    assert_test("SVGExporter scopes colliding <defs> gradient IDs", bool(id1 and id2 and id1.group(1) != id2.group(1) and f"url(#{id1.group(1)})" in s1))

    lane_max_w = max((lw for _, _, _, lw, _ in solver_sw._computed_lanes), default=0.0)
    node_max_right = max((n.x + n.width for n in solver_sw.nodes.values()), default=0.0)
    right_tail = (solver_sw.origin_x + lane_max_w) - node_max_right
    assert_test("LayoutSolver SWIMLANE avoids excessive trailing whitespace (F09)", 10.0 <= right_tail <= 120.0, f"(right_tail={right_tail:.1f}px)")

    # TEST 20: Polymorphic Shapes, Filled Polygons, MONO chroma=0, User PNG Embedding & Libraries (v12.0 Fase B)
    print("\n • [20/20] Verificando Formas Polimórficas v12, PNG de Usuario y Librerías .excalidrawlib...")
    import json as _json_ci
    from design.theme_engine import ThemeEngine as _TE_ci

    mono_p = _TE_ci.get_palette(VisualStyleType.MONO)
    sc_p_mono = ExcalidrawScene(roughness=0, bg_color=mono_p.background)
    sc_p_mono.monochrome = True
    f_pm = sc_p_mono.add_frame("POLY MONO", 0.0, 0.0, 1400.0, 620.0)
    sc_p_mono.add_hexagon_node(40.0, 40.0, 220.0, 110.0, "Hex Worker", "Async", icon="brand:fastapi", bg=mono_p.surface, stroke=mono_p.border, frame_id=f_pm)
    sc_p_mono.add_cloud_node(300.0, 40.0, 240.0, 130.0, "Cloud Edge", "SaaS", icon="brand:cloudflare", bg=mono_p.surface, stroke=mono_p.border, frame_id=f_pm)
    sc_p_mono.add_document_node(580.0, 40.0, 220.0, 110.0, "Política SLA", "Ley 1581", bg=mono_p.surface, stroke=mono_p.border, frame_id=f_pm)
    sc_p_mono.add_folder_node(840.0, 40.0, 220.0, 110.0, "Core SDK", "Monorepo", bg=mono_p.surface, stroke=mono_p.border, frame_id=f_pm)
    sc_p_mono.add_device_mockup(40.0, 220.0, 230.0, 140.0, "Portal Web", "Next.js", device="browser", bg=mono_p.surface, stroke=mono_p.border, frame_id=f_pm)
    sc_p_mono.add_kpi_sparkline_card(320.0, 220.0, 230.0, 125.0, "SLA API", "99.98%", delta="+0.4%", bg=mono_p.surface, stroke=mono_p.accent, frame_id=f_pm)
    sc_p_mono.add_callout_pin(600.0, 240.0, 1, "Punto clave", bg=mono_p.surface, stroke=mono_p.accent, frame_id=f_pm)
    p_mono_svg = os.path.join(ci_tmp_dir, "ci_poly_mono.svg")
    sc_p_mono.export_svg(p_mono_svg)
    p_mono_txt = open(p_mono_svg, "r", encoding="utf-8").read()
    p_mono_non_gray = [hx for hx in _re_ci.findall(r"#[0-9A-Fa-f]{6}", p_mono_txt) if not _is_chroma_zero(hx)]
    assert_test("7 new shapes fill polygons and enforce MONO chroma == 0", ("<polygon" in p_mono_txt and len(p_mono_non_gray) == 0), f"(non_gray={p_mono_non_gray})")

    prev_uassets = os.environ.get("SKETION_USER_ASSETS_DIR")
    os.environ["SKETION_USER_ASSETS_DIR"] = os.path.join(workspace_dir, "assets")
    try:
        sc_usr = ExcalidrawScene(roughness=0, bg_color="#FFFFFF")
        f_usr = sc_usr.add_frame("USER ASSETS", 0.0, 0.0, 800.0, 320.0)
        sv_usr = LayoutSolver(algorithm=LayoutAlgorithm.HIERARCHICAL, direction="LR", origin_x=40.0, origin_y=60.0)
        sv_usr.add_node("u1", "Cliente Brand PNG", shape="mobile", image="logo.png", description="Desde SKETION_USER_ASSETS_DIR")
        sv_usr.render_to_scene(sc_usr, frame_id=f_usr)
        usr_svg = os.path.join(ci_tmp_dir, "ci_user_png.svg")
        sc_usr.export_svg(usr_svg)
        usr_svg_txt = open(usr_svg, "r", encoding="utf-8").read()
        has_png_file = any(v.get("mimeType") == "image/png" for v in sc_usr.files.values())
        assert_test("User PNG asset embeds via SKETION_USER_ASSETS_DIR in Excalidraw & SVG", has_png_file and "data:image/png;base64," in usr_svg_txt)
    finally:
        if prev_uassets is None:
            os.environ.pop("SKETION_USER_ASSETS_DIR", None)
        else:
            os.environ["SKETION_USER_ASSETS_DIR"] = prev_uassets

    libs_ok = 0
    for lib_name in ("sketion_cloud_ai.excalidrawlib", "sketion_fintech_latam.excalidrawlib", "sketion_product_ops.excalidrawlib"):
        lp = os.path.join(workspace_dir, "assets", "libraries", lib_name)
        if os.path.isfile(lp):
            ld = _json_ci.load(open(lp, "r", encoding="utf-8"))
            if ld.get("type") == "excalidrawlib" and ld.get("version") == 2 and len(ld.get("libraryItems", [])) >= 5:
                libs_ok += 1
    assert_test("3 curated Excalidraw v2 domain libraries present & valid", libs_ok == 3, f"({libs_ok}/3)")

    # TEST 21: Real Input Adapters v12.1 (SQL, Prisma, Docker Compose, K8s, OpenAPI, Markdown, CSV, Repo AST)
    print("\n • [21/21] Verificando Adaptadores de Entrada Real v12.1 (SQL/Prisma/Compose/K8s/OpenAPI/MD/CSV/Repo)...")
    sql_sample = """
    CREATE TABLE users (
        id UUID PRIMARY KEY,
        email VARCHAR(255) NOT NULL
    );
    CREATE TABLE orders (
        id UUID PRIMARY KEY,
        user_id UUID REFERENCES users(id),
        total DECIMAL(12, 2)
    );
    """
    res_sql = sketion.from_source(sql_sample)
    sql_txt = " ".join(str(e.get("text", "")) for e in res_sql.scene.to_dict()["elements"] if e.get("type") == "text")
    assert_test("SQL DDL adapter generates ER model with PK/FK", "users" in sql_txt and "orders" in sql_txt and "[PK]" in sql_txt and "[FK]" in sql_txt)

    prisma_sample = """
    model Account {
      id String @id
      email String
    }
    model Payment {
      id String @id
      accountId String
      account Account @relation(fields: [accountId], references: [id])
    }
    """
    p_prisma = sketion.parse_source(prisma_sample)
    assert_test("Prisma adapter detects models & @relation FK", p_prisma.source_type == "prisma" and len(p_prisma.payload["entities"]) == 2 and len(p_prisma.payload["relationships"]) == 1)

    dc_sample = """
    services:
      web:
        image: nextjs:14
        depends_on: [api]
      api:
        image: fastapi:latest
        depends_on: [db, broker]
      db:
        image: postgres:16
      broker:
        image: bitnami/kafka:3
    """
    res_dc_ci = sketion.from_source(dc_sample, style=VisualStyleType.BLUEPRINT)
    assert_test("Docker Compose adapter builds certified topology", res_dc_ci.vcs_score >= 95.0 and len(res_dc_ci.scene.elements) >= 15)

    k8s_sample = """
    apiVersion: networking.k8s.io/v1
    kind: Ingress
    metadata:
      name: api-ingress
    ---
    apiVersion: v1
    kind: Service
    metadata:
      name: core-svc
    ---
    apiVersion: apps/v1
    kind: Deployment
    metadata:
      name: core-api
    spec:
      replicas: 3
    """
    p_k8s = sketion.parse_source(k8s_sample)
    assert_test("Kubernetes multi-doc adapter infers Ingress->Service->Deployment", p_k8s.source_type == "kubernetes" and len(p_k8s.nodes) == 3 and len(p_k8s.edges) >= 2)

    oa_sample = '{"openapi":"3.0.3","info":{"title":"Billing API","version":"2.0"},"paths":{"/v1/invoices":{"get":{}},"/v1/payments":{"post":{}}},"components":{"schemas":{"Invoice":{},"Payment":{}}}}'
    p_oa = sketion.parse_source(oa_sample)
    assert_test("OpenAPI adapter groups endpoints & schemas", p_oa.source_type == "openapi" and len(p_oa.nodes) >= 4)

    csv_gantt = "task,start,end\nDiscovery,0,1\nBuild,1,2.2\nLaunch,2,3\n"
    p_csv = sketion.parse_source(csv_gantt, source_type="csv")
    md_tree = "# Platform\n## Core\n- Auth\n- Billing\n## Data\n- Lakehouse\n"
    p_md = sketion.parse_source(md_tree, source_type="markdown")
    assert_test("CSV->Gantt & Markdown->Tree auto-routing", p_csv.archetype == "gantt" and p_md.archetype == "tree" and len(p_md.payload["branches"]) == 2)

    res_repo_ci = sketion.from_source(workspace_dir, source_type="repo")
    assert_test("Repo AST adapter scans Sketion packages & imports", res_repo_ci.vcs_score >= 95.0 and res_repo_ci.trace.entity_count >= 5)

    # ── TEST 22: Arquetipos v12.2 (C4, Journey, Bento, Table), Storyboard y Exportadores Multicanal ──
    print("\n • [22/22] Verificando Arquetipos v12.2, Storyboard Multi-Tablero y Exportadores (PDF/PNG/Mermaid/Dual)...")
    res_c4 = sketion.render(payload={"system_name": "Core Ledger"}, archetype="c4_model", style=VisualStyleType.BLUEPRINT)
    res_cj = sketion.render(payload={"persona": "DevOps Lead"}, archetype="customer_journey", style=VisualStyleType.TECH)
    res_bk = sketion.render(payload={"period": "Q4 2026"}, archetype="bento_kpi", style=VisualStyleType.MONO)
    res_ct = sketion.render(payload={"title": "Engine Comparison"}, archetype="comparison_table", style=VisualStyleType.MONO)
    assert_test(
        "4 v12.2 archetypes render with VCS >= 95 & valid geometry",
        all(r.vcs_score >= 95.0 and len(r.scene.elements) >= 18 for r in (res_c4, res_cj, res_bk, res_ct)),
    )
    # Verificar MONO estricto (chroma == 0) en Bento KPI y Comparison Table
    import re as _re22
    import tempfile as _tf22
    with _tf22.TemporaryDirectory() as _td22:
        bk_svg = os.path.join(_td22, "bento_mono.svg")
        ct_svg = os.path.join(_td22, "table_mono.svg")
        res_bk.export(bk_svg)
        res_ct.export(ct_svg)
        non_gray_v12 = []
        for fp_m in (bk_svg, ct_svg):
            with open(fp_m, "r", encoding="utf-8") as fm:
                for hx in set(_re22.findall(r"#[0-9a-fA-F]{6}", fm.read())):
                    r8, g8, b8 = int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)
                    if max(r8, g8, b8) - min(r8, g8, b8) > 0:
                        non_gray_v12.append(hx)
        assert_test("v12.2 archetypes enforce MONO chroma == 0", len(non_gray_v12) == 0, f"non_gray={non_gray_v12[:5]}")

        # Storyboard auto-partition (>12 nodes -> 3 linked boards + STORYBOARD.md)
        big_nodes = []
        big_edges = []
        for i in range(18):
            role = "database" if i >= 12 else ("security" if i == 1 else ("actor" if i == 0 else "service"))
            shape = "database" if i >= 12 else ("security" if i == 1 else ("actor" if i == 0 else "hexagon"))
            big_nodes.append({"id": f"n{i}", "label": f"Service {i}" if i < 12 else f"Postgres Shard {i}", "role": role, "shape": shape, "is_hero": (i == 4), "layer_index": i % 4})
            if i > 0:
                big_edges.append({"source": f"n{i-1}", "target": f"n{i}", "label": "call"})
        deck = sketion.StoryboardComposer.compose_storyboard("Enterprise Core", big_nodes, big_edges, style=VisualStyleType.TECH, max_nodes_per_board=12)
        sb_dir = os.path.join(_td22, "storyboard")
        sb_out = deck.export_all(sb_dir, formats=("svg",))
        assert_test(
            "StoryboardComposer auto-splits 18 nodes into 3 linked boards + STORYBOARD.md",
            deck.page_count == 3 and all(p.vcs_score >= 95.0 for p in deck.pages) and os.path.isfile(sb_out["index"]),
        )

        # Exportadores multicanal: Mermaid (.mmd), Vector PDF (.pdf), PNG (.png) y Dual Theme (<picture>)
        import shutil as _sh22
        mmd_path = os.path.join(_td22, "c4.mmd")
        pdf_path = os.path.join(_td22, "c4.pdf")
        png_path = os.path.join(_td22, "c4.png")
        res_c4.export(mmd_path)
        res_c4.export(pdf_path)
        has_png_tool = any(_sh22.which(cmd) for cmd in ("rsvg-convert", "inkscape", "qlmanage"))
        png_ok = True
        if has_png_tool:
            res_c4.export(png_path)
            png_ok = open(png_path, "rb").read().startswith(b"\x89PNG\r\n\x1a\n")
        mmd_txt = open(mmd_path, "r", encoding="utf-8").read()
        pdf_bytes = open(pdf_path, "rb").read()
        dual = sketion.export_dual_theme(
            lambda st: sketion.render(payload={"system_name": "DualSys"}, archetype="c4_model", style=st),
            output_stem=os.path.join(_td22, "dual_c4"),
            alt_text="DualSys C4",
        )
        assert_test(
            "Mermaid, pure-stdlib Vector PDF, PNG and Dual-Theme exporters succeed",
            mmd_txt.startswith("flowchart LR") and "-->" in mmd_txt
            and pdf_bytes.startswith(b"%PDF-1.4") and b"%%EOF" in pdf_bytes
            and png_ok
            and os.path.isfile(dual["light_svg"]) and os.path.isfile(dual["dark_svg"]) and "<picture>" in dual["picture_html"],
        )

    # ── TEST 23: Visor HTML A/B (F01-F12 / DAS), Servidor MCP Nativo y pyproject.toml (v12.3) ──
    print("\n • [23/23] Verificando Visor HTML A/B (F01-F12/DAS), Servidor MCP Nativo y Empaquetado (v12.3)...")
    from sketion_mcp_server import handle_jsonrpc_message
    with _tf22.TemporaryDirectory() as _td23:
        viewer_html = os.path.join(_td23, "index.html")
        sketion.generate_viewer_html(viewer_html)
        vh_txt = open(viewer_html, "r", encoding="utf-8").read()
        assert_test(
            "Interactive HTML Viewer embeds logo, ES/EN, 50+ SVGs, Obsidian B&W, fresh A/B & F01..F12",
            all(tok in vh_txt for tok in ("brand-logo", "data:image/png;base64,", "OBSIDIAN", "MONO", "INSTITUTIONAL", "F01", "F12", "langToggle", "canonical27", "ab_fresh_01_erp_matrix", "galDownloadSvg"))
            and "../gallery/" not in vh_txt
            and "🧠" not in vh_txt and "🏛️" not in vh_txt,
        )
        from validation.human_eval_viewer import _execute_live_studio_request
        live_res = _execute_live_studio_request({"mode": "import", "style": "blueprint", "input": "CREATE TABLE users (id UUID PRIMARY KEY); CREATE TABLE orders (id UUID PRIMARY KEY, user_id UUID REFERENCES users(id));"})
        assert_test(
            "Live Studio /api/generate returns SVG, Excalidraw, PDF & Mermaid",
            live_res["svg"].lstrip().startswith("<svg") and live_res["vcs"] >= 95.0 and len(live_res["pdf_b64"]) > 100 and "flowchart LR" in live_res["mermaid"],
        )

        # Resumen de evaluaciones humanas A/B
        sample_evals = [
            {"pair_id": "ab_01", "winner": "candidate", "das_score": 38.5, "failure_codes": ["F12"]},
            {"pair_id": "ab_02", "winner": "candidate", "das_score": 42.0, "failure_codes": []},
            {"pair_id": "ab_03", "winner": "tie", "das_score": 5.0, "failure_codes": ["F09", "F12"]},
        ]
        ev_sum = sketion.FailureAuditor.summarize_human_eval_report(sample_evals)
        assert_test(
            "FailureAuditor summarizes human blind A/B evaluations & F01..F12 counts",
            ev_sum["total_evaluations"] == 3 and ev_sum["candidate_win_rate"] == 66.7 and ev_sum["failure_counts"].get("F12") == 2,
        )

        # Protocolo MCP JSON-RPC 2.0: initialize + tools/list + tools/call
        r_init = handle_jsonrpc_message({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        r_list = handle_jsonrpc_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        r_icon = handle_jsonrpc_message({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "sketion_search_icons", "arguments": {"query": "postgres"}}})
        mcp_svg = os.path.join(_td23, "mcp_out.svg")
        r_rend = handle_jsonrpc_message({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "sketion_render", "arguments": {"archetype": "bento_kpi", "style": "tech", "output_path": mcp_svg}}})
        tools_names = {t["name"] for t in r_list["result"]["tools"]}
        icon_res = json.loads(r_icon["result"]["content"][0]["text"])
        rend_res = json.loads(r_rend["result"]["content"][0]["text"])
        assert_test(
            "Native stdio MCP server handles initialize, tools/list (6) & tool execution",
            r_init["result"]["serverInfo"]["name"] == "sketion-mcp"
            and len(tools_names) == 6
            and icon_res["brand_match"] == "PostgreSQL"
            and rend_res["vcs_score"] >= 95.0 and os.path.isfile(mcp_svg),
        )

    pyproj_txt = open(os.path.join(workspace_dir, "pyproject.toml"), "r", encoding="utf-8").read()
    assert_test(
        "pyproject.toml defines sketion & sketion-mcp and excludes legacy dirs",
        'version = "13.0.0"' in pyproj_txt and 'sketion-mcp = "sketion_mcp_server:main"' in pyproj_txt and '"engines*"' in pyproj_txt,
    )

    # ── TEST 24: Market Launch Pack v12.4 (Terraform, TS/JS AST, Pure-Stdlib PPTX, CI/Docker/Action) ──
    print("\n • [24/24] Verificando Market Launch Pack v12.4 (Terraform HCL, TS/JS AST, PPTX Nativo, CI/Docker/Action)...")
    import zipfile as _zf24
    tf_hcl = '''
    resource "aws_cloudfront_distribution" "edge" {
      origin = aws_lambda_function.api.arn
    }
    resource "aws_lambda_function" "api" {
      depends_on = [aws_db_instance.ledger, aws_sqs_queue.events]
    }
    resource "aws_db_instance" "ledger" {}
    resource "aws_sqs_queue" "events" {}
    '''
    res_tf = sketion.from_source(tf_hcl, style=VisualStyleType.BLUEPRINT)
    assert_test(
        "Terraform HCL adapter parses AWS resources, depends_on & refs",
        res_tf.vcs_score >= 95.0 and res_tf.trace.selected_archetype == "terraform_topology" and res_tf.trace.entity_count == 4,
    )

    with _tf22.TemporaryDirectory() as _td24:
        # Mini repo TypeScript con src/<modulo> e imports relativos + alias @/
        ts_root = os.path.join(_td24, "web_app")
        for sub, fname, code in [
            ("src/app", "page.tsx", "import { fetchUser } from '../services/user';\nimport { Card } from '@/ui/card';\n"),
            ("src/services", "user.ts", "import { db } from '../db/client';\nexport const fetchUser = () => db;\n"),
            ("src/ui", "card.tsx", "export const Card = () => null;\n"),
            ("src/db", "client.ts", "export const db = {};\n"),
        ]:
            d = os.path.join(ts_root, sub)
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, fname), "w", encoding="utf-8") as f:
                f.write(code)
        p_ts = sketion.parse_source(ts_root, source_type="repo")
        assert_test(
            "Multi-language Repo AST adapter scans TypeScript src/ modules & imports",
            len(p_ts.nodes) == 4 and len(p_ts.edges) >= 3 and "TypeScript" in p_ts.summary,
        )

        # Exportador PPTX nativo 100% stdlib (OpenXML ZIP)
        pptx_out = os.path.join(_td24, "deck.pptx")
        res_tf.export(pptx_out)
        with _zf24.ZipFile(pptx_out, "r") as zf:
            names = set(zf.namelist())
            slide_xml = zf.read("ppt/slides/slide1.xml").decode("utf-8")
        assert_test(
            "Pure-stdlib PPTXExporter emits valid editable OpenXML deck",
            "ppt/slides/slide1.xml" in names and "[Content_Types].xml" in names and "<p:sp>" in slide_xml and "<a:t>" in slide_xml,
        )

    launch_files = [
        ".github/workflows/ci.yml",
        ".github/workflows/publish.yml",
        "action.yml",
        "Dockerfile",
        ".dockerignore",
        "ASSETS_LICENSE.md",
        "DEPLOY.md",
    ]
    assert_test(
        "Market launch packaging files present (CI, PyPI, Action, Docker, Assets License, DEPLOY.md)",
        all(os.path.isfile(os.path.join(workspace_dir, lf)) for lf in launch_files),
    )

    # ── TEST 25: v13.0 — Logos Reales en PPTX/PDF, Adaptador Minutas y Drag & Drop Studio ──
    print("\n • [25/25] Verificando v13.0 (Logos reales en PPTX/PDF, Adaptador de Minutas y Drag & Drop Studio)...")
    with _tf22.TemporaryDirectory() as _td25:
        logo_png_path = os.path.join(workspace_dir, "assets", "logo.png")
        sc_img = sketion.ExcalidrawScene(roughness=0, bg_color="#FFFFFF")
        f_img = sc_img.add_frame("LOGO EMBED TEST", 20.0, 20.0, 620.0, 260.0)
        sc_img.add_device_mockup(60.0, 70.0, 240.0, 130.0, "Company App", "Embedded PNG Logo", device="browser", icon=logo_png_path, frame_id=f_img)
        sc_img.add_database_cylinder(360.0, 75.0, 220.0, 120.0, "PostgreSQL", "ACID DB", icon="brand:postgresql", frame_id=f_img)
        sc_img.add_arrow(300.0, 135.0, 360.0, 135.0, frame_id=f_img)

        pptx_img = os.path.join(_td25, "with_logo.pptx")
        pdf_img = os.path.join(_td25, "with_logo.pdf")
        sketion.export(sc_img, pptx_img)
        sketion.export(sc_img, pdf_img)
        with _zf24.ZipFile(pptx_img, "r") as zf_i:
            ppt_names = set(zf_i.namelist())
            ppt_slide = zf_i.read("ppt/slides/slide1.xml").decode("utf-8")
        pdf_raw = open(pdf_img, "rb").read()
        assert_test(
            "PPTX & PDF embed real PNG/SVG logos as native media/XObjects",
            any(n.startswith("ppt/media/image") for n in ppt_names) and "<p:pic>" in ppt_slide
            and b"/Subtype /Image" in pdf_raw and b"/Im1 Do" in pdf_raw,
        )

        # Adaptador de Minutas / Notas de Reunión (roles + gantt + journey)
        notes_roles = """
        Reunión: Proceso de Aprobación Comercial B2B
        Ventas: Califica oportunidad y carga propuesta en CRM
        Legal: Revisa cláusulas SLA y cumplimiento de datos
        Finanzas: Aprueba crédito y genera orden de facturación
        Operaciones: Activa cuenta y agenda onboarding en 48h
        """
        notes_gantt = """
        Acta: Lanzamiento Q3
        Semana 1-2: Descubrimiento y entrevistas con clientes
        Semana 3-5: Construcción del MVP y pruebas piloto
        Semana 6-7: Salida a producción y capacitación
        """
        r_notes_r = sketion.from_source(notes_roles, source_type="notes")
        p_notes_g = sketion.parse_source(notes_gantt, source_type="notes")
        assert_test(
            "Meeting Notes adapter compiles role handoffs & weekly schedules",
            r_notes_r.vcs_score >= 95.0 and r_notes_r.trace.entity_count == 4
            and p_notes_g.archetype == "gantt" and len(p_notes_g.payload["tasks"]) == 3,
        )

        # Custom logo upload + Drag & Drop en Sketion Studio
        import base64 as _b6425
        from validation.human_eval_viewer import _execute_live_studio_request
        logo_b64 = _b6425.b64encode(open(logo_png_path, "rb").read()).decode("ascii")
        st_logo_res = _execute_live_studio_request({
            "mode": "import",
            "style": "obsidian",
            "input": notes_roles,
            "custom_logo_name": "acme.png",
            "custom_logo_b64": logo_b64,
        })
        assert_test(
            "Studio /api/generate supports meeting notes & custom uploaded company logo",
            st_logo_res["svg"].lstrip().startswith("<svg") and st_logo_res["vcs"] >= 95.0 and len(st_logo_res["pptx_b64"]) > 500,
        )

    elapsed = time.time() - start_time
    print("\n" + "=" * 115)
    print("🏆 RESULTADO FINAL DE LA SUITE DE INTEGRACIÓN CONTINUA (CI)")
    print("=" * 115)
    print(f" • Pruebas Totales Ejecutadas : {tests_run}")
    print(f" • Pruebas Aprobadas         : {tests_passed} / {tests_run} ({(tests_passed/max(1,tests_run))*100.0:.1f}% PASS)")
    print(f" • Tiempo Total de Ejecución : {elapsed:.3f} segundos")
    print(f" • Estado del Motor          : {'🔵 PRODUCTION READY (GA v11.0)' if tests_passed == tests_run else '🔴 REGRESSION FAILURE'}")
    print("=" * 115)
    if tests_passed < tests_run:
        sys.exit(1)


if __name__ == "__main__":
    run_full_ci_suite()
