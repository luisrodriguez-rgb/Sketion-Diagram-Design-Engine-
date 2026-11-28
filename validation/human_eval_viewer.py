"""
Sketion Studio — Interactive Viewer, Live Playground & Blind Human A/B Evaluator (v12.5)
Aplicación web autocontenida (cero dependencias externas) con:
  - Logo oficial de Sketion (assets/logo.png) integrado en la cabecera
  - Interfaz bilingüe ES / EN con selector instantáneo
  - Modo oscuro puro Blanco y Negro (Obsidian #09090B / #FAFAFA)
  - Catálogo completo embebido inline: 14 Destacados + 27 Tipos Canónicos + Formas Semánticas (0 404s)
  - Zoom real por ancho de SVG + Drag-to-Pan sin recorte superior ni pérdida de scroll
  - Live Playground con presets empresariales y técnicos + descarga SVG / Excalidraw / PDF / PPTX / Mermaid
  - Evaluador Humano Ciego A/B con 4 pares nuevos no repetidos, tabla de historial en vivo e histograma F01..F12
"""

import base64
import html
import http.server
import json
import os
import socketserver
import tempfile
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional

from design.theme_engine import VisualStyleType
from export import export_scene
from export.svg_exporter import SVGExporter
from render.excalidraw_builder import ExcalidrawScene
from validation.failure_taxonomy import FailureAuditor


STYLE_MAP_LOCAL: Dict[str, VisualStyleType] = {
    "institutional": VisualStyleType.INSTITUTIONAL,
    "mono": VisualStyleType.MONO,
    "obsidian": VisualStyleType.OBSIDIAN,
    "tech": VisualStyleType.TECH,
    "blueprint": VisualStyleType.BLUEPRINT,
    "editorial": VisualStyleType.EDITORIAL,
    "engineering": VisualStyleType.ENGINEERING,
    "education": VisualStyleType.EDUCATION,
    "neutral": VisualStyleType.NEUTRAL,
}


def _load_logo_data_uri(root_dir: Path) -> str:
    logo_path = root_dir / "assets" / "logo.png"
    if not logo_path.is_file():
        return ""
    b64 = base64.b64encode(logo_path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def _build_flat_box_baseline_svg(title: str, labels: List[str]) -> str:
    """Construye un diagrama baseline monocultivo (cajas planas) para evaluación ciega A/B."""
    sc = ExcalidrawScene(roughness=1, bg_color="#FFFFFF")
    fid = sc.add_frame(title, 20.0, 20.0, 1180.0, 320.0)
    x0, y0, bw, bh, gap = 50.0, 120.0, 165.0, 82.0, 42.0
    for i, lbl in enumerate(labels[:5]):
        bx = x0 + i * (bw + gap)
        sc.add_rect(bx, y0, bw, bh, bg="#FFFFFF", stroke="#111111", stroke_w=1.4, roundness_type=0, frame_id=fid)
        t_el = sc.add_text(bx + 10.0, y0 + 28.0, lbl[:22], font_size=12, font_family=2, color="#111111", align="center", frame_id=fid)
        t_el["width"] = bw - 20.0
        if i < min(5, len(labels)) - 1:
            sc.add_arrow(bx + bw, y0 + bh * 0.5, bx + bw + gap, y0 + bh * 0.5, stroke="#111111", stroke_w=1.2, frame_id=fid)
    sc.auto_fit_frame(fid, padding=36.0)
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "base.svg")
        SVGExporter.export(sc.to_dict(), p)
        return Path(p).read_text(encoding="utf-8")


def _scene_to_svg_str(scene: Any) -> str:
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "out.svg")
        export_scene(scene, p, format="svg")
        return Path(p).read_text(encoding="utf-8")


def _render_style_variants() -> Dict[str, Dict[str, Any]]:
    """Genera 5 variantes reales de estilo (INSTITUTIONAL, MONO, OBSIDIAN B&W, TECH, BLUEPRINT) en SVG inline."""
    import sketion

    payload = {
        "level": "Container",
        "system_name": "Plataforma Corporativa de Operaciones",
        "actors": [{"id": "dir", "label": "Dirección Operativa", "role": "Gobierno & KPIs"}],
        "containers": [
            {"id": "web", "label": "Portal Ejecutivo", "tech": "Next.js / Web", "shape": "browser", "description": "Panel y Reportes"},
            {"id": "api", "label": "Motor de Negocio", "tech": "FastAPI / Core", "shape": "hexagon", "is_hero": True, "description": "Reglas y Aprobaciones"},
            {"id": "db", "label": "PostgreSQL ERP", "tech": "ACID Ledger", "shape": "database", "description": "Contratos y Facturas"},
        ],
        "external_systems": [{"id": "stripe", "label": "Pasarela Stripe", "tech": "Cobros B2B", "description": "Conciliación Bancaria"}],
        "relationships": [
            {"from": "dir", "to": "web", "label": "HTTPS", "critical": True},
            {"from": "web", "to": "api", "label": "REST / JSON", "critical": True},
            {"from": "api", "to": "db", "label": "SQL"},
            {"from": "api", "to": "stripe", "label": "Cobros"},
        ],
    }

    styles = [
        ("INSTITUTIONAL", VisualStyleType.INSTITUTIONAL),
        ("MONO", VisualStyleType.MONO),
        ("OBSIDIAN", VisualStyleType.OBSIDIAN),
        ("TECH", VisualStyleType.TECH),
        ("BLUEPRINT", VisualStyleType.BLUEPRINT),
    ]
    variants: Dict[str, Dict[str, Any]] = {}
    for key, st_enum in styles:
        res = sketion.render(payload=payload, archetype="c4_model", style=st_enum, title=f"ESTILO {key} — PLATAFORMA CORPORATIVA")
        variants[key] = {
            "svg": _scene_to_svg_str(res.scene),
            "vcs": res.vcs_score,
            "explain": res.explain(),
        }
    return variants


def _build_fresh_ab_pairs() -> List[Dict[str, Any]]:
    """Genera 4 pares ciegos A/B NUEVOS (sin repetir diagramas de la galería) enfocados en empresa y datos."""
    import sketion

    pairs: List[Dict[str, Any]] = []

    # Par 1: Matriz Comparativa Empresarial (ERP Cloud vs Legacy vs Híbrido)
    r1 = sketion.render(
        payload={
            "columns": [
                {"name": "Cloud ERP Modular", "subtitle": "Arquitectura API-First", "is_hero": True},
                {"name": "ERP On-Premise", "subtitle": "Licencia Perpetua", "is_hero": False},
                {"name": "Hojas de Cálculo", "subtitle": "Operación Manual", "is_hero": False},
            ],
            "rows": [
                {"criterion": "Cierre Contable Automatizado", "values": ["YES", "PARTIAL", "NO"]},
                {"criterion": "Integración Bancaria en Vivo", "values": ["NATIVE", "PARTIAL", "NO"]},
                {"criterion": "Auditoría y Trazabilidad SOX", "values": ["YES", "YES", "NO"]},
                {"criterion": "Tiempo de Despliegue", "values": ["6 semanas", "11 meses", "Inmediato"]},
                {"criterion": "Costo Total a 3 Años", "values": ["Óptimo", "Alto CapEx", "Errores Altos"]},
            ],
        },
        archetype="comparison_table",
        style=VisualStyleType.INSTITUTIONAL,
        title="EVALUACION DE PLATAFORMA ERP CORPORATIVA",
    )
    pairs.append({
        "id": "ab_fresh_01_erp_matrix",
        "title": "Evaluación de Proveedores ERP Corporativo",
        "prompt": "Matriz comparativa ejecutiva de 3 opciones de ERP (Cloud Modular, On-Premise, Manual) con 5 criterios clave.",
        "candidate_svg": _scene_to_svg_str(r1.scene),
        "baseline_svg": _build_flat_box_baseline_svg("ERP Comparison", ["Cloud ERP", "On-Premise", "Manual Sheets", "Cierre Contable", "Costo 3 Años"]),
    })

    # Par 2: Modelo Relacional Facturación Hospitalaria (SQL -> ER)
    sql_hosp = """
    CREATE TABLE aseguradoras (id UUID PRIMARY KEY, nombre VARCHAR(80), codigo_habilitacion VARCHAR(20));
    CREATE TABLE polizas (id UUID PRIMARY KEY, aseguradora_id UUID REFERENCES aseguradoras(id), plan VARCHAR(40), tope_anual INT);
    CREATE TABLE radicado_glosas (id UUID PRIMARY KEY, poliza_id UUID REFERENCES polizas(id), valor_cop INT, estado VARCHAR(20));
    """
    r2 = sketion.from_source(sql_hosp, source_type="sql", title="MODELO ER — FACTURACION Y GLOSAS HOSPITALARIAS")
    pairs.append({
        "id": "ab_fresh_02_hospital_billing_er",
        "title": "Modelo Relacional de Facturación y Glosas",
        "prompt": "Compilación directa de SQL DDL hospitalario (aseguradoras, polizas, radicado_glosas) con claves PK/FK.",
        "candidate_svg": _scene_to_svg_str(r2.scene),
        "baseline_svg": _build_flat_box_baseline_svg("Facturacion Hospitalaria", ["Aseguradoras", "Polizas", "Radicado Glosas", "Auditoría", "Pagos"]),
    })

    # Par 3: Cadena de Valor Logística Retail Omni-Canal
    r3 = sketion.render(
        payload={
            "title": "CADENA DE VALOR — LOGISTICA RETAIL OMNICANAL",
            "stages": [
                {"label": "Abastecimiento", "description": "Proveedores regionales y órdenes EDI"},
                {"label": "Centro Distribución", "description": "Cross-docking automatizado 24h"},
                {"label": "Fulfillment Dark-Store", "description": "Picking asistido en 12 min", "is_hero": True},
                {"label": "Última Milla", "description": "Ruteo dinámico y entrega en 2h"},
                {"label": "Postventa & Devoluciones", "description": "Logística inversa y NPS 78+"},
            ],
        },
        archetype="value_chain",
        audience="operations",
    )
    pairs.append({
        "id": "ab_fresh_03_retail_value_chain",
        "title": "Cadena de Valor Logística Retail Omnicanal",
        "prompt": "Cadena de valor operativa de 5 eslabones con foco Hero en Fulfillment Dark-Store.",
        "candidate_svg": _scene_to_svg_str(r3.scene),
        "baseline_svg": _build_flat_box_baseline_svg("Logistica Omnicanal", ["Abastecimiento", "CEDIS", "Dark-Store", "Ultima Milla", "Postventa"]),
    })

    # Par 4: Tablero Ejecutivo FinOps en Modo Oscuro Obsidian (Blanco y Negro)
    r4 = sketion.render(
        payload={
            "period": "FY 2026 // FINOPS BOARD",
            "hero": {
                "title": "Ahorro Anualizado en Infraestructura Cloud",
                "value": "$640K",
                "delta": "-31.5% Costo",
                "badge": "FINOPS HERO",
                "trend": [980, 920, 860, 790, 720, 680, 640],
            },
            "kpis": [
                {"title": "Uso de Instancias Spot", "value": "68%", "delta": "+24%", "badge": "COMPUTE", "trend": [28, 35, 44, 52, 61, 68]},
                {"title": "Costo por 1M Requests", "value": "$0.19", "delta": "-42%", "badge": "UNIT ECON", "trend": [0.34, 0.31, 0.27, 0.24, 0.21, 0.19]},
                {"title": "Recursos Etiquetados", "value": "98.7%", "delta": "+11%", "badge": "GOBIERNO", "trend": [84, 88, 91, 94, 97, 98.7]},
                {"title": "Alertas Anomalías <5m", "value": "100%", "delta": "SLA OK", "badge": "CONTROL", "trend": [90, 93, 96, 98, 100, 100]},
            ],
            "breakdown": [
                {"label": "Kubernetes Compute", "pct": 49},
                {"label": "Bases de Datos RDS", "pct": 33},
                {"label": "Storage & Egress", "pct": 18},
            ],
            "highlights": [
                "Rightsizing semanal automático",
                "Presupuestos por unidad de negocio",
                "Cero discos huérfanos en producción",
            ],
        },
        archetype="bento_kpi",
        style=VisualStyleType.OBSIDIAN,
        title="FINOPS EXECUTIVE BOARD — ESTILO OBSIDIAN B&W",
    )
    pairs.append({
        "id": "ab_fresh_04_finops_obsidian",
        "title": "Tablero FinOps Ejecutivo (Obsidian B&W)",
        "prompt": "Dashboard Bento KPI de FinOps en modo oscuro puro blanco y negro con sparklines y mezcla de gasto.",
        "candidate_svg": _scene_to_svg_str(r4.scene),
        "baseline_svg": _build_flat_box_baseline_svg("FinOps KPIs", ["Ahorro $640K", "Spot 68%", "Unit Cost $0.19", "Tags 98.7%", "Compute 49%"]),
    })

    return pairs


def _collect_gallery_catalog(root_dir: Path, custom_gallery_dir: Optional[str]) -> List[Dict[str, Any]]:
    """Recopila TODO el catálogo vectorial (Destacados + 27 Tipos Canónicos + Formas Semánticas) inline."""
    items: List[Dict[str, Any]] = []
    sources: List[tuple] = []
    if custom_gallery_dir:
        sources.append(("featured", Path(custom_gallery_dir)))
    else:
        sources.append(("featured", root_dir / "docs" / "gallery" / "showcase_v11"))
        sources.append(("canonical27", root_dir / "docs" / "gallery" / "27_types"))
        sources.append(("shapes", root_dir / "docs" / "gallery" / "shapes"))

    for cat, folder in sources:
        if not folder.is_dir():
            continue
        for svg_f in sorted(folder.glob("*.svg")):
            svg_raw = svg_f.read_text(encoding="utf-8", errors="replace")
            items.append({
                "id": f"{cat}:{svg_f.stem}",
                "slug": svg_f.stem,
                "category": cat,
                "label": svg_f.stem.replace("_", " ").title(),
                "size_kb": round(svg_f.stat().st_size / 1024.0, 1),
                "svg": svg_raw,
            })
    return items


def generate_viewer_html(output_path: str,
                         gallery_dir: Optional[str] = None,
                         title: str = "Sketion Studio v12.5 — Galería, Playground en Vivo y Evaluador A/B") -> str:
    """
    Genera Sketion Studio (HTML estático 100% autocontenido, bilingüe ES/EN, logo oficial,
    catálogo completo embebido inline, zoom/pan sin recortes, Obsidian B&W y Evaluador A/B fresco).
    """
    root_dir = Path(__file__).resolve().parent.parent
    showcase_items = _collect_gallery_catalog(root_dir, gallery_dir)
    style_variants = _render_style_variants()
    ab_pairs = _build_fresh_ab_pairs()
    taxonomy = FailureAuditor.get_taxonomy_catalog()
    logo_uri = _load_logo_data_uri(root_dir)

    app_data = {
        "showcase": showcase_items,
        "styles": style_variants,
        "ab_pairs": ab_pairs,
        "taxonomy": taxonomy,
    }
    json_payload = json.dumps(app_data, ensure_ascii=False).replace("</", "<\\/")

    logo_img_html = (
        f'<img src="{logo_uri}" alt="Sketion Logo" class="brand-logo"/>'
        if logo_uri else ""
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{html.escape(title)}</title>
<style>
  :root {{
    --bg: #FAFAFA; --surface: #FFFFFF; --elevated: #F4F4F5; --border: #D4D4D8;
    --text: #09090B; --muted: #52525B; --accent: #09090B; --accent-fg: #FFFFFF;
    --accent-soft: #2563EB; --ok: #059669; --err: #DC2626;
  }}
  [data-theme="dark"] {{
    --bg: #09090B; --surface: #121214; --elevated: #1C1C1F; --border: #2E2E32;
    --text: #FAFAFA; --muted: #A1A1AA; --accent: #FFFFFF; --accent-fg: #09090B;
    --accent-soft: #FFFFFF; --ok: #E4E4E7; --err: #F87171;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: Inter, -apple-system, BlinkMacSystemFont, sans-serif; background: var(--bg); color: var(--text); }}
  header {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 12px 22px; background: var(--surface); border-bottom: 1px solid var(--border); position: sticky; top: 0; z-index: 30; flex-wrap: wrap; }}
  .brand-wrap {{ display: flex; align-items: center; gap: 10px; }}
  .brand-logo {{ width: 34px; height: 34px; border-radius: 8px; border: 1px solid var(--border); object-fit: cover; display: block; }}
  header h1 {{ margin: 0; font-size: 15px; letter-spacing: 0.03em; display: flex; align-items: center; gap: 8px; }}
  .badge-ver {{ font-size: 11px; padding: 2px 8px; border-radius: 999px; background: var(--elevated); border: 1px solid var(--border); color: var(--text); font-family: ui-monospace, monospace; }}
  .tabs {{ display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }}
  button, select, input[type="text"] {{ font: inherit; border-radius: 8px; border: 1px solid var(--border); background: var(--surface); color: var(--text); padding: 7px 12px; font-size: 13px; }}
  button {{ cursor: pointer; transition: background 0.12s ease, border-color 0.12s ease; }}
  button:hover {{ border-color: var(--text); }}
  button.active, button.primary {{ background: var(--accent); color: var(--accent-fg); border-color: var(--accent); font-weight: 600; }}
  textarea {{ width: 100%; min-height: 155px; border-radius: 10px; border: 1px solid var(--border); background: var(--elevated); color: var(--text); padding: 12px; font-family: ui-monospace, SFMono-Regular, monospace; font-size: 12px; resize: vertical; }}
  main {{ max-width: 1480px; margin: 0 auto; padding: 18px 22px 48px; }}
  .panel {{ display: none; }}
  .panel.active {{ display: block; }}
  .card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px; margin-bottom: 16px; }}
  .toolbar {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; margin-bottom: 12px; }}
  .toolbar-group {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}

  /* Viewport SIN bug de flexbox center+transform: scroll real en las 4 direcciones + drag-to-pan */
  .svg-viewport {{
    position: relative; background: var(--elevated); border: 1px solid var(--border); border-radius: 10px;
    overflow: auto; height: 64vh; min-height: 440px; padding: 20px; cursor: grab; user-select: none;
  }}
  .svg-viewport.dragging {{ cursor: grabbing; }}
  .svg-canvas {{ display: inline-block; min-width: 100%; text-align: center; }}
  .svg-canvas svg {{ display: block; margin: 0 auto; height: auto; max-width: none; border-radius: 6px; box-shadow: 0 4px 20px rgba(0, 0, 0, 0.10); }}

  .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 16px; }}
  .studio-grid {{ display: grid; grid-template-columns: 400px 1fr; gap: 16px; align-items: start; }}
  @media (max-width: 1024px) {{ .studio-grid {{ grid-template-columns: 1fr; }} }}
  .showcase-bar {{ display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 12px; max-height: 150px; overflow-y: auto; padding: 2px 0; }}
  .meta-row {{ display: flex; gap: 10px; align-items: center; flex-wrap: wrap; font-size: 12px; color: var(--muted); margin-bottom: 10px; }}
  .pill {{ display: inline-block; padding: 3px 10px; border-radius: 999px; background: var(--elevated); border: 1px solid var(--border); font-family: ui-monospace, monospace; font-size: 11px; color: var(--text); }}
  .pill.ok {{ border-color: var(--ok); color: var(--ok); }}
  .pill.warn {{ border-color: #D97706; color: #D97706; }}
  pre {{ background: var(--elevated); border: 1px solid var(--border); border-radius: 8px; padding: 12px; overflow: auto; font-size: 12px; white-space: pre-wrap; margin: 8px 0 0; }}
  .tax-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 8px; margin-top: 10px; }}
  .tax-chip {{ text-align: left; padding: 8px 10px; font-size: 12px; border-radius: 8px; }}
  .tax-chip.selected {{ background: #FEE2E2; border-color: #DC2626; color: #7F1D1D; }}
  [data-theme="dark"] .tax-chip.selected {{ background: #2E1010; border-color: #F87171; color: #FECACA; }}
  .sliders {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 10px; margin: 12px 0; }}
  .slider-item {{ background: var(--elevated); padding: 10px; border-radius: 8px; font-size: 12px; }}
  .slider-item input {{ width: 100%; }}
  .stats-row {{ display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 14px; }}
  .stat-box {{ flex: 1; min-width: 150px; background: var(--elevated); border: 1px solid var(--border); border-radius: 10px; padding: 12px; }}
  .stat-val {{ font-size: 22px; font-weight: 700; color: var(--text); }}
  .hist-bar {{ display: flex; align-items: center; gap: 8px; font-size: 12px; margin: 4px 0; }}
  .hist-fill {{ height: 10px; border-radius: 999px; background: var(--text); min-width: 8px; }}
  table.eval-tbl {{ width: 100%; border-collapse: collapse; font-size: 12px; margin-top: 12px; }}
  table.eval-tbl th, table.eval-tbl td {{ border: 1px solid var(--border); padding: 7px 10px; text-align: left; }}
  table.eval-tbl th {{ background: var(--elevated); }}
  .drop-zone {{ border: 1.5px dashed var(--border); border-radius: 10px; padding: 12px; text-align: center; font-size: 12px; color: var(--muted); background: var(--elevated); margin-bottom: 10px; cursor: pointer; transition: border-color 0.15s ease; }}
  .drop-zone.over {{ border-color: var(--text); color: var(--text); }}
</style>
</head>
<body>
<header>
  <div class="brand-wrap">
    {logo_img_html}
    <h1>SKETION STUDIO <span class="badge-ver">v13.0</span></h1>
  </div>
  <div class="tabs">
    <button class="tab-btn active" data-tab="gallery" data-i18n="tab_gallery">1. Catálogo Completo</button>
    <button class="tab-btn" data-tab="studio" data-i18n="tab_studio">2. Playground en Vivo</button>
    <button class="tab-btn" data-tab="styles" data-i18n="tab_styles">3. Estilos + Traza</button>
    <button class="tab-btn" data-tab="ab" data-i18n="tab_ab">4. Evaluación A/B (F01-F12)</button>
    <button id="langToggle" title="Switch ES/EN">EN</button>
    <button id="themeToggle" data-i18n="btn_dark_ui">Oscuro B&amp;N</button>
  </div>
</header>
<main>
  <!-- TAB 1: CATALOGO COMPLETO (14 DESTACADOS + 27 CANONICOS + FORMAS) -->
  <section id="tab-gallery" class="panel active">
    <div class="card">
      <div class="toolbar">
        <div class="toolbar-group">
          <button class="cat-btn active" data-cat="featured" data-i18n="cat_featured">Destacados</button>
          <button class="cat-btn" data-cat="canonical27" data-i18n="cat_canonical">27 Tipos Canónicos</button>
          <button class="cat-btn" data-cat="shapes" data-i18n="cat_shapes">Formas</button>
          <button class="cat-btn" data-cat="all" data-i18n="cat_all">Todos</button>
          <input type="text" id="gallerySearch" data-i18n-placeholder="search_ph" placeholder="Buscar diagrama (ej. c4, gantt, docker, bento)..." style="min-width: 240px;"/>
          <span class="pill" id="galleryCountPill"></span>
        </div>
        <div class="toolbar-group">
          <button id="galZoomOut">-</button>
          <span class="pill" id="galZoomLbl">100%</span>
          <button id="galZoomIn">+</button>
          <button id="galZoomFit" data-i18n="btn_fit">Ajustar</button>
          <button class="primary" id="galDownloadSvg" data-i18n="btn_dl_svg">Descargar SVG</button>
          <button id="galCopySvg" data-i18n="btn_copy_svg">Copiar SVG</button>
        </div>
      </div>
      <div class="showcase-bar" id="galleryButtons"></div>
      <div class="meta-row" id="galleryMeta"></div>
      <div class="svg-viewport" id="galViewport"><div class="svg-canvas" id="galleryStage"></div></div>
    </div>
  </section>

  <!-- TAB 2: LIVE PLAYGROUND (EMPRESA + TECH -> SVG / EXCALIDRAW / PDF / PPTX / MERMAID) -->
  <section id="tab-studio" class="panel">
    <div class="studio-grid">
      <div class="card" style="margin:0;">
        <div class="meta-row"><strong data-i18n="studio_cfg">Entrada y Ejemplos</strong> <span class="pill" id="apiStatusPill">...</span></div>
        <div class="toolbar-group" style="margin-bottom:10px;">
          <select id="studioMode" style="flex:1;">
            <option value="compose" data-i18n="mode_compose">Prompt Natural (compose)</option>
            <option value="import" data-i18n="mode_import">Fuente Real (SQL / Prisma / Docker / K8s / Terraform / MD / CSV)</option>
            <option value="render" data-i18n="mode_render">Arquetipo Estructurado (C4 / Journey / Bento / Tabla / Cadena de Valor)</option>
          </select>
        </div>
        <div class="toolbar-group" style="margin-bottom:10px;">
          <select id="studioStyle" style="flex:1;">
            <option value="institutional">Estilo: INSTITUTIONAL</option>
            <option value="mono">Estilo: MONO (Grises Puros)</option>
            <option value="obsidian">Estilo: OBSIDIAN (Oscuro B&amp;N)</option>
            <option value="tech">Estilo: TECH</option>
            <option value="blueprint">Estilo: BLUEPRINT</option>
            <option value="editorial">Estilo: EDITORIAL</option>
            <option value="engineering">Estilo: ENGINEERING</option>
            <option value="education">Estilo: EDUCATION</option>
          </select>
          <select id="studioArchetype" style="flex:1;">
            <option value="customer_journey">customer_journey</option>
            <option value="bento_kpi">bento_kpi</option>
            <option value="comparison_table">comparison_table</option>
            <option value="value_chain">value_chain</option>
            <option value="c4_model">c4_model</option>
            <option value="er_data_model">er_data_model</option>
          </select>
        </div>
        <div class="meta-row" style="margin-bottom:6px;"><strong data-i18n="presets_biz">Ejemplos Empresa:</strong></div>
        <div class="toolbar-group" style="margin-bottom:10px;">
          <button class="preset-btn" data-preset="biz_notes">Acta de Reunión</button>
          <button class="preset-btn" data-preset="biz_journey">Onboarding B2B</button>
          <button class="preset-btn" data-preset="biz_kpi">KPI Ejecutivo</button>
          <button class="preset-btn" data-preset="biz_table">Comparativa ERP</button>
          <button class="preset-btn" data-preset="biz_chain">Cadena de Valor</button>
        </div>
        <div class="meta-row" style="margin-bottom:6px;"><strong data-i18n="presets_tech">Ejemplos Tech / Datos:</strong></div>
        <div class="toolbar-group" style="margin-bottom:10px;">
          <button class="preset-btn" data-preset="prompt">Fintech</button>
          <button class="preset-btn" data-preset="sql">SQL -> ER</button>
          <button class="preset-btn" data-preset="docker">Docker</button>
          <button class="preset-btn" data-preset="terraform">Terraform AWS</button>
        </div>
        <div class="drop-zone" id="fileDropZone" data-i18n="drop_hint">Arrastra aquí un .sql, .prisma, .tf, .yml, .csv, .md o .txt (o haz clic para elegir)</div>
        <input type="file" id="fileInputHidden" accept=".sql,.prisma,.tf,.yml,.yaml,.json,.md,.csv,.txt" style="display:none;"/>
        <div class="toolbar-group" style="margin-bottom:10px;">
          <button id="logoUploadBtn" type="button" data-i18n="btn_upload_logo">Subir Logo Empresa (PNG/SVG)</button>
          <input type="file" id="logoInputHidden" accept=".png,.svg" style="display:none;"/>
          <span class="pill" id="customLogoPill" style="display:none;"></span>
        </div>
        <textarea id="studioInput"></textarea>
        <div class="toolbar-group" style="margin-top:12px;">
          <button class="primary" id="studioRunBtn" style="flex:1;" data-i18n="btn_generate">Generar Diagrama</button>
        </div>
        <div class="meta-row" id="studioFeedback" style="margin-top:10px;"></div>
      </div>

      <div class="card" style="margin:0;">
        <div class="toolbar">
          <div class="toolbar-group">
            <span class="pill ok" id="studioVcsPill">VCS: --</span>
            <span class="pill" id="studioArchPill">Arquetipo: --</span>
          </div>
          <div class="toolbar-group">
            <button id="stZoomOut">-</button>
            <span class="pill" id="stZoomLbl">100%</span>
            <button id="stZoomIn">+</button>
            <button id="stZoomFit" data-i18n="btn_fit">Ajustar</button>
            <button class="primary" id="dlStudioSvg">SVG</button>
            <button id="dlStudioExcalidraw">Excalidraw</button>
            <button id="dlStudioPdf">PDF</button>
            <button id="dlStudioPptx">PPTX</button>
            <button id="dlStudioMmd">Mermaid</button>
          </div>
        </div>
        <div class="svg-viewport" id="studioViewport"><div class="svg-canvas" id="studioStage"><div class="meta-row" data-i18n="studio_empty">Haz clic en "Generar Diagrama" para compilar en vivo con Sketion.</div></div></div>
        <details style="margin-top:12px;">
          <summary style="cursor:pointer;font-weight:600;font-size:13px;" data-i18n="explain_mmd">Traza de Diseño (explain) y Código Mermaid</summary>
          <pre id="studioExplain"></pre>
        </details>
      </div>
    </div>
  </section>

  <!-- TAB 3: STYLE SWITCHER + DESIGN DECISION TRACE (0 EMOJIS) -->
  <section id="tab-styles" class="panel">
    <div class="card">
      <div class="toolbar">
        <div class="toolbar-group">
          <strong data-i18n="style_lock_lbl">Comparador de Estilos:</strong>
          <button class="style-btn active" data-style="INSTITUTIONAL">INSTITUTIONAL</button>
          <button class="style-btn" data-style="MONO">MONO (Chroma=0)</button>
          <button class="style-btn" data-style="OBSIDIAN">OBSIDIAN (Oscuro B&amp;N)</button>
          <button class="style-btn" data-style="TECH">TECH</button>
          <button class="style-btn" data-style="BLUEPRINT">BLUEPRINT</button>
          <span class="pill ok" id="styleVcsPill">VCS: --</span>
        </div>
        <div class="toolbar-group">
          <button id="styZoomOut">-</button>
          <span class="pill" id="styZoomLbl">100%</span>
          <button id="styZoomIn">+</button>
          <button id="styZoomFit" data-i18n="btn_fit">Ajustar</button>
          <button class="primary" id="styDownloadSvg" data-i18n="btn_dl_svg">Descargar SVG</button>
        </div>
      </div>
      <div class="svg-viewport" id="styleViewport"><div class="svg-canvas" id="styleStage"></div></div>
      <details open style="margin-top: 12px;">
        <summary style="cursor:pointer; font-weight:600; font-size:13px;">DesignDecisionTrace — result.explain()</summary>
        <pre id="styleExplain"></pre>
      </details>
    </div>
  </section>

  <!-- TAB 4: EVALUADOR HUMANO CIEGO A/B (4 PARES NUEVOS NO REPETIDOS) -->
  <section id="tab-ab" class="panel">
    <div class="card">
      <div class="stats-row">
        <div class="stat-box"><div class="meta-row" data-i18n="stat_total">Evaluaciones Registradas</div><div class="stat-val" id="statCount">0</div></div>
        <div class="stat-box"><div class="meta-row" data-i18n="stat_pref">Preferencia Sketion</div><div class="stat-val" id="statWin">0%</div></div>
        <div class="stat-box"><div class="meta-row" data-i18n="stat_das">DAS Promedio</div><div class="stat-val" id="statDas">0.0</div></div>
        <div class="stat-box" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
          <button class="primary" id="exportJsonBtn" data-i18n="btn_export_json">Exportar JSON</button>
          <button id="clearEvalBtn" data-i18n="btn_reset">Reiniciar</button>
        </div>
      </div>
      <div id="histBox" style="margin-bottom:12px;"></div>
      <div class="meta-row">
        <strong data-i18n="ab_pair_lbl">Caso de Prueba (exclusivo A/B):</strong>
        <select id="abPairSelect"></select>
        <span class="pill" id="abPromptPill"></span>
        <button id="revealBtn" data-i18n="btn_reveal">Revelar Identidades</button>
      </div>
      <div class="grid-2">
        <div class="card" style="margin:0;">
          <div class="meta-row"><strong id="labelLeft">DIAGRAMA A (CIEGO)</strong></div>
          <div class="svg-viewport" style="height:360px;min-height:300px;" id="abVpLeft"><div class="svg-canvas" id="stageLeft"></div></div>
        </div>
        <div class="card" style="margin:0;">
          <div class="meta-row"><strong id="labelRight">DIAGRAMA B (CIEGO)</strong></div>
          <div class="svg-viewport" style="height:360px;min-height:300px;" id="abVpRight"><div class="svg-canvas" id="stageRight"></div></div>
        </div>
      </div>
      <div class="card" style="margin-top:16px;">
        <div class="meta-row">
          <strong data-i18n="ab_step1">1. Elige el ganador ciego:</strong>
          <button class="win-btn" data-win="left" data-i18n="win_a">Prefiero Diagrama A</button>
          <button class="win-btn" data-win="tie" data-i18n="win_tie">Empate</button>
          <button class="win-btn" data-win="right" data-i18n="win_b">Prefiero Diagrama B</button>
          <span class="pill" id="liveSelectionPill">Sin selección</span>
        </div>
        <div class="meta-row"><strong data-i18n="ab_step2">2. Puntaje de Ventaja de Diseño (DAS, 0-100):</strong></div>
        <div class="sliders" id="dasSliders"></div>
        <div class="meta-row"><strong data-i18n="ab_step3">3. Etiqueta fallos observados (F01..F12):</strong></div>
        <div class="tax-grid" id="taxGrid"></div>
        <div style="margin-top:14px;display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
          <button class="primary" id="submitEvalBtn" data-i18n="btn_save_eval">Guardar Evaluación y Siguiente</button>
          <span class="pill ok" id="saveStatus" style="display:none;"></span>
        </div>
        <div id="evalHistoryBox"></div>
      </div>
    </div>
  </section>
</main>
<script>
const APP = {json_payload};
const STORAGE_KEY = "sketion_v12_5_human_ab_evals";

const I18N = {{
  es: {{
    tab_gallery: "1. Catálogo Completo",
    tab_studio: "2. Playground en Vivo",
    tab_styles: "3. Estilos + Traza",
    tab_ab: "4. Evaluación A/B (F01-F12)",
    btn_dark_ui: "Oscuro B&N",
    btn_light_ui: "Claro B&N",
    cat_featured: "Destacados",
    cat_canonical: "27 Tipos Canónicos",
    cat_shapes: "Formas",
    cat_all: "Todos",
    search_ph: "Buscar diagrama (ej. c4, gantt, docker, bento)...",
    btn_fit: "Ajustar",
    btn_dl_svg: "Descargar SVG",
    btn_copy_svg: "Copiar SVG",
    studio_cfg: "Entrada y Ejemplos",
    mode_compose: "Prompt Natural (compose)",
    mode_import: "Fuente Real (SQL / Prisma / Docker / K8s / Terraform / MD / CSV)",
    mode_render: "Arquetipo Estructurado (C4 / Journey / Bento / Tabla / Cadena de Valor)",
    presets_biz: "Ejemplos Empresa:",
    presets_tech: "Ejemplos Tech / Datos:",
    btn_generate: "Generar Diagrama",
    studio_empty: "Haz clic en 'Generar Diagrama' para compilar en vivo con Sketion.",
    explain_mmd: "Traza de Diseño (explain) y Código Mermaid",
    style_lock_lbl: "Comparador de Estilos:",
    stat_total: "Evaluaciones Registradas",
    stat_pref: "Preferencia Sketion",
    stat_das: "DAS Promedio",
    btn_export_json: "Exportar JSON",
    btn_reset: "Reiniciar",
    ab_pair_lbl: "Caso de Prueba (exclusivo A/B):",
    btn_reveal: "Revelar Identidades",
    ab_step1: "1. Elige el ganador ciego:",
    win_a: "Prefiero Diagrama A",
    win_tie: "Empate",
    win_b: "Prefiero Diagrama B",
    ab_step2: "2. Puntaje de Ventaja de Diseño (DAS, 0-100):",
    ab_step3: "3. Etiqueta fallos observados (F01..F12):",
    btn_save_eval: "Guardar Evaluación y Siguiente",
    api_live: "Motor en Vivo Conectado",
    api_static: "Modo Estático (reinicia: python3 sketion_cli.py viewer --serve)",
    drop_hint: "Arrastra aquí un .sql, .prisma, .tf, .yml, .csv, .md o .txt (o haz clic para elegir)",
    btn_upload_logo: "Subir Logo Empresa (PNG/SVG)",
  }},
  en: {{
    tab_gallery: "1. Full Catalog",
    tab_studio: "2. Live Playground",
    tab_styles: "3. Styles + Trace",
    tab_ab: "4. Blind A/B Eval (F01-F12)",
    btn_dark_ui: "Dark B&W",
    btn_light_ui: "Light B&W",
    cat_featured: "Featured",
    cat_canonical: "27 Canonical Types",
    cat_shapes: "Shapes",
    cat_all: "All",
    search_ph: "Filter diagrams (e.g. c4, gantt, docker, bento)...",
    btn_fit: "Fit",
    btn_dl_svg: "Download SVG",
    btn_copy_svg: "Copy SVG",
    studio_cfg: "Input & Presets",
    mode_compose: "Natural Prompt (compose)",
    mode_import: "Real Source (SQL / Prisma / Docker / K8s / Terraform / MD / CSV)",
    mode_render: "Structured Archetype (C4 / Journey / Bento / Table / Value Chain)",
    presets_biz: "Business Presets:",
    presets_tech: "Tech / Data Presets:",
    btn_generate: "Generate Diagram",
    studio_empty: "Click 'Generate Diagram' to compile live with Sketion.",
    explain_mmd: "Design Trace (explain) & Mermaid Code",
    style_lock_lbl: "Live Style Comparator:",
    stat_total: "Evaluations Recorded",
    stat_pref: "Sketion Preference",
    stat_das: "Mean DAS",
    btn_export_json: "Export JSON",
    btn_reset: "Reset",
    ab_pair_lbl: "Blind Test Case (exclusive A/B):",
    btn_reveal: "Reveal Identities",
    ab_step1: "1. Pick blind winner:",
    win_a: "Prefer Diagram A",
    win_tie: "Tie",
    win_b: "Prefer Diagram B",
    ab_step2: "2. Design Advantage Score (DAS, 0-100):",
    ab_step3: "3. Tag observed failure modes (F01..F12):",
    btn_save_eval: "Save Rating & Next",
    api_live: "Live Engine Connected",
    api_static: "Static Mode (restart: python3 sketion_cli.py viewer --serve)",
    drop_hint: "Drop a .sql, .prisma, .tf, .yml, .csv, .md or .txt file here (or click to browse)",
    btn_upload_logo: "Upload Company Logo (PNG/SVG)",
  }}
}};

let lang = "es";
let apiLive = false;

function applyI18n() {{
  const dict = I18N[lang];
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-i18n]").forEach(el => {{
    const k = el.dataset.i18n;
    if (dict[k]) el.textContent = dict[k];
  }});
  document.querySelectorAll("[data-i18n-placeholder]").forEach(el => {{
    const k = el.dataset.i18nPlaceholder;
    if (dict[k]) el.placeholder = dict[k];
  }});
  document.getElementById("langToggle").textContent = lang === "es" ? "EN" : "ES";
  const isDark = document.documentElement.dataset.theme === "dark";
  document.getElementById("themeToggle").textContent = isDark ? dict.btn_light_ui : dict.btn_dark_ui;
  document.getElementById("apiStatusPill").textContent = apiLive ? dict.api_live : dict.api_static;
}}

document.getElementById("langToggle").addEventListener("click", () => {{
  lang = lang === "es" ? "en" : "es";
  applyI18n();
}});

document.getElementById("themeToggle").addEventListener("click", () => {{
  const root = document.documentElement;
  root.dataset.theme = root.dataset.theme === "dark" ? "" : "dark";
  applyI18n();
}});

function downloadBlob(content, filename, mime, isBase64 = false) {{
  let blob;
  if (isBase64) {{
    const bin = atob(content);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    blob = new Blob([bytes], {{ type: mime }});
  }} else {{
    blob = new Blob([content], {{ type: mime }});
  }}
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
}}

/* Controlador de Zoom real por ancho de SVG (scroll 100% libre arriba/abajo/izq/der + drag-to-pan) */
function createViewportController(vpId, stageId, lblId, outId, inId, fitId) {{
  const vp = document.getElementById(vpId);
  const stage = document.getElementById(stageId);
  const lbl = lblId ? document.getElementById(lblId) : null;
  let scale = 1.0;
  let naturalW = 1200;

  function detectNaturalW(svgEl) {{
    const vb = svgEl.getAttribute("viewBox");
    if (vb) {{
      const parts = vb.trim().split(/[\s,]+/).map(Number);
      if (parts.length === 4 && parts[2] > 0) return parts[2];
    }}
    const wAttr = parseFloat(svgEl.getAttribute("width") || "0");
    return wAttr > 0 ? wAttr : 1200;
  }}

  function applyScale() {{
    const svgEl = stage.querySelector("svg");
    if (svgEl) {{
      svgEl.style.width = Math.max(220, Math.round(naturalW * scale)) + "px";
      svgEl.style.height = "auto";
    }}
    if (lbl) lbl.textContent = Math.round(scale * 100) + "%";
  }}

  function fitToViewport() {{
    const svgEl = stage.querySelector("svg");
    if (!svgEl) return;
    naturalW = detectNaturalW(svgEl);
    const availW = Math.max(320, vp.clientWidth - 48);
    scale = Math.min(1.0, Math.max(0.35, Number((availW / naturalW).toFixed(2))));
    applyScale();
    vp.scrollTop = 0;
    vp.scrollLeft = 0;
  }}

  function setSvg(svgHtml) {{
    stage.innerHTML = svgHtml;
    fitToViewport();
  }}

  if (outId) document.getElementById(outId).addEventListener("click", () => {{ scale = Math.max(0.25, Number((scale - 0.15).toFixed(2))); applyScale(); }});
  if (inId) document.getElementById(inId).addEventListener("click", () => {{ scale = Math.min(3.0, Number((scale + 0.20).toFixed(2))); applyScale(); }});
  if (fitId) document.getElementById(fitId).addEventListener("click", fitToViewport);

  // Drag-to-pan suave con mouse
  let dragging = false, startX = 0, startY = 0, scrollL = 0, scrollT = 0;
  vp.addEventListener("mousedown", e => {{
    dragging = true;
    vp.classList.add("dragging");
    startX = e.pageX;
    startY = e.pageY;
    scrollL = vp.scrollLeft;
    scrollT = vp.scrollTop;
  }});
  window.addEventListener("mouseup", () => {{ dragging = false; vp.classList.remove("dragging"); }});
  vp.addEventListener("mousemove", e => {{
    if (!dragging) return;
    e.preventDefault();
    vp.scrollLeft = scrollL - (e.pageX - startX);
    vp.scrollTop = scrollT - (e.pageY - startY);
  }});

  return {{ setSvg, fitToViewport }};
}}

const galCtrl = createViewportController("galViewport", "galleryStage", "galZoomLbl", "galZoomOut", "galZoomIn", "galZoomFit");
const studioCtrl = createViewportController("studioViewport", "studioStage", "stZoomLbl", "stZoomOut", "stZoomIn", "stZoomFit");
const styleCtrl = createViewportController("styleViewport", "styleStage", "styZoomLbl", "styZoomOut", "styZoomIn", "styZoomFit");
const abLeftCtrl = createViewportController("abVpLeft", "stageLeft", null, null, null, null);
const abRightCtrl = createViewportController("abVpRight", "stageRight", null, null, null, null);

// Tabs
document.querySelectorAll(".tab-btn").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
    if (btn.dataset.tab === "gallery") galCtrl.fitToViewport();
    if (btn.dataset.tab === "styles") styleCtrl.fitToViewport();
    if (btn.dataset.tab === "ab") {{ abLeftCtrl.fitToViewport(); abRightCtrl.fitToViewport(); }}
  }});
}});

// TAB 1: FULL CATALOG (FEATURED + 27 TYPES + SHAPES)
let currentCategory = "featured";
let currentGalItem = null;
const gBtns = document.getElementById("galleryButtons");

function showGalleryItem(item) {{
  currentGalItem = item;
  document.querySelectorAll(".gal-btn").forEach(b => b.classList.toggle("active", b.dataset.id === item.id));
  document.getElementById("galleryMeta").innerHTML =
    `<span class="pill">${{item.slug}}</span><span class="pill ok">${{item.size_kb}} KB SVG</span><span class="pill">${{item.category}}</span>`;
  galCtrl.setSvg(item.svg);
}}

function renderGalleryButtons() {{
  const q = document.getElementById("gallerySearch").value.trim().toLowerCase();
  gBtns.innerHTML = "";
  const matches = APP.showcase.filter(it => {{
    const catOk = (currentCategory === "all" || it.category === currentCategory);
    const qOk = (!q || it.slug.toLowerCase().includes(q) || it.label.toLowerCase().includes(q));
    return catOk && qOk;
  }});
  document.getElementById("galleryCountPill").textContent = matches.length + " / " + APP.showcase.length;
  matches.forEach(item => {{
    const b = document.createElement("button");
    b.className = "gal-btn";
    b.dataset.id = item.id;
    b.textContent = item.label.slice(0, 32);
    b.addEventListener("click", () => showGalleryItem(item));
    gBtns.appendChild(b);
  }});
  if (matches.length && (!currentGalItem || !matches.some(m => m.id === currentGalItem.id))) {{
    showGalleryItem(matches[0]);
  }}
}}

document.querySelectorAll(".cat-btn").forEach(btn => {{
  btn.addEventListener("click", () => {{
    currentCategory = btn.dataset.cat;
    document.querySelectorAll(".cat-btn").forEach(x => x.classList.toggle("active", x === btn));
    renderGalleryButtons();
  }});
}});
document.getElementById("gallerySearch").addEventListener("input", renderGalleryButtons);
document.getElementById("galDownloadSvg").addEventListener("click", () => {{
  if (currentGalItem) downloadBlob(currentGalItem.svg, currentGalItem.slug + ".svg", "image/svg+xml");
}});
document.getElementById("galCopySvg").addEventListener("click", async () => {{
  if (currentGalItem && navigator.clipboard) {{
    await navigator.clipboard.writeText(currentGalItem.svg);
    const btn = document.getElementById("galCopySvg");
    btn.textContent = "OK";
    setTimeout(applyI18n, 1200);
  }}
}});
renderGalleryButtons();

// TAB 2: LIVE PLAYGROUND (PRESETS EMPRESARIALES + TECH + DRAG & DROP + LOGO)
const PRESETS = {{
  biz_notes: {{
    mode: "import", style: "institutional",
    text: "Reunión: Flujo de Aprobación Comercial B2B\\nVentas: Califica oportunidad y carga propuesta en CRM\\nLegal: Revisa cláusulas SLA y privacidad de datos\\nFinanzas: Aprueba crédito y genera factura electrónica\\nOperaciones: Activa cuenta y coordina onboarding en 48h"
  }},
  biz_journey: {{
    mode: "render", style: "institutional", archetype: "customer_journey",
    text: JSON.stringify({{
      persona: "Director Comercial B2B — Empresa 250 empleados",
      stages: [
        {{ name: "Descubrimiento", channel: "LinkedIn / Referido", action: "Revisa caso de éxito del sector", emotion: 1, emotion_label: "+1 Interés", opportunity: "Calculadora ROI pública" }},
        {{ name: "Demo Ejecutiva", channel: "Videollamada", action: "Evalúa impacto con equipo financiero", emotion: 2, emotion_label: "+2 Convencido", is_hero: true, opportunity: "Demo con datos reales del cliente" }},
        {{ name: "Revisión Legal", channel: "Compras / TI", action: "Valida SLA, contratos y seguridad", emotion: -1, emotion_label: "-1 Fricción", opportunity: "Paquete de cumplimiento en 1 clic" }},
        {{ name: "Implementación", channel: "Customer Success", action: "Capacita líderes y conecta ERP", emotion: 1.5, emotion_label: "+1.5 Fluido", opportunity: "Checklist guiado por semana" }},
        {{ name: "Expansión", channel: "QBR Trimestral", action: "Escala licencias a nuevas sedes", emotion: 2, emotion_label: "+2 Promotor", opportunity: "Programa de referidos B2B" }}
      ]
    }}, null, 2)
  }},
  biz_kpi: {{
    mode: "render", style: "obsidian", archetype: "bento_kpi",
    text: JSON.stringify({{
      period: "Q4 2026 // COMITE EJECUTIVO",
      hero: {{ title: "Ingresos Recurrentes Anuales (ARR)", value: "$4.85M", delta: "+27.4% YoY", badge: "CRECIMIENTO", trend: [2.9, 3.2, 3.5, 3.9, 4.3, 4.6, 4.85] }},
      kpis: [
        {{ title: "Margen Bruto SaaS", value: "81.2%", delta: "+2.6 pts", badge: "MARGEN", trend: [76, 77, 78, 79, 80.5, 81.2] }},
        {{ title: "Churn Mensual Neto", value: "0.8%", delta: "-0.4 pts", badge: "RETENCION", trend: [1.6, 1.4, 1.2, 1.0, 0.9, 0.8] }},
        {{ title: "Clientes Enterprise", value: "142", delta: "+19 Q4", badge: "CUENTAS", trend: [88, 97, 108, 118, 130, 142] }},
        {{ title: "NPS Corporativo", value: "74", delta: "+9 pts", badge: "CLIENTES", trend: [58, 61, 65, 68, 71, 74] }}
      ],
      breakdown: [
        {{ label: "Plan Enterprise", pct: 61 }},
        {{ label: "Plan Mid-Market", pct: 27 }},
        {{ label: "Servicios & Training", pct: 12 }}
      ],
      highlights: ["Expansión México y Colombia", "Certificación ISO 27001 aprobada", "Payback CAC bajó a 7.4 meses"]
    }}, null, 2)
  }},
  biz_table: {{
    mode: "render", style: "institutional", archetype: "comparison_table",
    text: JSON.stringify({{
      columns: [
        {{ name: "Operación Automatizada", subtitle: "Plataforma Integrada", is_hero: true }},
        {{ name: "ERP Tradicional", subtitle: "Licencia Local", is_hero: false }},
        {{ name: "Proceso Manual", subtitle: "Excel + Correo", is_hero: false }}
      ],
      rows: [
        {{ criterion: "Reportes en Tiempo Real", values: ["NATIVE", "PARTIAL", "NO"] }},
        {{ criterion: "Control de Aprobaciones", values: ["YES", "YES", "NO"] }},
        {{ criterion: "Cero Doble Digitación", values: ["YES", "PARTIAL", "NO"] }},
        {{ criterion: "Tiempo de Cierre Mensual", values: ["2 días", "9 días", "18 días"] }}
      ]
    }}, null, 2)
  }},
  biz_chain: {{
    mode: "render", style: "institutional", archetype: "value_chain",
    text: JSON.stringify({{
      title: "CADENA DE VALOR — OPERACION EMPRESARIAL",
      stages: [
        {{ label: "Compras Estratégicas", description: "Negociación con proveedores Tier-1" }},
        {{ label: "Producción Esbelta", description: "Manufactura con control SPC", is_hero: true }},
        {{ label: "Distribución Nacional", description: "Rutas optimizadas y trazabilidad" }},
        {{ label: "Comercial B2B", description: "Preventa consultiva y cuentas clave" }},
        {{ label: "Soporte & Fidelización", description: "SLA 99.5% y renovación anual" }}
      ]
    }}, null, 2)
  }},
  prompt: {{ mode: "compose", style: "obsidian", text: "Arquitectura Fintech Zero-Trust: Cloudflare WAF protege API Gateway, enruta a Core de Pagos FastAPI para publicar eventos en Kafka y persistir en PostgreSQL Ledger y Redis Cache." }},
  sql: {{ mode: "import", style: "institutional", text: "CREATE TABLE clientes (id UUID PRIMARY KEY, razon_social TEXT, pais VARCHAR(12));\\nCREATE TABLE contratos (id UUID PRIMARY KEY, cliente_id UUID REFERENCES clientes(id), monto_usd INT);\\nCREATE TABLE facturas (id UUID PRIMARY KEY, contrato_id UUID REFERENCES contratos(id), estado TEXT);" }},
  docker: {{ mode: "import", style: "obsidian", text: "services:\\n  web:\\n    image: nextjs:15\\n    ports: ['3000:3000']\\n    depends_on: [api]\\n  api:\\n    image: python:3.12-fastapi\\n    depends_on: [postgres, kafka]\\n  postgres:\\n    image: postgres:16\\n  kafka:\\n    image: bitnami/kafka:3.7" }},
  terraform: {{ mode: "import", style: "obsidian", text: 'resource "aws_cloudfront_distribution" "edge_cdn" {{\\n  origin = aws_apigatewayv2_api.payments_gw.id\\n}}\\nresource "aws_apigatewayv2_api" "payments_gw" {{\\n  target = aws_lambda_function.checkout_core.arn\\n}}\\nresource "aws_lambda_function" "checkout_core" {{\\n  depends_on = [aws_db_instance.ledger_postgres, aws_sqs_queue.settlement_events]\\n}}\\nresource "aws_sqs_queue" "settlement_events" {{}}\\nresource "aws_db_instance" "ledger_postgres" {{}}' }}
}};

document.getElementById("studioMode").value = PRESETS.biz_kpi.mode;
document.getElementById("studioStyle").value = PRESETS.biz_kpi.style;
document.getElementById("studioArchetype").value = PRESETS.biz_kpi.archetype;
document.getElementById("studioInput").value = PRESETS.biz_kpi.text;

document.querySelectorAll(".preset-btn").forEach(btn => {{
  btn.addEventListener("click", () => {{
    const p = PRESETS[btn.dataset.preset];
    document.getElementById("studioMode").value = p.mode;
    document.getElementById("studioStyle").value = p.style;
    if (p.archetype) document.getElementById("studioArchetype").value = p.archetype;
    document.getElementById("studioInput").value = p.text;
  }});
}});

let lastStudioResult = null;
let uploadedLogoName = "";
let uploadedLogoB64 = "";

const dropZone = document.getElementById("fileDropZone");
const fileInputHidden = document.getElementById("fileInputHidden");
function handleDroppedSourceFile(file) {{
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {{
    document.getElementById("studioMode").value = "import";
    document.getElementById("studioInput").value = String(reader.result || "");
    document.getElementById("studioFeedback").textContent = (lang === "es" ? "Archivo cargado: " : "File loaded: ") + file.name;
    if (apiLive) document.getElementById("studioRunBtn").click();
  }};
  reader.readAsText(file);
}}
dropZone.addEventListener("click", () => fileInputHidden.click());
fileInputHidden.addEventListener("change", e => handleDroppedSourceFile(e.target.files[0]));
dropZone.addEventListener("dragover", e => {{ e.preventDefault(); dropZone.classList.add("over"); }});
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("over"));
dropZone.addEventListener("drop", e => {{
  e.preventDefault();
  dropZone.classList.remove("over");
  handleDroppedSourceFile(e.dataTransfer.files[0]);
}});

const logoBtn = document.getElementById("logoUploadBtn");
const logoInput = document.getElementById("logoInputHidden");
logoBtn.addEventListener("click", () => logoInput.click());
logoInput.addEventListener("change", e => {{
  const f = e.target.files[0];
  if (!f) return;
  const r = new FileReader();
  r.onload = () => {{
    const dataUrl = String(r.result || "");
    uploadedLogoName = f.name;
    uploadedLogoB64 = dataUrl.includes(",") ? dataUrl.split(",")[1] : "";
    const pill = document.getElementById("customLogoPill");
    pill.style.display = "inline-block";
    pill.textContent = "Logo: " + f.name;
  }};
  r.readAsDataURL(f);
}});

async function checkApi() {{
  try {{
    const r = await fetch("/api/health");
    const ct = r.headers.get("content-type") || "";
    if (r.ok && ct.includes("application/json")) {{
      apiLive = true;
      document.getElementById("apiStatusPill").classList.add("ok");
      applyI18n();
      return;
    }}
  }} catch (_) {{}}
  apiLive = false;
  document.getElementById("apiStatusPill").classList.add("warn");
  applyI18n();
}}
checkApi();

document.getElementById("studioRunBtn").addEventListener("click", async () => {{
  const fb = document.getElementById("studioFeedback");
  fb.textContent = lang === "es" ? "Compilando diagrama con Sketion..." : "Compiling diagram with Sketion...";
  try {{
    const resp = await fetch("/api/generate", {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify({{
        mode: document.getElementById("studioMode").value,
        style: document.getElementById("studioStyle").value,
        archetype: document.getElementById("studioArchetype").value,
        input: document.getElementById("studioInput").value,
        custom_logo_name: uploadedLogoName,
        custom_logo_b64: uploadedLogoB64
      }})
    }});
    const ct = resp.headers.get("content-type") || "";
    if (!ct.includes("application/json")) {{
      throw new Error(lang === "es"
        ? "El servidor local activo es una versión anterior. Detenlo (Ctrl+C) y ejecuta: python3 sketion_cli.py viewer --serve"
        : "Active server does not expose /api/generate. Restart with: python3 sketion_cli.py viewer --serve");
    }}
    const data = await resp.json();
    if (!resp.ok || data.error) throw new Error(data.error || "Generation failed");
    lastStudioResult = data;
    studioCtrl.setSvg(data.svg);
    document.getElementById("studioVcsPill").textContent = "VCS: " + Number(data.vcs).toFixed(1) + " / 100";
    document.getElementById("studioArchPill").textContent = (lang === "es" ? "Arquetipo: " : "Archetype: ") + data.archetype;
    document.getElementById("studioExplain").textContent = (data.explain || "") + "\\n\\n--- MERMAID ---\\n" + (data.mermaid || "");
    fb.textContent = (lang === "es" ? "Generado en " : "Generated in ") + data.elapsed_ms + " ms (" + data.elements + " elementos).";
  }} catch (err) {{
    fb.textContent = "Error: " + err.message;
  }}
}});

document.getElementById("dlStudioSvg").addEventListener("click", () => {{ if (lastStudioResult) downloadBlob(lastStudioResult.svg, "sketion_diagram.svg", "image/svg+xml"); }});
document.getElementById("dlStudioExcalidraw").addEventListener("click", () => {{ if (lastStudioResult) downloadBlob(lastStudioResult.excalidraw, "sketion_diagram.excalidraw", "application/json"); }});
document.getElementById("dlStudioPdf").addEventListener("click", () => {{ if (lastStudioResult) downloadBlob(lastStudioResult.pdf_b64, "sketion_diagram.pdf", "application/pdf", true); }});
document.getElementById("dlStudioPptx").addEventListener("click", () => {{ if (lastStudioResult && lastStudioResult.pptx_b64) downloadBlob(lastStudioResult.pptx_b64, "sketion_diagram.pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation", true); }});
document.getElementById("dlStudioMmd").addEventListener("click", () => {{ if (lastStudioResult) downloadBlob(lastStudioResult.mermaid, "sketion_diagram.mmd", "text/plain"); }});

// TAB 3: STYLE SWITCHER
let currentStyleKey = "INSTITUTIONAL";
function renderStyle(key) {{
  const item = APP.styles[key];
  if (!item) return;
  currentStyleKey = key;
  document.querySelectorAll(".style-btn").forEach(b => b.classList.toggle("active", b.dataset.style === key));
  styleCtrl.setSvg(item.svg);
  document.getElementById("styleVcsPill").textContent = "VCS: " + item.vcs.toFixed(1) + " / 100";
  document.getElementById("styleExplain").textContent = item.explain;
}}
document.querySelectorAll(".style-btn").forEach(b => b.addEventListener("click", () => renderStyle(b.dataset.style)));
document.getElementById("styDownloadSvg").addEventListener("click", () => {{
  const item = APP.styles[currentStyleKey];
  if (item) downloadBlob(item.svg, "sketion_style_" + currentStyleKey.toLowerCase() + ".svg", "image/svg+xml");
}});
renderStyle("INSTITUTIONAL");

// TAB 4: BLIND HUMAN A/B EVALUATOR (4 PARES NUEVOS + TABLA DE HISTORIAL EN VIVO)
const DAS_DIMS = [
  ["semantic_fidelity", "Fidelidad Semántica (20%)"],
  ["visual_hierarchy", "Jerarquía Visual (20%)"],
  ["readability", "Legibilidad (15%)"],
  ["audience_fit", "Ajuste Audiencia (15%)"],
  ["visual_quality", "Calidad Visual (15%)"],
  ["aesthetic_polish", "Acabado Estético (15%)"]
];

let currentPairIdx = 0;
let candidateOnLeft = true;
let selectedWinnerSide = null;
let selectedFailures = new Set();

const pairSel = document.getElementById("abPairSelect");
APP.ab_pairs.forEach((p, idx) => {{
  const opt = document.createElement("option");
  opt.value = idx;
  opt.textContent = (idx + 1) + ". " + p.title;
  pairSel.appendChild(opt);
}});

function updateLiveSelectionPill() {{
  const pill = document.getElementById("liveSelectionPill");
  const wLabel = selectedWinnerSide === "left" ? "Diagrama A" : (selectedWinnerSide === "right" ? "Diagrama B" : (selectedWinnerSide === "tie" ? "Empate" : "Sin ganador"));
  const fList = Array.from(selectedFailures).join(", ") || "0 fallos";
  pill.textContent = wLabel + " | " + fList;
}}

const slidersEl = document.getElementById("dasSliders");
DAS_DIMS.forEach(([k, lbl]) => {{
  const div = document.createElement("div");
  div.className = "slider-item";
  div.innerHTML = `<label>${{lbl}}: <strong id="val_${{k}}">85</strong></label><input type="range" min="0" max="100" value="85" data-dim="${{k}}"/>`;
  div.querySelector("input").addEventListener("input", e => {{
    document.getElementById("val_" + k).textContent = e.target.value;
  }});
  slidersEl.appendChild(div);
}});

const taxEl = document.getElementById("taxGrid");
APP.taxonomy.forEach(fm => {{
  const btn = document.createElement("button");
  btn.className = "tax-chip";
  btn.innerHTML = `<strong>${{fm.code}}</strong> ${{fm.title}}<div style="font-size:11px;opacity:0.8;margin-top:2px;">${{fm.description}}</div>`;
  btn.addEventListener("click", () => {{
    if (selectedFailures.has(fm.code)) selectedFailures.delete(fm.code);
    else selectedFailures.add(fm.code);
    btn.classList.toggle("selected", selectedFailures.has(fm.code));
    updateLiveSelectionPill();
  }});
  taxEl.appendChild(btn);
}});

function loadPair(idx) {{
  currentPairIdx = idx;
  pairSel.value = String(idx);
  const pair = APP.ab_pairs[idx];
  candidateOnLeft = Math.random() >= 0.5;
  selectedWinnerSide = null;
  selectedFailures.clear();
  document.querySelectorAll(".win-btn").forEach(b => b.classList.remove("active"));
  document.querySelectorAll(".tax-chip").forEach(b => b.classList.remove("selected"));
  document.getElementById("abPromptPill").textContent = pair.prompt;
  document.getElementById("labelLeft").textContent = "DIAGRAMA A (CIEGO)";
  document.getElementById("labelRight").textContent = "DIAGRAMA B (CIEGO)";
  abLeftCtrl.setSvg(candidateOnLeft ? pair.candidate_svg : pair.baseline_svg);
  abRightCtrl.setSvg(candidateOnLeft ? pair.baseline_svg : pair.candidate_svg);
  updateLiveSelectionPill();
}}
pairSel.addEventListener("change", e => loadPair(Number(e.target.value)));
document.querySelectorAll(".win-btn").forEach(b => {{
  b.addEventListener("click", () => {{
    selectedWinnerSide = b.dataset.win;
    document.querySelectorAll(".win-btn").forEach(x => x.classList.toggle("active", x === b));
    updateLiveSelectionPill();
  }});
}});
document.getElementById("revealBtn").addEventListener("click", () => {{
  document.getElementById("labelLeft").textContent = candidateOnLeft ? "DIAGRAMA A — SKETION" : "DIAGRAMA A — BASELINE PLANO";
  document.getElementById("labelRight").textContent = candidateOnLeft ? "DIAGRAMA B — BASELINE PLANO" : "DIAGRAMA B — SKETION";
}});

function loadEvals() {{
  try {{ return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]"); }} catch (_) {{ return []; }}
}}
function refreshStats() {{
  const evals = loadEvals();
  document.getElementById("statCount").textContent = evals.length;
  const histBox = document.getElementById("histBox");
  const tableBox = document.getElementById("evalHistoryBox");
  if (!evals.length) {{
    document.getElementById("statWin").textContent = "0%";
    document.getElementById("statDas").textContent = "0.0";
    histBox.innerHTML = "";
    tableBox.innerHTML = "";
    return;
  }}
  const wins = evals.filter(e => e.winner === "candidate").length;
  const meanDas = evals.reduce((acc, e) => acc + (Number(e.das_score) || 0), 0) / evals.length;
  document.getElementById("statWin").textContent = Math.round((wins / evals.length) * 100) + "%";
  document.getElementById("statDas").textContent = meanDas.toFixed(1);

  const counts = {{}};
  evals.forEach(e => (e.failure_codes || []).forEach(c => counts[c] = (counts[c] || 0) + 1));
  const sorted = Object.entries(counts).sort((a, b) => b[1] - a[1]);
  histBox.innerHTML = sorted.length
    ? "<div class='meta-row'><strong>Histograma de Fallos (F01..F12):</strong></div>" +
      sorted.map(([code, cnt]) => `<div class='hist-bar'><span class='pill'>${{code}}</span><div class='hist-fill' style='width:${{Math.round((cnt / sorted[0][1]) * 240)}}px'></div><span>${{cnt}}</span></div>`).join("")
    : "";

  tableBox.innerHTML = `<table class="eval-tbl"><thead><tr><th>#</th><th>Caso</th><th>Ganador Real</th><th>DAS</th><th>Fallos</th></tr></thead><tbody>` +
    evals.map((e, i) => `<tr><td>${{i + 1}}</td><td>${{e.pair_id}}</td><td><strong>${{e.winner}}</strong></td><td>${{e.das_score}}</td><td>${{(e.failure_codes || []).join(", ") || "Ninguno"}}</td></tr>`).join("") +
    `</tbody></table>`;
}}

document.getElementById("submitEvalBtn").addEventListener("click", () => {{
  const statusEl = document.getElementById("saveStatus");
  if (!selectedWinnerSide) {{
    statusEl.style.display = "inline-block";
    statusEl.textContent = lang === "es" ? "Primero elige un ganador (A / Empate / B)." : "Pick a blind winner first (A / Tie / B).";
    return;
  }}
  const pair = APP.ab_pairs[currentPairIdx];
  let winner = "tie";
  if (selectedWinnerSide === "left") winner = candidateOnLeft ? "candidate" : "baseline";
  if (selectedWinnerSide === "right") winner = candidateOnLeft ? "baseline" : "candidate";

  const candScores = {{}}, baseScores = {{}};
  const weights = [0.20, 0.20, 0.15, 0.15, 0.15, 0.15];
  let das = 0;
  DAS_DIMS.forEach(([k], i) => {{
    const v = Number(document.querySelector(`input[data-dim="${{k}}"]`).value);
    if (winner === "candidate") {{ candScores[k] = v; baseScores[k] = 50; }}
    else if (winner === "baseline") {{ candScores[k] = 50; baseScores[k] = v; }}
    else {{ candScores[k] = 50; baseScores[k] = 50; }}
    das += weights[i] * Math.max(0, candScores[k] - baseScores[k]);
  }});

  const evals = loadEvals();
  evals.push({{
    pair_id: pair.id,
    timestamp: new Date().toISOString(),
    winner,
    candidate_scores: candScores,
    baseline_scores: baseScores,
    das_score: Number(das.toFixed(1)),
    failure_codes: Array.from(selectedFailures),
  }});
  localStorage.setItem(STORAGE_KEY, JSON.stringify(evals));
  refreshStats();
  statusEl.style.display = "inline-block";
  statusEl.textContent = (lang === "es" ? "Guardada evaluación #" : "Saved evaluation #") + evals.length + " (" + winner + ", DAS=" + das.toFixed(1) + ")";
  const nextIdx = (currentPairIdx + 1) % APP.ab_pairs.length;
  loadPair(nextIdx);
}});

document.getElementById("exportJsonBtn").addEventListener("click", () => {{
  downloadBlob(JSON.stringify(loadEvals(), null, 2), "sketion_human_ab_evaluations.json", "application/json");
}});
document.getElementById("clearEvalBtn").addEventListener("click", () => {{
  localStorage.removeItem(STORAGE_KEY);
  refreshStats();
}});

if (APP.ab_pairs.length) loadPair(0);
refreshStats();
applyI18n();
</script>
</body>
</html>
"""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_doc)
    return output_path


def _execute_live_studio_request(body: Dict[str, Any]) -> Dict[str, Any]:
    """Ejecuta una generación en vivo desde el Playground del Visor (compose / import / render + custom logo)."""
    import time
    import sketion

    t0 = time.time()
    mode = str(body.get("mode") or "compose").strip().lower()
    style_key = str(body.get("style") or "institutional").strip().lower()
    style_enum = STYLE_MAP_LOCAL.get(style_key, VisualStyleType.INSTITUTIONAL)
    arch = str(body.get("archetype") or "c4_model").strip()
    raw_input = str(body.get("input") or "").strip()
    if not raw_input:
        raise ValueError("Input text cannot be empty.")

    custom_logo_name = os.path.basename(str(body.get("custom_logo_name") or "").strip())
    custom_logo_b64 = str(body.get("custom_logo_b64") or "").strip()
    prev_assets_env = os.environ.get("SKETION_USER_ASSETS_DIR")

    with tempfile.TemporaryDirectory() as td:
        custom_logo_path = None
        if custom_logo_name and custom_logo_b64:
            ext = os.path.splitext(custom_logo_name)[1].lower()
            if ext in (".png", ".svg"):
                custom_logo_path = os.path.join(td, custom_logo_name)
                with open(custom_logo_path, "wb") as lf:
                    lf.write(base64.b64decode(custom_logo_b64))
                os.environ["SKETION_USER_ASSETS_DIR"] = td

        try:
            if mode == "import":
                res = sketion.from_source(raw_input, source_type="auto", style=style_enum)
                selected_arch = res.trace.selected_archetype
                explain_txt = res.explain()
            elif mode == "render":
                try:
                    payload = json.loads(raw_input)
                    if not isinstance(payload, dict):
                        payload = {"title": str(payload), "prompt": raw_input}
                except json.JSONDecodeError:
                    payload = {"title": raw_input[:54], "prompt": raw_input}
                res = sketion.render(payload=payload, archetype=arch, style=style_enum)
                selected_arch = res.trace.selected_archetype
                explain_txt = res.explain()
            else:
                res = sketion.compose(prompt=raw_input, style=style_enum)
                selected_arch = getattr(res, "selected_pattern", "compose")
                explain_txt = res.explain()

            # Si el usuario subió su logo corporativo, incrustarlo discretamente en la esquina superior derecha del frame
            if custom_logo_path and os.path.isfile(custom_logo_path):
                frames = [e for e in res.scene.elements if e.get("type") == "frame"]
                if frames:
                    fr = frames[0]
                    lx = float(fr.get("x", 0.0)) + float(fr.get("width", 1200.0)) - 56.0
                    ly = float(fr.get("y", 0.0)) + 16.0
                    res.scene.add_icon(custom_logo_path, lx, ly, size=34.0, frame_id=fr.get("id"))

            svg_p = os.path.join(td, "out.svg")
            exc_p = os.path.join(td, "out.excalidraw")
            pdf_p = os.path.join(td, "out.pdf")
            pptx_p = os.path.join(td, "out.pptx")
            mmd_p = os.path.join(td, "out.mmd")
            export_scene(res.scene, svg_p, format="svg")
            export_scene(res.scene, exc_p, format="excalidraw")
            export_scene(res.scene, pdf_p, format="pdf")
            export_scene(res.scene, pptx_p, format="pptx")
            export_scene(res.scene, mmd_p, format="mermaid")
            return {
                "svg": Path(svg_p).read_text(encoding="utf-8"),
                "excalidraw": Path(exc_p).read_text(encoding="utf-8"),
                "pdf_b64": base64.b64encode(Path(pdf_p).read_bytes()).decode("ascii"),
                "pptx_b64": base64.b64encode(Path(pptx_p).read_bytes()).decode("ascii"),
                "mermaid": Path(mmd_p).read_text(encoding="utf-8"),
                "vcs": res.vcs_score,
                "archetype": str(selected_arch),
                "elements": len(res.scene.elements),
                "explain": explain_txt,
                "elapsed_ms": int((time.time() - t0) * 1000),
            }
        finally:
            if prev_assets_env is None:
                os.environ.pop("SKETION_USER_ASSETS_DIR", None)
            else:
                os.environ["SKETION_USER_ASSETS_DIR"] = prev_assets_env


MAX_STUDIO_BODY_BYTES = 262_144
RATE_LIMIT_WINDOW_S = 60.0
RATE_LIMIT_MAX_REQ = 60


class _ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True


def _make_studio_handler(static_dir: str, max_body_bytes: int = MAX_STUDIO_BODY_BYTES, rate_limit_max: int = RATE_LIMIT_MAX_REQ):
    import time as _time
    rate_buckets: Dict[str, List[float]] = {}

    class SketionStudioHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=static_dir, **kwargs)

        def log_message(self, format, *args):
            return

        def _send_json(self, code: int, data: Dict[str, Any]):
            raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path == "/api/health":
                self._send_json(200, {"status": "ok", "engine": "sketion-12.5"})
                return
            super().do_GET()

        def do_POST(self):
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path != "/api/generate":
                self._send_json(404, {"error": "Not found"})
                return
            client_ip = self.client_address[0] if self.client_address else "local"
            now = _time.time()
            recent = [ts for ts in rate_buckets.get(client_ip, []) if (now - ts) < RATE_LIMIT_WINDOW_S]
            if len(recent) >= rate_limit_max:
                self._send_json(429, {"error": "Rate limit exceeded (60 req/min)."})
                return
            recent.append(now)
            rate_buckets[client_ip] = recent

            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > max_body_bytes:
                    self._send_json(413, {"error": f"Payload size must be between 1 and {max_body_bytes} bytes."})
                    return
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                out = _execute_live_studio_request(body)
                self._send_json(200, out)
            except Exception as exc:
                self._send_json(400, {"error": str(exc)})

    return SketionStudioHandler


def serve_viewer(directory: str, port: int = 8765, host: str = "127.0.0.1") -> None:
    """Sirve localmente o en nube Sketion Studio (HTML + /api/health + /api/generate)."""
    handler_cls = _make_studio_handler(os.path.abspath(directory))
    with _ReusableTCPServer((host, port), handler_cls) as httpd:
        print(f"[OK] Sketion Studio v12.5 disponible en http://{host}:{port}/index.html (Ctrl+C para detener)")
        httpd.serve_forever()
