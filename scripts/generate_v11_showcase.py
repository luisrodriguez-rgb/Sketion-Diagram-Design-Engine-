"""
Sketion v11.0 Showcase Generator
Genera 6 ejemplos representativos de las capacidades verificadas de Sketion v11.0:
1. Dark BLUEPRINT Zero-Trust Cloud Architecture via sketion.compose()
2. Strict Achromatic MONO via LayoutSolver + ThemeEngine
3. Cross-Lane Clinical Swimlane via LayoutSolver + ManhattanRouter
4. Dense 14-Entity Natural Language Clinical Prompt via sketion.render()
5. Non-Software Coffee Value Chain via VisualType27 VALUE_CHAIN
6. Payload-Driven Clinical ER Data Model with explicit relationships
"""

import os
import sys

workspace_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, workspace_dir)

import sketion
from render.excalidraw_builder import ExcalidrawScene
from design.theme_engine import ThemeEngine, VisualStyleType
from design.consistency import VisualConsistencyEngine
from validation.validator import validate_scene
from layout.layout_solver import LayoutSolver, LayoutAlgorithm
from visual_intelligence.visual_types_27 import VisualType27

OUT_DIR = os.path.join(workspace_dir, "docs", "gallery", "showcase_v11")
os.makedirs(OUT_DIR, exist_ok=True)


def _export_and_verify(slug: str, scene: ExcalidrawScene) -> None:
    d = scene.to_dict()
    vcs = VisualConsistencyEngine.evaluate_scene(d)
    val_res = validate_scene(d, auto_repair=False)
    val = val_res[1] if isinstance(val_res, tuple) else val_res
    wcag_warns = [f for f in vcs.findings if "WCAG" in f]
    print(f"[{slug}] VCS={vcs.vcs_score:.1f} passed={vcs.passed} val={val.sketion_overall_score} valid={val.is_valid} wcag={len(wcag_warns)}")
    if vcs.vcs_score < 90.0 or wcag_warns:
        raise AssertionError(f"Showcase gate failed on {slug}: VCS={vcs.vcs_score}, wcag={wcag_warns}")

    exc_path = os.path.join(OUT_DIR, f"{slug}.excalidraw")
    svg_path = os.path.join(OUT_DIR, f"{slug}.svg")
    scene.save(exc_path)
    scene.export_svg(svg_path)


def generate_showcase():
    print("=" * 95)
    print("GENERANDO MUESTRARIO SKETION v11.0 EN docs/gallery/showcase_v11/")
    print("=" * 95)

    # 1. Dark BLUEPRINT Zero-Trust Architecture via compose()
    res_bp = sketion.compose(
        "Blueprint Zero-Trust Pagos Cloud: Portal Web Cliente, Cloudflare WAF Zero-Trust, "
        "Envoy API Gateway, Orquestador de Pagos Core, Motor Antifraude ML, "
        "Kafka Event Bus, Aurora PostgreSQL ACID, Redis Session Cache",
        style=VisualStyleType.BLUEPRINT,
    )
    _export_and_verify("01_blueprint_fintech_zero_trust", res_bp.scene)

    # 2. Strict Achromatic MONO (chroma == 0) via LayoutSolver + ThemeEngine
    mono_palette = ThemeEngine.get_palette(VisualStyleType.MONO)
    sc_mono = ExcalidrawScene(roughness=0, bg_color=mono_palette.background)
    fid_mono = sc_mono.add_frame("STRICT ACHROMATIC MONO — POLYMORPHIC LAYOUT SOLVER", 20.0, 20.0, 1480.0, 680.0)
    solver_m = LayoutSolver(algorithm=LayoutAlgorithm.HIERARCHICAL, direction="LR", origin_x=60.0, origin_y=90.0, spacing_x=110.0, spacing_y=95.0)
    solver_m.add_node("cli", "Portal Cliente", role="actor", shape="actor", description="HTTPS / OAuth2", width=215.0, height=102.0)
    solver_m.add_node("waf", "Zero-Trust WAF", role="security", shape="security", description="mTLS 1.3 + Rate Limit", width=230.0, height=102.0)
    solver_m.add_node("tok", "Validar Token?", role="decision", shape="diamond", width=165.0, height=120.0)
    solver_m.add_node("risk", "Riesgo Alto?", role="decision", shape="diamond", width=165.0, height=120.0)
    solver_m.add_node("auth", "Auth Verifier", role="service", badge="AUTH", description="RBAC & Policy Eval", width=225.0, height=108.0)
    solver_m.add_node("core", "Payment Core", role="service", badge="CORE HERO", description="Saga Orchestrator ACID", is_hero=True, width=235.0, height=112.0)
    solver_m.add_node("bus", "Kafka Event Bus", role="stream", shape="queue", description="tx.events.v1", width=235.0, height=108.0)
    solver_m.add_node("db", "Aurora Ledger DB", role="database", shape="database", description="PostgreSQL Multi-AZ", width=235.0, height=112.0)
    solver_m.connect("cli", "waf", label="TLS 1.3")
    solver_m.connect("waf", "tok", label="Inspect")
    solver_m.connect("tok", "auth", label="Allow")
    solver_m.connect("tok", "risk", label="Score")
    solver_m.connect("risk", "core", label="Approve", relation_type="critical")
    solver_m.connect("auth", "bus", label="Audit")
    solver_m.connect("core", "bus", label="Emit")
    solver_m.connect("bus", "db", label="Persist")
    solver_m.render_to_scene(sc_mono, frame_id=fid_mono, theme=mono_palette)
    max_node_bot_m = max((n.y + n.height for n in solver_m.nodes.values()), default=460.0)
    legend_y_m = max_node_bot_m + 52.0
    sc_mono.add_legend_footer(
        60.0, legend_y_m, 1360.0,
        swatches=[
            {"label": "Flujo Crítico", "bg": mono_palette.surface, "stroke": mono_palette.connector, "is_arrow": True},
            {"label": "Componente Estándar", "bg": mono_palette.surface, "stroke": mono_palette.border},
            {"label": "Núcleo Hero", "bg": mono_palette.surface_elevated, "stroke": mono_palette.accent},
        ],
        note="Paleta MONO acromática (chroma = 0 en SVG y Excalidraw).",
        mono=True,
        frame_id=fid_mono,
    )
    sc_mono.auto_fit_frame(fid_mono, padding=40.0)
    _export_and_verify("02_mono_polymorphic_solver", sc_mono)

    # 3. Cross-Lane Clinical Swimlane via LayoutSolver + ManhattanRouter
    sc_sw = ExcalidrawScene(roughness=0, bg_color="#FFFFFF")
    fid_sw = sc_sw.add_frame("LAYOUT SOLVER: SWIMLANE CLINICO CON RUTEO MANHATTAN", 20.0, 20.0, 1480.0, 820.0)
    sw = LayoutSolver(algorithm=LayoutAlgorithm.SWIMLANE, origin_x=60.0, origin_y=90.0)
    sw.add_node("pac", "Paciente", role="actor", shape="actor", layer_index=0, group="ADMISION", description="Portal o Urgencias", width=210.0, height=96.0)
    sw.add_node("reg", "Mesa Registro", role="service", layer_index=1, group="ADMISION", description="Verificación EPS", width=225.0, height=96.0)
    sw.add_node("tri", "¿Prioridad Alta?", role="decision", shape="diamond", layer_index=1, group="EVALUACION", width=175.0, height=118.0)
    sw.add_node("med", "Comité Triaje IA", role="service", is_hero=True, badge="HERO TRIAGE", layer_index=2, group="EVALUACION", description="Clasificación clínica", width=235.0, height=104.0)
    sw.add_node("bus", "Bus HL7 Mirth", role="stream", shape="queue", layer_index=2, group="MENSAJERIA", description="fhir.orders.v1", width=230.0, height=98.0)
    sw.add_node("alr", "Alertas Guardia", role="service", layer_index=3, group="MENSAJERIA", description="Notificación equipo", width=220.0, height=96.0)
    sw.add_node("his", "Historia PostgreSQL", role="database", shape="database", layer_index=2, group="ARCHIVO", description="Registro clínico ACID", width=235.0, height=104.0)
    sw.add_node("img", "PACS MinIO WORM", role="database", shape="database", layer_index=3, group="ARCHIVO", description="Estudios DICOM", width=230.0, height=104.0)
    sw.connect("pac", "reg", label="radicar")
    sw.connect("reg", "tri", label="evaluar")
    sw.connect("tri", "med", label="dictaminar", relation_type="critical")
    sw.connect("med", "bus", label="emitir_hl7")
    sw.connect("bus", "alr", label="despachar")
    sw.connect("bus", "his", label="persistir")
    sw.connect("his", "img", label="vincular_pacs")
    sw.connect("pac", "his", label="consulta_hist")
    sw.render_to_scene(sc_sw, frame_id=fid_sw)
    sc_sw.auto_fit_frame(fid_sw, padding=42.0)
    _export_and_verify("03_swimlane_clinical_manhattan", sc_sw)

    # 4. Dense 14-Entity Natural Language Clinical Prompt via render()
    dense_prompt = (
        "Arquitectura clínica hospitalaria integral: Portal Paciente, Auth OIDC, "
        "WAF Zero-Trust, Gateway FHIR, Bus HL7 Mirth, Motor IA Triaje, "
        "Historia Clínica PostgreSQL, Farmacia Central, Laboratorio, "
        "Imágenes PACS MinIO, Facturación ADRES/EPS, Ley 1581 Auditoría, "
        "Notificaciones WhatsApp, Backups WORM"
    )
    res_dense = sketion.render({"prompt": dense_prompt, "title": "ARQUITECTURA CLÍNICA INTEGRAL (14 ENTIDADES)"})
    _export_and_verify("04_dense_clinical_14_entities", res_dense.scene)

    # 5. Non-Software Coffee Value Chain via VisualType27 VALUE_CHAIN
    res_coffee = sketion.render(
        payload={
            "title": "CADENA DE VALOR — CAFÉ DE ESPECIALIDAD ORIGEN HUILA",
            "outcome": "CALIDAD SCA 87+",
            "stages": [
                {"label": "Finca Huila", "description": "Cosecha selectiva 1850msnm"},
                {"label": "Beneficio Lavado", "description": "Fermentación controlada 36h"},
                {"label": "Trilladora Central", "description": "Selección óptica pergamino"},
                {"label": "Tostador Artesanal", "description": "Curva de tueste medio lote", "is_hero": True},
                {"label": "Laboratorio Catación", "description": "Control sensorial Q-Grader"},
                {"label": "Tienda Directa", "description": "Barra espresso y trazabilidad"},
            ],
        },
        archetype=VisualType27.VALUE_CHAIN,
        audience="operations",
    )
    _export_and_verify("05_coffee_value_chain_non_tech", res_coffee.scene)

    # 6. Payload-Driven Clinical ER Data Model with Explicit Relationships
    res_er = sketion.render(
        payload={
            "title": "MODELO RELACIONAL CLÍNICO (ER DATA MODEL)",
            "entities": [
                {"name": "pacientes", "fields": [("id", "UUID [PK]"), ("documento", "VARCHAR(32)"), ("nombre", "VARCHAR(140)"), ("eps_id", "UUID [FK]")]},
                {"name": "citas", "is_hero": True, "fields": [("id", "UUID [PK]"), ("paciente_id", "UUID [FK]"), ("medico_id", "UUID [FK]"), ("estado", "VARCHAR(20)")]},
                {"name": "diagnosticos", "fields": [("id", "UUID [PK]"), ("cita_id", "UUID [FK]"), ("cie10", "VARCHAR(16)"), ("notas", "TEXT")]},
                {"name": "prescripciones", "fields": [("id", "UUID [PK]"), ("diagnostico_id", "UUID [FK]"), ("farmaco", "VARCHAR(120)"), ("dosis", "VARCHAR(64)")]},
            ],
            "relationships": [
                {"from": "pacientes", "to": "citas", "cardinality": "1:N agenda"},
                {"from": "citas", "to": "diagnosticos", "cardinality": "1:1 genera"},
                {"from": "diagnosticos", "to": "prescripciones", "cardinality": "1:N formula"},
            ],
        },
        archetype=VisualType27.ER_DATA_MODEL,
        audience="engineer",
    )
    _export_and_verify("06_er_clinical_relationships", res_er.scene)

    # 7. Authentic Vector Brand Logos (SVGL + Iconify + Iconoir) in TECH Theme
    tech_pal = ThemeEngine.get_palette(VisualStyleType.TECH)
    sc_logos = ExcalidrawScene(roughness=0, bg_color=tech_pal.background)
    fid_logos = sc_logos.add_frame("LOGOS VECTORIALES REALES — SVGL + ICONIFY + ICONOIR (v12.0)", 20.0, 20.0, 1600.0, 720.0)
    solver_l = LayoutSolver(algorithm=LayoutAlgorithm.HIERARCHICAL, direction="LR", origin_x=60.0, origin_y=90.0, spacing_x=95.0, spacing_y=85.0)
    solver_l.add_node("ui", "Next.js Portal", role="actor", shape="actor", icon="brand:nextjs", description="SSR Edge App", width=220.0, height=98.0)
    solver_l.add_node("waf", "Cloudflare WAF", role="security", shape="security", icon="brand:cloudflare", description="mTLS 1.3 + Bot Shield", width=235.0, height=104.0)
    solver_l.add_node("api", "FastAPI Gateway", role="service", badge="BACKEND API", icon="brand:fastapi", description="Async Python Core", width=230.0, height=104.0)
    solver_l.add_node("ai", "OpenAI Agents", role="service", badge="AI ROUTING", icon="brand:openai", description="Tool Calling & Guardrails", is_hero=True, width=235.0, height=110.0)
    solver_l.add_node("pay", "Stripe Connect", role="service", badge="FINTECH", icon="brand:stripe", description="Split Settlement", width=230.0, height=104.0)
    solver_l.add_node("bus", "Kafka Mesh", role="stream", shape="queue", icon="brand:kafka", description="tx.audit.v1", width=230.0, height=104.0)
    solver_l.add_node("db", "PostgreSQL Core", role="database", shape="database", icon="brand:postgresql", description="ACID Ledger + pgvector", width=235.0, height=110.0)
    solver_l.add_node("obs", "Grafana + Sentry", role="service", badge="ICONOIR OPS", icon="iconoir:brain", description="Trazas & Anomaly Alerts", width=230.0, height=104.0)
    solver_l.connect("ui", "waf", label="HTTPS")
    solver_l.connect("waf", "api", label="Inspect")
    solver_l.connect("api", "ai", label="Inferencia", relation_type="critical")
    solver_l.connect("api", "pay", label="Checkout")
    solver_l.connect("ai", "bus", label="Emit")
    solver_l.connect("pay", "bus", label="Settle")
    solver_l.connect("bus", "db", label="Persist")
    solver_l.connect("bus", "obs", label="Metrics")
    solver_l.render_to_scene(sc_logos, frame_id=fid_logos, theme=tech_pal)
    max_bot_l = max((n.y + n.height for n in solver_l.nodes.values()), default=480.0)
    max_right_l = max((n.x + n.width for n in solver_l.nodes.values()), default=1480.0)
    sc_logos.add_legend_footer(
        60.0, max_bot_l + 48.0, max(1200.0, max_right_l - 60.0),
        swatches=[
            {"label": "Logos SVGL / Iconify", "bg": tech_pal.surface_elevated, "stroke": tech_pal.accent},
            {"label": "Iconos Iconoir MIT", "bg": tech_pal.surface, "stroke": tech_pal.border},
            {"label": "Ruta Critica IA", "bg": tech_pal.surface, "stroke": tech_pal.accent, "is_arrow": True},
        ],
        note="Logos e iconos vectoriales reales resueltos offline/API sin colisiones ni emojis.",
        frame_id=fid_logos,
    )
    sc_logos.auto_fit_frame(fid_logos, padding=40.0)
    _export_and_verify("07_real_logos_svgl_iconoir", sc_logos)

    # 8. Polymorphic Shapes v12.0 & User Local PNG Asset Embedding
    ed_pal = ThemeEngine.get_palette(VisualStyleType.INSTITUTIONAL)
    sc_poly = ExcalidrawScene(roughness=0, bg_color=ed_pal.background)
    fid_poly = sc_poly.add_frame("FORMAS POLIMORFICAS & LOGOS DE USUARIO (v12.0 FASE B)", 20.0, 20.0, 1520.0, 760.0)
    solver_p = LayoutSolver(algorithm=LayoutAlgorithm.HIERARCHICAL, direction="LR", origin_x=60.0, origin_y=90.0, spacing_x=95.0, spacing_y=85.0)
    solver_p.add_node("web", "Portal Web SaaS", shape="browser", icon="brand:nextjs", description="Next.js Edge App", width=235.0, height=136.0, properties={"screen_items": ["SSO Enterprise", "Telemetry Feed"]})
    solver_p.add_node("mob", "App Cliente Sketion", shape="mobile", image=os.path.join(workspace_dir, "assets", "logo.png"), description="Logo PNG Local Embebido", width=220.0, height=146.0, properties={"screen_items": ["Biometria OK"]})
    solver_p.add_node("cld", "Cloudflare Edge", shape="cloud", icon="brand:cloudflare", badge="CLOUD", description="Zero-Trust + CDN", width=245.0, height=130.0)
    solver_p.add_node("hex1", "FastAPI Microservice", shape="hexagon", icon="brand:fastapi", badge="WORKER", description="Async Validation", width=240.0, height=116.0)
    solver_p.add_node("hex2", "OpenAI Agent Core", shape="hexagon", icon="brand:openai", badge="AI AGENT", is_hero=True, description="Orquestacion LLM", width=245.0, height=120.0)
    solver_p.add_node("doc", "Politica Ley 1581", shape="document", icon="iconoir:lock", badge="COMPLIANCE", description="Consentimiento + SLA", width=235.0, height=116.0)
    solver_p.add_node("fld", "Sketion SDK Repo", shape="folder", icon="brand:python", badge="PACKAGE", description="Modular Adapters", width=235.0, height=116.0)
    solver_p.add_node("kpi", "SLA Plataforma", shape="kpi", badge="LIVE SLA", description="99.98%", width=240.0, height=126.0, properties={"value": "99.98%", "delta": "+0.4%", "trend": [98.2, 98.9, 99.1, 99.5, 99.8, 99.98]})
    solver_p.connect("web", "cld", label="HTTPS")
    solver_p.connect("mob", "cld", label="mTLS")
    solver_p.connect("cld", "hex1", label="Route")
    solver_p.connect("hex1", "hex2", label="Infer", relation_type="critical")
    solver_p.connect("hex1", "doc", label="Audit")
    solver_p.connect("hex2", "fld", label="Sync")
    solver_p.connect("hex2", "kpi", label="Emit")
    solver_p.render_to_scene(sc_poly, frame_id=fid_poly, theme=ed_pal)
    max_bot_p = max((n.y + n.height for n in solver_p.nodes.values()), default=520.0)
    max_r_p = max((n.x + n.width for n in solver_p.nodes.values()), default=1460.0)
    sc_poly.add_callout_pin(60.0, max_bot_p + 28.0, 1, "Siluetas cerradas con poligono relleno SVG", frame_id=fid_poly)
    sc_poly.add_callout_pin(430.0, max_bot_p + 28.0, 2, "PNG local de usuario embebido en base64", frame_id=fid_poly)
    sc_poly.add_legend_footer(
        60.0, max_bot_p + 72.0, max(1160.0, max_r_p - 60.0),
        swatches=[
            {"label": "Mockups / Nube / Hexagono", "bg": ed_pal.surface, "stroke": ed_pal.border},
            {"label": "Agente Hero", "bg": ed_pal.surface_elevated, "stroke": ed_pal.accent},
            {"label": "Flujo Critico", "bg": ed_pal.surface, "stroke": ed_pal.accent, "is_arrow": True},
        ],
        note="Fase B v12.0: 7 formas polimorficas + assets locales + packs .excalidrawlib.",
        frame_id=fid_poly,
    )
    sc_poly.auto_fit_frame(fid_poly, padding=40.0)
    _export_and_verify("08_polymorphic_shapes_and_user_assets", sc_poly)

    # 9. Real Input Adapter: docker-compose.yml -> BLUEPRINT Topology (v12.1)
    sample_compose = """
services:
  web_portal:
    image: nextjs:14-alpine
    ports:
      - "3000:3000"
    depends_on:
      - edge_gateway
  edge_gateway:
    image: nginx:1.27-alpine
    ports:
      - "443:443"
    depends_on:
      - fastapi_core
  fastapi_core:
    image: python:3.12-fastapi
    depends_on:
      - openai_worker
      - kafka_bus
      - postgres_db
      - redis_cache
  openai_worker:
    image: openai/agent-worker:latest
    depends_on:
      - kafka_bus
  kafka_bus:
    image: bitnami/kafka:3.7
  postgres_db:
    image: postgres:16-alpine
  redis_cache:
    image: redis:7-alpine
"""
    res_dc = sketion.from_source(
        sample_compose,
        source_type="docker_compose",
        style=VisualStyleType.BLUEPRINT,
        title="DOCKER COMPOSE -> TOPOLOGIA CLOUD (ADAPTER v12.1)",
    )
    _export_and_verify("09_adapter_docker_compose_infra", res_dc.scene)

    # 10. Real Input Adapter: Repository AST Scanner on Sketion's own codebase (v12.1)
    res_repo = sketion.from_source(
        workspace_dir,
        source_type="repo",
        style=VisualStyleType.INSTITUTIONAL,
        title="SKETION CODEBASE — MAPA AST DE MODULOS (ADAPTER v12.1)",
    )
    _export_and_verify("10_adapter_repo_architecture_map", res_repo.scene)

    # 11. C4 Container Architecture in Dark BLUEPRINT (v12.2)
    res_c4 = sketion.render(
        payload={
            "level": "Container",
            "system_name": "PayFlow Settlement Platform",
            "actors": [
                {"id": "merchant", "label": "Enterprise Merchant", "role": "Checkout & Dashboard"},
                {"id": "risk_ops", "label": "Risk Compliance Team", "role": "Fraud Audit Console"},
            ],
            "containers": [
                {"id": "web", "label": "Next.js Portal", "tech": "Next.js 15 / React", "shape": "browser", "description": "Merchant Dashboard"},
                {"id": "api", "label": "FastAPI Payment Core", "tech": "Python 3.12 / gRPC", "shape": "hexagon", "is_hero": True, "description": "Saga & Ledger Engine"},
                {"id": "worker", "label": "Settlement Worker", "tech": "Go / Async Workers", "shape": "hexagon", "description": "Clearing & Webhooks"},
                {"id": "db", "label": "PostgreSQL Ledger", "tech": "ACID Primary DB", "shape": "database", "description": "Double-Entry Accounts"},
                {"id": "bus", "label": "Apache Kafka", "tech": "Event Backbone", "shape": "queue", "description": "tx.authorized / tx.settled"},
            ],
            "external_systems": [
                {"id": "stripe", "label": "Stripe Card Network", "tech": "External PSP API", "description": "Acquiring & Payouts"},
                {"id": "openai", "label": "OpenAI Risk Copilot", "tech": "External LLM API", "description": "Anomaly Triage"},
            ],
            "relationships": [
                {"from": "merchant", "to": "web", "label": "HTTPS / TLS", "critical": True},
                {"from": "risk_ops", "to": "api", "label": "SSO / OAuth2"},
                {"from": "web", "to": "api", "label": "REST / JSON", "critical": True},
                {"from": "api", "to": "db", "label": "SQL / ACID", "critical": True},
                {"from": "api", "to": "bus", "label": "Publish Events"},
                {"from": "bus", "to": "worker", "label": "Consume"},
                {"from": "api", "to": "stripe", "label": "HTTPS Charge", "critical": True},
                {"from": "worker", "to": "openai", "label": "Fraud Analysis"},
            ],
        },
        archetype="c4_model",
        style=VisualStyleType.BLUEPRINT,
        title="PAYFLOW PLATFORM — C4 CONTAINER MODEL (v12.2)",
    )
    _export_and_verify("11_c4_container_blueprint", res_c4.scene)

    # 12. Customer Journey Map with Emotion Curve (v12.2)
    res_journey = sketion.render(
        payload={
            "persona": "Staff Engineer adopting Sketion in CI/CD",
            "stages": [
                {"name": "Discovery", "channel": "GitHub README", "action": "Explores gallery and zero-collision SVGs", "emotion": 1, "emotion_label": "+1 Impressed", "opportunity": "Add interactive dual-theme preview"},
                {"name": "First Import", "channel": "CLI Import", "action": "Runs sketion import on docker-compose.yml", "emotion": 2, "emotion_label": "+2 Delighted", "is_hero": True, "opportunity": "Auto-detect K8s + Prisma in monorepos"},
                {"name": "Customization", "channel": "Local Assets", "action": "Maps custom company SVG logos via --assets", "emotion": -1, "emotion_label": "-1 Setup Step", "opportunity": "Auto-scan ./assets folder by default"},
                {"name": "CI Automation", "channel": "GitHub Actions", "action": "Exports dual light/dark SVGs + PDF on PR", "emotion": 1.5, "emotion_label": "+1.5 Confident", "opportunity": "Publish reusable Action workflow"},
                {"name": "Team Adoption", "channel": "Docs & Miro", "action": "Shares Mermaid, Excalidraw & PDF packs", "emotion": 2, "emotion_label": "+2 Champion", "opportunity": "Team-wide shared brand icon registry"},
            ],
        },
        archetype="customer_journey",
        style=VisualStyleType.TECH,
        title="DEVELOPER ADOPTION — CUSTOMER JOURNEY MAP (v12.2)",
    )
    _export_and_verify("12_customer_journey_map", res_journey.scene)

    # 13. Executive Bento KPI Dashboard (v12.2)
    res_bento = sketion.render(
        payload={
            "period": "Q4 2026 // ENGINE TELEMETRY",
            "hero": {
                "title": "Automated Diagrams Certified (Monthly)",
                "value": "48.6K",
                "delta": "+34.2% QoQ",
                "badge": "CORE VOLUME",
                "trend": [19.4, 23.1, 27.8, 33.0, 39.5, 44.2, 48.6],
            },
            "kpis": [
                {"title": "Mean VCS Score", "value": "99.4", "delta": "+1.8 pts", "badge": "QUALITY", "trend": [95.2, 96.4, 97.1, 98.0, 98.9, 99.4]},
                {"title": "Avg Render Time", "value": "8.2 ms", "delta": "-41.0%", "badge": "LATENCY", "trend": [16.0, 14.2, 12.1, 10.5, 9.1, 8.2]},
                {"title": "Zero-Collision Rate", "value": "100%", "delta": "0 leaks", "badge": "GEOMETRY", "trend": [94, 96, 98, 99, 100, 100]},
                {"title": "Offline Brand Pack", "value": "120+", "delta": "+66 SVG", "badge": "ASSETS", "trend": [32, 48, 64, 80, 104, 120]},
            ],
            "breakdown": [
                {"label": "SVG Vector Web", "pct": 58},
                {"label": "Excalidraw JSON", "pct": 27},
                {"label": "PDF / PNG / Mermaid", "pct": 15},
            ],
            "highlights": [
                "C4 + Journey + Bento live",
                "Pure stdlib PDF 1.4 engine",
                "Dual Light/Dark GitHub SVG",
            ],
        },
        archetype="bento_kpi",
        style=VisualStyleType.INSTITUTIONAL,
        title="SKETION PLATFORM — EXECUTIVE BENTO KPI DASHBOARD (v12.2)",
    )
    _export_and_verify("13_bento_kpi_dashboard", res_bento.scene)

    # 14. Terraform HCL -> AWS Cloud Architecture (v12.4)
    sample_tf = '''
resource "aws_cloudfront_distribution" "edge_cdn" {
  origin_domain = aws_apigatewayv2_api.payments_gateway.api_endpoint
}
resource "aws_apigatewayv2_api" "payments_gateway" {
  target = aws_lambda_function.checkout_core.arn
}
resource "aws_lambda_function" "checkout_core" {
  depends_on = [aws_db_instance.ledger_postgres, aws_sqs_queue.settlement_queue, aws_elasticache_cluster.session_redis]
}
resource "aws_sqs_queue" "settlement_queue" {
  fifo_queue = true
}
resource "aws_db_instance" "ledger_postgres" {
  engine = "postgres"
}
resource "aws_elasticache_cluster" "session_redis" {
  engine = "redis"
}
'''
    res_tf = sketion.from_source(
        sample_tf,
        source_type="terraform",
        style=VisualStyleType.BLUEPRINT,
        title="TERRAFORM HCL -> AWS CLOUD ARCHITECTURE (v12.4)",
    )
    _export_and_verify("14_adapter_terraform_aws_cloud", res_tf.scene)
    print("=" * 95)


if __name__ == "__main__":
    generate_showcase()
