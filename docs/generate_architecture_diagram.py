"""
Generador oficial del Blueprint de Arquitectura Técnica de Sketion v13.0
Dogfooding real: compila `docs/sketion_engine_architecture.excalidraw` y `.svg`
usando el propio motor Sketion v13.0 (VCS >= 95, 0 emojis, 0 colisiones, rutas portables).
"""

import os
import sys

workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, workspace_dir)

import sketion
from design.consistency import VisualConsistencyEngine
from render.excalidraw_builder import ExcalidrawScene
from validation.validator import validate_scene


def build_architecture_diagram():
    scene = ExcalidrawScene(roughness=0, bg_color="#FFFFFF")
    fid = scene.add_frame("SKETION v13.0 — ARQUITECTURA TECNICA INTEGRAL DEL REPOSITORIO", 20.0, 20.0, 1880.0, 1280.0)

    logo_path = os.path.join(workspace_dir, "assets", "logo.png")

    # ── CABECERA EDITORIAL (Alto Contraste #0F172A + Logo Oficial) ──
    scene.add_rect(50.0, 48.0, 1820.0, 74.0, bg="#0F172A", stroke="#0F172A", stroke_w=1.5, roundness_type=3, frame_id=fid)
    if os.path.isfile(logo_path):
        scene.add_icon(logo_path, 68.0, 62.0, size=46.0, frame_id=fid)
    scene.add_text(130.0, 60.0, "SKETION DIAGRAM DESIGN ENGINE (v13.0) — ARQUITECTURA TECNICA DEL REPOSITORIO", font_size=16, font_family=2, color="#FFFFFF", frame_id=fid)
    scene.add_text(130.0, 86.0, "Motor determinista 100% Python stdlib (0 dependencias pip) | 10 adaptadores reales | 31 tipos/arquetipos | 8 temas | 7 exportadores | MCP + Studio Web", font_size=11, font_family=2, color="#CBD5E1", frame_id=fid)

    # ── CAPA 1: INTERFACES DE ENTRADA (4 PUERTAS DEL REPOSITORIO) ──
    scene.add_rect(50.0, 140.0, 1820.0, 198.0, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.4, roundness_type=3, frame_id=fid)
    scene.add_text(72.0, 154.0, "1. SUPERFICIES DE ENTRADA Y DISTRIBUCION (INTERFACES DEL REPOSITORIO)", font_size=11, font_family=3, color="#1E293B", frame_id=fid)

    entry_w, entry_h, entry_y = 416.0, 134.0, 184.0
    gap_e = 36.0
    x0 = 72.0
    scene.add_folder_node(
        x0, entry_y, entry_w, entry_h,
        "Python SDK (sketion/__init__.py)",
        "render(), compose(), from_source(), export_dual_theme()",
        badge="SDK v13.0", icon="brand:python", is_hero=False,
        bg="#FFFFFF", stroke="#334155", frame_id=fid,
    )
    scene.add_hexagon_node(
        x0 + (entry_w + gap_e), entry_y, entry_w, entry_h,
        "CLI Unificado (sketion_cli.py)",
        "generate | import | viewer | eval-report | mcp | benchmark",
        badge="CLI", icon="server", is_hero=False,
        bg="#FFFFFF", stroke="#334155", frame_id=fid,
    )
    scene.add_device_mockup(
        x0 + 2 * (entry_w + gap_e), entry_y, entry_w, entry_h,
        "Sketion Studio (human_eval_viewer.py)",
        "Catalogo 53 SVGs + Drag&Drop + Logo + Evaluador A/B",
        device="browser", icon="globe", is_hero=False,
        bg="#FFFFFF", stroke="#2563EB", frame_id=fid,
    )
    scene.add_security_barrier(
        x0 + 3 * (entry_w + gap_e), entry_y, entry_w, entry_h,
        "MCP Server (sketion_mcp_server.py)",
        ["JSON-RPC 2.0 sobre stdio (0 deps)", "6 tools: compose, render, import, icons, storyboard, validate"],
        badge="MCP STDIO", bg="#FFFFFF", stroke="#334155", icon="shield", frame_id=fid,
    )

    # Conectores hacia el Pipeline Central
    for i in range(4):
        cx = x0 + i * (entry_w + gap_e) + entry_w * 0.5
        scene.add_arrow(cx, entry_y + entry_h, cx, 360.0, stroke="#2563EB" if i == 2 else "#64748B", stroke_w=1.6, frame_id=fid)

    # ── CAPA 2: PIPELINE DE COMPILACION DE 6 ETAPAS (EL CORAZON DEL MOTOR) ──
    scene.add_rect(50.0, 360.0, 1820.0, 320.0, bg="#F8FAFC", stroke="#2563EB", stroke_w=1.6, roundness_type=3, frame_id=fid)
    scene.add_text(72.0, 376.0, "2. PIPELINE DE COMPILACION DETERMINISTA (MODULOS CORE DEL REPOSITORIO)", font_size=11, font_family=3, color="#1D4ED8", frame_id=fid)

    stages = [
        ("E1. ADAPTADORES", "adapters/", "10 fuentes reales: SQL, Prisma, Docker, K8s, Terraform HCL, OpenAPI, Minutas, MD, CSV y Repo AST (Py/TS/JS).", "ADAPTERS", "layers", False),
        ("E2. SEMANTICA & TIPOS", "semantic/ + visual_intelligence/", "ContentModel, BrandRegistry (80+ marcas), 27 tipos canonicos y 4 arquetipos v12 (C4, Journey, Bento, Table).", "INTELLIGENCE", "brain", False),
        ("E3. LAYOUT & RUTEO", "composition/ + layout/", "LayoutSolver (Hierarchical, Swimlane, Network, Radial), ManhattanRouter (0 perforaciones) y StoryboardComposer.", "CORE HERO", "cpu", True),
        ("E4. TEMAS & RENDER", "design/ + render/", "ThemeEngine (8 estilos: TECH, MONO chroma=0, OBSIDIAN B&N, BLUEPRINT), ExcalidrawScene y SVGL/Iconoir.", "RENDER", "sparkles", False),
        ("E5. VALIDACION VCS", "validation/ + repair/", "VCS >= 95, contraste WCAG AA, 0 emojis, ClosedLoopRepair y taxonomia de fallos F01..F12 + DAS.", "QUALITY GATE", "shield", False),
        ("E6. EXPORTACION", "export/", "7 formatos 100% stdlib: .excalidraw, .svg, .pdf (con logos XObject), .pptx (editable), .png, .mmd, .miro.", "MULTICHANNEL", "share", False),
    ]

    st_w, st_h, st_gap = 274.0, 224.0, 26.0
    st_y = 412.0
    for idx, (st_title, st_mod, st_desc, st_badge, st_ico, is_h) in enumerate(stages):
        sx = 72.0 + idx * (st_w + st_gap)
        c_bg = "#EFF6FF" if is_h else "#FFFFFF"
        c_stroke = "#2563EB" if is_h else "#CBD5E1"
        scene.add_quad_card(
            sx, st_y, st_w, st_h,
            st_title,
            f"[{st_mod}]\n{st_desc}",
            badge=st_badge,
            icon=st_ico,
            bg=c_bg,
            stroke=c_stroke,
            text_color="#0F172A",
            is_hero=is_h,
            frame_id=fid,
        )
        if idx < len(stages) - 1:
            ax1 = sx + st_w
            ax2 = sx + st_w + st_gap
            ay = st_y + st_h * 0.5
            scene.add_arrow(ax1, ay, ax2, ay, stroke="#2563EB" if (is_h or idx == 1) else "#64748B", stroke_w=2.0, frame_id=fid)

    # Conectores hacia las capas inferiores (Assets, Empaquetado y Salidas)
    scene.add_arrow(360.0, 680.0, 360.0, 706.0, stroke="#64748B", stroke_w=1.6, frame_id=fid)
    scene.add_arrow(960.0, 680.0, 960.0, 706.0, stroke="#2563EB", stroke_w=1.8, frame_id=fid)
    scene.add_arrow(1560.0, 680.0, 1560.0, 706.0, stroke="#64748B", stroke_w=1.6, frame_id=fid)

    # ── CAPA 3: 3 BLOQUES DE SOPORTE (ASSETS, EMPAQUETADO/CI Y SALIDAS) ──
    b_y, b_h = 706.0, 330.0
    b_w, b_gap = 584.0, 34.0

    # Bloque 3A: Catálogo de Assets & Resolucion Hibrida
    b1x = 50.0
    scene.add_rect(b1x, b_y, b_w, b_h, bg="#FFFFFF", stroke="#CBD5E1", stroke_w=1.4, roundness_type=3, frame_id=fid)
    scene.add_text(b1x + 20.0, b_y + 16.0, "3A. CATALOGO DE ASSETS & RESOLVER (assets/ + render/remote_assets.py)", font_size=11, font_family=3, color="#0F172A", frame_id=fid)
    scene.add_database_cylinder(
        b1x + 20.0, b_y + 48.0, 260.0, 118.0,
        "Pack Offline Curado",
        "52 marcas (color/dark/mono) + 14 Iconoir",
        badge="OFFLINE CACHE", icon="brand:postgresql", bg="#F8FAFC", stroke="#334155", frame_id=fid,
    )
    scene.add_cloud_node(
        b1x + 302.0, b_y + 48.0, 260.0, 128.0,
        "APIs SVGL + Iconify",
        "Descarga opcional + sanitize_svg XSS",
        badge="REMOTE OPT-IN", icon="cloud", bg="#F8FAFC", stroke="#2563EB", frame_id=fid,
    )
    scene.add_document_node(
        b1x + 20.0, b_y + 188.0, 542.0, 118.0,
        "Assets Locales del Usuario (--assets / Studio Upload) + 3 .excalidrawlib",
        "Incrusta logos PNG/SVG corporativos en .excalidraw, .svg, .pptx y .pdf (con /SMask alfa).",
        badge="USER BRANDING", icon="file", bg="#F8FAFC", stroke="#334155", frame_id=fid,
    )

    # Bloque 3B: Estructura del Repositorio, Empaquetado y CI/CD
    b2x = b1x + b_w + b_gap
    scene.add_rect(b2x, b_y, b_w, b_h, bg="#FFFFFF", stroke="#2563EB", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_text(b2x + 20.0, b_y + 16.0, "3B. EMPAQUETADO MODERNO, CI MULTI-OS Y DISTRIBUCION", font_size=11, font_family=3, color="#1D4ED8", frame_id=fid)
    scene.add_folder_node(
        b2x + 20.0, b_y + 48.0, 262.0, 120.0,
        "Modulos en pyproject.toml",
        "sketion, adapters, composition, design, export, layout, render, repair, semantic, validation",
        badge="WHEEL v13.0", icon="brand:python", bg="#EFF6FF", stroke="#2563EB", frame_id=fid,
    )
    scene.add_folder_node(
        b2x + 302.0, b_y + 48.0, 262.0, 120.0,
        "Legacy Excluido del Wheel",
        "engines/, rendering/, architecture/ aislados; templates/ preservados como referencia",
        badge="EXCLUDED", icon="layers", bg="#F8FAFC", stroke="#64748B", frame_id=fid,
    )
    scene.add_kpi_sparkline_card(
        b2x + 20.0, b_y + 184.0, 262.0, 126.0,
        "CI Offline + Holdout Multi-OS",
        "73/73 + 10/10",
        delta="100% PASS",
        trend=[43, 50, 57, 61, 66, 70, 73],
        badge="GITHUB CI",
        is_hero=True,
        bg="#FFFFFF",
        stroke="#059669",
        frame_id=fid,
    )
    scene.add_document_node(
        b2x + 302.0, b_y + 184.0, 262.0, 126.0,
        "Deploy & Release Kit",
        "Dockerfile + action.yml + publish.yml (PyPI OIDC) + DEPLOY.md",
        badge="LAUNCH READY", icon="brand:docker", bg="#F8FAFC", stroke="#334155", frame_id=fid,
    )

    # Bloque 3C: Salidas Multicanal & Flujo de Uso Real
    b3x = b2x + b_w + b_gap
    scene.add_rect(b3x, b_y, b_w, b_h, bg="#FFFFFF", stroke="#CBD5E1", stroke_w=1.4, roundness_type=3, frame_id=fid)
    scene.add_text(b3x + 20.0, b_y + 16.0, "3C. SALIDAS MULTICANAL & COMANDOS DE PRODUCCION", font_size=11, font_family=3, color="#0F172A", frame_id=fid)
    scene.add_streaming_pipe(
        b3x + 20.0, b_y + 48.0, 544.0, 114.0,
        "7 Exportadores Nativos (0 dependencias pip)",
        [".excalidraw | .svg | .pdf (XObject) | .pptx (editable)", ".png | .mmd (Mermaid) | .miro.json | Dual <picture>"],
        badge="EXPORT PIPE", bg="#F8FAFC", stroke="#2563EB", icon="share", frame_id=fid,
    )
    scene.add_code_block(
        b3x + 20.0, b_y + 178.0, 544.0, 134.0,
        "COMANDOS CLI & MCP DE PRODUCCION",
        [
            "python3 sketion_cli.py import main.tf --style obsidian -o aws.pptx",
            "python3 sketion_cli.py generate 'Core' --archetype c4_model --dual-theme -o c4.svg",
            "python3 sketion_cli.py viewer --serve      # Sketion Studio v13.0",
            "python3 sketion_cli.py mcp                # Servidor MCP stdio",
        ],
        lang="BASH",
        is_dark=True,
        frame_id=fid,
    )

    # ── CALLOUTS FINALES + LEYENDA ──
    scene.add_callout_pin(56.0, 1060.0, 1, "Cero deps: 100% Python stdlib (PDF, PPTX y MCP)", bg="#F8FAFC", stroke="#2563EB", frame_id=fid)
    scene.add_callout_pin(680.0, 1060.0, 2, "Certificado: 73/73 CI + 10/10 Holdout Multi-OS", bg="#F8FAFC", stroke="#047857", frame_id=fid)
    scene.add_callout_pin(1310.0, 1060.0, 3, "8 estilos oficiales: MONO (chroma=0) y OBSIDIAN", bg="#F8FAFC", stroke="#334155", frame_id=fid)

    scene.add_legend_footer(
        50.0, 1112.0, 1820.0,
        swatches=[
            {"label": "Modulo Core / Estandar", "bg": "#FFFFFF", "stroke": "#CBD5E1"},
            {"label": "Nucleo Hero / Foco Critico", "bg": "#EFF6FF", "stroke": "#2563EB"},
            {"label": "Flujo de Datos / Compilacion", "bg": "#FFFFFF", "stroke": "#2563EB", "is_arrow": True},
            {"label": "Calidad Certificada", "bg": "#FFFFFF", "stroke": "#059669"},
        ],
        note="Sketion v13.0 — Arquitectura Tecnica generada de forma autonoma por el propio motor (dogfooding).",
        frame_id=fid,
    )
    scene.auto_fit_frame(fid, padding=36.0)

    out_dir = os.path.join(workspace_dir, "docs")
    os.makedirs(out_dir, exist_ok=True)
    exc_path = os.path.join(out_dir, "sketion_engine_architecture.excalidraw")
    svg_path = os.path.join(out_dir, "sketion_engine_architecture.svg")
    scene.save(exc_path)
    sketion.export(scene, svg_path, format="svg")

    vcs = VisualConsistencyEngine.evaluate_scene(scene.to_dict())
    _, val = validate_scene(exc_path)
    print(f"[TECH ARCH] VCS={vcs.vcs_score} passed={vcs.passed} val={val.sketion_overall_score} valid={val.is_valid} findings={vcs.findings}")
    print(f"  -> {exc_path}\n  -> {svg_path}")


if __name__ == "__main__":
    build_architecture_diagram()
