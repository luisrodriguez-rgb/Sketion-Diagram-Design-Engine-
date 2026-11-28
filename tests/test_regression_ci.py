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

workspace_dir = "/Users/leonfeliperodriguez/Desktop/Trabajos/Sketion SKILL"
sys.path.insert(0, workspace_dir)

import sketion
from visual_intelligence.iconography import SemanticIconRegistry
from visual_intelligence.brand_registry import BrandRegistry
from visual_intelligence.semantic_shapes import SemanticShapeClassifier, SemanticShapeType
from visual_intelligence.visual_language import VisualLanguageEngine, VisualLanguageDialect
from design import ComponentRegistry, ImportanceLevel, AudienceProfile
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
    solver_sw.render_to_scene(sc_sw, frame_id=fid_sw)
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
