"""
Sketion Interactive Studio & Blind Human A/B Evaluator (v12.3.1)
Aplicación web interactiva 100% autocontenida (cero dependencias externas) + API HTTP local opcional:
  1. Live Studio Playground : Escribe un prompt o pega SQL/Prisma/Docker/K8s/OpenAPI/MD/CSV,
     elige arquetipo y estilo, genera en vivo (vía --serve) y descarga .svg / .excalidraw / .pdf / .mmd.
  2. Style Switcher + Explain : Alterna en vivo entre TECH, BLUEPRINT, MONO e INSTITUTIONAL con zoom/pan.
  3. Showcase Gallery : Todos los diagramas embebidos inline (cero 404 en Safari/Chrome/file://),
     con zoom, pan, búsqueda y descarga directa de SVG.
  4. Blind Human A/B Eval (F01..F12 / DAS) : Evaluación ciega con histograma de fallos en vivo y JSON.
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
    "tech": VisualStyleType.TECH,
    "blueprint": VisualStyleType.BLUEPRINT,
    "mono": VisualStyleType.MONO,
    "institutional": VisualStyleType.INSTITUTIONAL,
    "editorial": VisualStyleType.EDITORIAL,
    "engineering": VisualStyleType.ENGINEERING,
    "education": VisualStyleType.EDUCATION,
    "neutral": VisualStyleType.NEUTRAL,
}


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


def _render_style_variants() -> Dict[str, Dict[str, Any]]:
    """Genera 4 variantes reales de estilo (TECH, BLUEPRINT, MONO, INSTITUTIONAL) en SVG inline."""
    import sketion

    payload = {
        "level": "Container",
        "system_name": "Sketion Live Style Preview",
        "actors": [{"id": "dev", "label": "Architect", "role": "Design & CI"}],
        "containers": [
            {"id": "web", "label": "Next.js Studio", "tech": "React / SVG", "shape": "browser", "description": "Interactive Preview"},
            {"id": "api", "label": "FastAPI Core", "tech": "Python 3.12", "shape": "hexagon", "is_hero": True, "description": "Layout & VCS Engine"},
            {"id": "db", "label": "PostgreSQL", "tech": "ACID Store", "shape": "database", "description": "Versioned Specs"},
        ],
        "external_systems": [{"id": "stripe", "label": "Stripe API", "tech": "External PSP", "description": "Billing Webhooks"}],
        "relationships": [
            {"from": "dev", "to": "web", "label": "HTTPS", "critical": True},
            {"from": "web", "to": "api", "label": "REST / JSON", "critical": True},
            {"from": "api", "to": "db", "label": "SQL"},
            {"from": "api", "to": "stripe", "label": "Webhooks"},
        ],
    }

    styles = [
        ("TECH", VisualStyleType.TECH),
        ("BLUEPRINT", VisualStyleType.BLUEPRINT),
        ("MONO", VisualStyleType.MONO),
        ("INSTITUTIONAL", VisualStyleType.INSTITUTIONAL),
    ]
    variants: Dict[str, Dict[str, Any]] = {}
    with tempfile.TemporaryDirectory() as td:
        for key, st_enum in styles:
            res = sketion.render(payload=payload, archetype="c4_model", style=st_enum, title=f"STYLE PREVIEW — {key}")
            sp = os.path.join(td, f"{key.lower()}.svg")
            res.export(sp, format="svg")
            variants[key] = {
                "svg": Path(sp).read_text(encoding="utf-8"),
                "vcs": res.vcs_score,
                "explain": res.explain(),
            }
    return variants


def _build_ab_pairs(gallery_dir: Optional[str] = None) -> List[Dict[str, Any]]:
    """Prepara pares ciegos A/B (Sketion vs Baseline plano) para evaluación humana real."""
    pairs_spec = [
        {
            "id": "ab_01_fintech_c4",
            "title": "Fintech Settlement C4 Architecture",
            "svg_file": "11_c4_container_blueprint.svg",
            "baseline_labels": ["Merchant", "Next.js Portal", "FastAPI Core", "PostgreSQL", "Stripe API"],
            "prompt": "C4 Container diagram for PayFlow Settlement Platform with Next.js, FastAPI, Worker, PostgreSQL, Kafka, Stripe and OpenAI.",
        },
        {
            "id": "ab_02_docker_compose",
            "title": "Docker Compose Cloud Topology",
            "svg_file": "09_adapter_docker_compose_infra.svg",
            "baseline_labels": ["Web Portal", "Nginx Gateway", "FastAPI Core", "Postgres DB", "Kafka Bus"],
            "prompt": "Auto-imported docker-compose.yml stack with Next.js, Nginx, FastAPI, OpenAI worker, Postgres, Redis and Kafka.",
        },
        {
            "id": "ab_03_customer_journey",
            "title": "Developer Adoption Customer Journey",
            "svg_file": "12_customer_journey_map.svg",
            "baseline_labels": ["Discovery", "First Import", "Customization", "CI Automation", "Team Adoption"],
            "prompt": "Customer Journey Map with 5 stages, touchpoints, emotional curve (-2..+2) and actionable opportunities.",
        },
    ]

    gpath = Path(gallery_dir) if gallery_dir else None
    pairs: List[Dict[str, Any]] = []
    for sp in pairs_spec:
        cand_svg = ""
        if gpath and (gpath / sp["svg_file"]).is_file():
            cand_svg = (gpath / sp["svg_file"]).read_text(encoding="utf-8")
        if not cand_svg:
            import sketion
            res = sketion.compose(sp["prompt"], style=VisualStyleType.TECH)
            with tempfile.TemporaryDirectory() as td:
                tmp_svg = os.path.join(td, "cand.svg")
                res.export(tmp_svg, format="svg")
                cand_svg = Path(tmp_svg).read_text(encoding="utf-8")
        base_svg = _build_flat_box_baseline_svg(sp["title"], sp["baseline_labels"])
        pairs.append({
            "id": sp["id"],
            "title": sp["title"],
            "prompt": sp["prompt"],
            "candidate_svg": cand_svg,
            "baseline_svg": base_svg,
        })
    return pairs


def generate_viewer_html(output_path: str,
                         gallery_dir: Optional[str] = None,
                         title: str = "Sketion v12.3 — Interactive Studio, Gallery & Blind Human A/B Evaluator") -> str:
    """
    Genera una aplicación HTML estática 100% autocontenida (con SVGs embebidos inline -> cero 404
    en Safari, Chrome, http://127.0.0.1 o file://) y soporte en vivo de /api/generate cuando se sirve con --serve.
    """
    root_dir = Path(__file__).resolve().parent.parent
    gal_path = Path(gallery_dir) if gallery_dir else (root_dir / "docs" / "gallery" / "showcase_v11")

    showcase_items: List[Dict[str, Any]] = []
    if gal_path.is_dir():
        for svg_f in sorted(gal_path.glob("*.svg")):
            svg_raw = svg_f.read_text(encoding="utf-8", errors="replace")
            showcase_items.append({
                "id": svg_f.stem,
                "label": svg_f.stem.replace("_", " ").title(),
                "size_kb": round(svg_f.stat().st_size / 1024.0, 1),
                "svg": svg_raw,
            })

    style_variants = _render_style_variants()
    ab_pairs = _build_ab_pairs(str(gal_path) if gal_path.is_dir() else None)
    taxonomy = FailureAuditor.get_taxonomy_catalog()

    app_data = {
        "showcase": showcase_items,
        "styles": style_variants,
        "ab_pairs": ab_pairs,
        "taxonomy": taxonomy,
    }
    json_payload = json.dumps(app_data, ensure_ascii=False).replace("</", "<\\/")

    html_doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>{html.escape(title)}</title>
<style>
  :root {{
    --bg: #F8FAFC; --surface: #FFFFFF; --elevated: #F1F5F9; --border: #CBD5E1;
    --text: #0F172A; --muted: #475569; --accent: #2563EB; --accent-fg: #FFFFFF;
    --ok: #059669; --warn: #D97706; --err: #DC2626;
  }}
  [data-theme="dark"] {{
    --bg: #0B1120; --surface: #111827; --elevated: #1E293B; --border: #334155;
    --text: #F8FAFC; --muted: #94A3B8; --accent: #38BDF8; --accent-fg: #0B1120;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: Inter, -apple-system, BlinkMacSystemFont, sans-serif; background: var(--bg); color: var(--text); }}
  header {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 12px 22px; background: var(--surface); border-bottom: 1px solid var(--border); position: sticky; top: 0; z-index: 30; flex-wrap: wrap; }}
  header h1 {{ margin: 0; font-size: 15px; letter-spacing: 0.02em; display: flex; align-items: center; gap: 8px; }}
  .badge-ver {{ font-size: 11px; padding: 2px 8px; border-radius: 999px; background: var(--elevated); border: 1px solid var(--border); color: var(--accent); font-family: ui-monospace, monospace; }}
  .tabs {{ display: flex; gap: 6px; flex-wrap: wrap; }}
  button, select, input[type="text"] {{ font: inherit; border-radius: 8px; border: 1px solid var(--border); background: var(--surface); color: var(--text); padding: 7px 12px; font-size: 13px; }}
  button {{ cursor: pointer; transition: background 0.12s ease, border-color 0.12s ease; }}
  button:hover {{ border-color: var(--accent); }}
  button.active, button.primary {{ background: var(--accent); color: var(--accent-fg); border-color: var(--accent); font-weight: 600; }}
  textarea {{ width: 100%; min-height: 150px; border-radius: 10px; border: 1px solid var(--border); background: var(--elevated); color: var(--text); padding: 12px; font-family: ui-monospace, SFMono-Regular, monospace; font-size: 12px; resize: vertical; }}
  main {{ max-width: 1480px; margin: 0 auto; padding: 18px 22px 48px; }}
  .panel {{ display: none; }}
  .panel.active {{ display: block; }}
  .card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px; margin-bottom: 16px; }}
  .toolbar {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; margin-bottom: 12px; }}
  .toolbar-group {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .svg-viewport {{ position: relative; background: var(--elevated); border: 1px solid var(--border); border-radius: 10px; overflow: auto; min-height: 460px; max-height: 76vh; display: flex; align-items: center; justify-content: center; padding: 16px; }}
  .svg-inner {{ transform-origin: top center; transition: transform 0.12s ease; display: flex; align-items: center; justify-content: center; width: 100%; }}
  .svg-inner svg {{ max-width: 100%; height: auto; display: block; border-radius: 6px; box-shadow: 0 4px 20px rgba(15, 23, 42, 0.08); }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 16px; }}
  .studio-grid {{ display: grid; grid-template-columns: 380px 1fr; gap: 16px; align-items: start; }}
  @media (max-width: 1024px) {{ .studio-grid {{ grid-template-columns: 1fr; }} }}
  .showcase-bar {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; }}
  .meta-row {{ display: flex; gap: 10px; align-items: center; flex-wrap: wrap; font-size: 12px; color: var(--muted); margin-bottom: 10px; }}
  .pill {{ display: inline-block; padding: 3px 10px; border-radius: 999px; background: var(--elevated); border: 1px solid var(--border); font-family: ui-monospace, monospace; font-size: 11px; color: var(--text); }}
  .pill.ok {{ border-color: var(--ok); color: var(--ok); }}
  pre {{ background: var(--elevated); border: 1px solid var(--border); border-radius: 8px; padding: 12px; overflow: auto; font-size: 12px; white-space: pre-wrap; margin: 8px 0 0; }}
  .tax-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 8px; margin-top: 10px; }}
  .tax-chip {{ text-align: left; padding: 8px 10px; font-size: 12px; border-radius: 8px; }}
  .tax-chip.selected {{ background: #FEE2E2; border-color: #DC2626; color: #7F1D1D; }}
  [data-theme="dark"] .tax-chip.selected {{ background: #450A0A; border-color: #F87171; color: #FECACA; }}
  .sliders {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 10px; margin: 12px 0; }}
  .slider-item {{ background: var(--elevated); padding: 10px; border-radius: 8px; font-size: 12px; }}
  .slider-item input {{ width: 100%; }}
  .stats-row {{ display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 14px; }}
  .stat-box {{ flex: 1; min-width: 150px; background: var(--elevated); border: 1px solid var(--border); border-radius: 10px; padding: 12px; }}
  .stat-val {{ font-size: 22px; font-weight: 700; color: var(--accent); }}
  .hist-bar {{ display: flex; align-items: center; gap: 8px; font-size: 12px; margin: 4px 0; }}
  .hist-fill {{ height: 10px; border-radius: 999px; background: var(--accent); min-width: 8px; }}
</style>
</head>
<body>
<header>
  <h1>SKETION STUDIO <span class="badge-ver">v12.4</span></h1>
  <div class="tabs">
    <button class="tab-btn active" data-tab="gallery">1. Showcase Gallery</button>
    <button class="tab-btn" data-tab="studio">2. Live Playground</button>
    <button class="tab-btn" data-tab="styles">3. Style Switcher + Explain</button>
    <button class="tab-btn" data-tab="ab">4. Blind A/B Eval (F01-F12)</button>
    <button id="themeToggle">Dark UI</button>
  </div>
</header>
<main>
  <!-- TAB 1: SHOWCASE GALLERY (INLINE SVGS -> 0 404s) -->
  <section id="tab-gallery" class="panel active">
    <div class="card">
      <div class="toolbar">
        <div class="toolbar-group">
          <input type="text" id="gallerySearch" placeholder="Filter diagrams (e.g. c4, docker, bento, mono)..." style="min-width: 280px;"/>
          <span class="pill" id="galleryCountPill"></span>
        </div>
        <div class="toolbar-group">
          <button id="galZoomOut">-</button>
          <span class="pill" id="galZoomLbl">100%</span>
          <button id="galZoomIn">+</button>
          <button id="galZoomReset">Fit</button>
          <button class="primary" id="galDownloadSvg">Download SVG</button>
          <button id="galCopySvg">Copy SVG</button>
        </div>
      </div>
      <div class="showcase-bar" id="galleryButtons"></div>
      <div class="meta-row" id="galleryMeta"></div>
      <div class="svg-viewport"><div class="svg-inner" id="galleryStage"></div></div>
    </div>
  </section>

  <!-- TAB 2: LIVE PLAYGROUND (PROMPT OR REAL CODE -> SVG / PDF / EXCALIDRAW / MERMAID) -->
  <section id="tab-studio" class="panel">
    <div class="studio-grid">
      <div class="card" style="margin:0;">
        <div class="meta-row"><strong>Input Mode &amp; Presets</strong> <span class="pill" id="apiStatusPill">Checking API...</span></div>
        <div class="toolbar-group" style="margin-bottom:10px;">
          <select id="studioMode" style="flex:1;">
            <option value="compose">Natural Prompt (compose)</option>
            <option value="import">Real Source (SQL / Prisma / Docker / K8s / MD / CSV)</option>
            <option value="render">Structured Archetype (C4 / Journey / Bento / Table)</option>
          </select>
        </div>
        <div class="toolbar-group" style="margin-bottom:10px;">
          <select id="studioStyle" style="flex:1;">
            <option value="tech">Theme: TECH</option>
            <option value="blueprint">Theme: BLUEPRINT (Dark)</option>
            <option value="mono">Theme: MONO (Chroma=0)</option>
            <option value="institutional">Theme: INSTITUTIONAL</option>
            <option value="editorial">Theme: EDITORIAL</option>
            <option value="engineering">Theme: ENGINEERING</option>
            <option value="education">Theme: EDUCATION</option>
          </select>
          <select id="studioArchetype" style="flex:1;">
            <option value="c4_model">c4_model</option>
            <option value="customer_journey">customer_journey</option>
            <option value="bento_kpi">bento_kpi</option>
            <option value="comparison_table">comparison_table</option>
            <option value="er_data_model">er_data_model</option>
            <option value="value_chain">value_chain</option>
          </select>
        </div>
        <div class="toolbar-group" style="margin-bottom:10px;">
          <button class="preset-btn" data-preset="prompt">Preset: Fintech</button>
          <button class="preset-btn" data-preset="sql">Preset: SQL ER</button>
          <button class="preset-btn" data-preset="docker">Preset: Docker</button>
          <button class="preset-btn" data-preset="terraform">Preset: Terraform</button>
          <button class="preset-btn" data-preset="c4">Preset: C4</button>
        </div>
        <textarea id="studioInput" placeholder="Describe your architecture, or paste SQL DDL, Prisma, docker-compose.yml, Kubernetes YAML, Markdown, or CSV..."></textarea>
        <div class="toolbar-group" style="margin-top:12px;">
          <button class="primary" id="studioRunBtn" style="flex:1;">Generate Diagram</button>
        </div>
        <div class="meta-row" id="studioFeedback" style="margin-top:10px;"></div>
      </div>

      <div class="card" style="margin:0;">
        <div class="toolbar">
          <div class="toolbar-group">
            <span class="pill ok" id="studioVcsPill">VCS: --</span>
            <span class="pill" id="studioArchPill">Archetype: --</span>
          </div>
          <div class="toolbar-group">
            <button id="stZoomOut">-</button>
            <span class="pill" id="stZoomLbl">100%</span>
            <button id="stZoomIn">+</button>
            <button id="stZoomReset">Fit</button>
            <button class="primary" id="dlStudioSvg">SVG</button>
            <button id="dlStudioExcalidraw">Excalidraw</button>
            <button id="dlStudioPdf">PDF</button>
            <button id="dlStudioPptx">PPTX</button>
            <button id="dlStudioMmd">Mermaid</button>
          </div>
        </div>
        <div class="svg-viewport"><div class="svg-inner" id="studioStage"><div class="meta-row">Click "Generate Diagram" to compile live with Sketion.</div></div></div>
        <details style="margin-top:12px;">
          <summary style="cursor:pointer;font-weight:600;font-size:13px;">Explainability &amp; Mermaid Output</summary>
          <pre id="studioExplain"></pre>
        </details>
      </div>
    </div>
  </section>

  <!-- TAB 3: STYLE SWITCHER + EXPLAIN -->
  <section id="tab-styles" class="panel">
    <div class="card">
      <div class="toolbar">
        <div class="toolbar-group">
          <strong>Live Style Lock:</strong>
          <button class="style-btn active" data-style="TECH">TECH</button>
          <button class="style-btn" data-style="BLUEPRINT">BLUEPRINT (Dark)</button>
          <button class="style-btn" data-style="MONO">MONO (Chroma=0)</button>
          <button class="style-btn" data-style="INSTITUTIONAL">INSTITUTIONAL</button>
          <span class="pill ok" id="styleVcsPill">VCS: --</span>
        </div>
        <div class="toolbar-group">
          <button id="styZoomOut">-</button>
          <span class="pill" id="styZoomLbl">100%</span>
          <button id="styZoomIn">+</button>
          <button id="styZoomReset">Fit</button>
          <button class="primary" id="styDownloadSvg">Download SVG</button>
        </div>
      </div>
      <div class="svg-viewport"><div class="svg-inner" id="styleStage"></div></div>
      <details open style="margin-top: 12px;">
        <summary style="cursor:pointer; font-weight:600; font-size:13px;">DesignDecisionTrace — result.explain()</summary>
        <pre id="styleExplain"></pre>
      </details>
    </div>
  </section>

  <!-- TAB 4: BLIND HUMAN A/B EVALUATOR -->
  <section id="tab-ab" class="panel">
    <div class="card">
      <div class="stats-row">
        <div class="stat-box"><div class="meta-row">Evaluations Recorded</div><div class="stat-val" id="statCount">0</div></div>
        <div class="stat-box"><div class="meta-row">Candidate Preference</div><div class="stat-val" id="statWin">0%</div></div>
        <div class="stat-box"><div class="meta-row">Mean Human DAS</div><div class="stat-val" id="statDas">0.0</div></div>
        <div class="stat-box" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
          <button class="primary" id="exportJsonBtn">Export JSON Report</button>
          <button id="clearEvalBtn">Reset</button>
        </div>
      </div>
      <div id="histBox" style="margin-bottom:12px;"></div>
      <div class="meta-row">
        <strong>Pair:</strong>
        <select id="abPairSelect"></select>
        <span class="pill" id="abPromptPill"></span>
        <button id="revealBtn">Reveal Identities</button>
      </div>
      <div class="grid-2">
        <div class="card" style="margin:0;">
          <div class="meta-row"><strong id="labelLeft">DIAGRAM A (BLIND)</strong></div>
          <div class="svg-viewport" style="min-height:340px;"><div class="svg-inner" id="stageLeft"></div></div>
        </div>
        <div class="card" style="margin:0;">
          <div class="meta-row"><strong id="labelRight">DIAGRAM B (BLIND)</strong></div>
          <div class="svg-viewport" style="min-height:340px;"><div class="svg-inner" id="stageRight"></div></div>
        </div>
      </div>
      <div class="card" style="margin-top:16px;">
        <div class="meta-row">
          <strong>1. Blind Winner (Shortcuts: A / T / B):</strong>
          <button class="win-btn" data-win="left">Prefer Diagram A</button>
          <button class="win-btn" data-win="tie">Tie</button>
          <button class="win-btn" data-win="right">Prefer Diagram B</button>
        </div>
        <div class="meta-row"><strong>2. Design Advantage Score (DAS) — Perceived Score (0-100):</strong></div>
        <div class="sliders" id="dasSliders"></div>
        <div class="meta-row"><strong>3. Observed Failure Modes (F01..F12):</strong></div>
        <div class="tax-grid" id="taxGrid"></div>
        <div style="margin-top:14px;display:flex;gap:10px;align-items:center;">
          <button class="primary" id="submitEvalBtn">Save Blind Rating</button>
          <span class="meta-row" id="saveStatus" style="margin:0;"></span>
        </div>
      </div>
    </div>
  </section>
</main>
<script>
const APP = {json_payload};
const STORAGE_KEY = "sketion_v12_3_human_ab_evals";
const DAS_DIMS = [
  ["semantic_fidelity", "Semantic Fidelity (20%)"],
  ["visual_hierarchy", "Visual Hierarchy (20%)"],
  ["readability", "Readability (15%)"],
  ["audience_fit", "Audience Fit (15%)"],
  ["visual_quality", "Visual Quality (15%)"],
  ["aesthetic_polish", "Aesthetic Polish (15%)"]
];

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

function bindZoom(stageId, lblId, outId, inId, resetId) {{
  let scale = 1.0;
  const apply = () => {{
    document.getElementById(stageId).style.transform = `scale(${{scale}})`;
    document.getElementById(lblId).textContent = Math.round(scale * 100) + "%";
  }};
  document.getElementById(outId).addEventListener("click", () => {{ scale = Math.max(0.4, Number((scale - 0.15).toFixed(2))); apply(); }});
  document.getElementById(inId).addEventListener("click", () => {{ scale = Math.min(2.6, Number((scale + 0.15).toFixed(2))); apply(); }});
  document.getElementById(resetId).addEventListener("click", () => {{ scale = 1.0; apply(); }});
  return () => {{ scale = 1.0; apply(); }};
}}

const resetGalZoom = bindZoom("galleryStage", "galZoomLbl", "galZoomOut", "galZoomIn", "galZoomReset");
const resetStudioZoom = bindZoom("studioStage", "stZoomLbl", "stZoomOut", "stZoomIn", "stZoomReset");
const resetStyZoom = bindZoom("styleStage", "styZoomLbl", "styZoomOut", "styZoomIn", "styZoomReset");

// Tabs & UI Dark Mode
document.querySelectorAll(".tab-btn").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
  }});
}});
document.getElementById("themeToggle").addEventListener("click", () => {{
  const root = document.documentElement;
  root.dataset.theme = root.dataset.theme === "dark" ? "" : "dark";
}});

// TAB 1: SHOWCASE GALLERY (INLINE SVGs -> ZERO 404s)
let currentGalItem = null;
const gBtns = document.getElementById("galleryButtons");
function showGalleryItem(item) {{
  currentGalItem = item;
  resetGalZoom();
  document.querySelectorAll(".gal-btn").forEach(b => b.classList.toggle("active", b.dataset.id === item.id));
  document.getElementById("galleryMeta").innerHTML = `<span class="pill">${{item.id}}</span><span class="pill ok">${{item.size_kb}} KB Inline SVG</span>`;
  document.getElementById("galleryStage").innerHTML = item.svg;
}}
function renderGalleryButtons(filterText = "") {{
  const q = filterText.trim().toLowerCase();
  gBtns.innerHTML = "";
  const matches = APP.showcase.filter(it => !q || it.id.toLowerCase().includes(q) || it.label.toLowerCase().includes(q));
  document.getElementById("galleryCountPill").textContent = matches.length + " / " + APP.showcase.length + " diagrams";
  matches.forEach(item => {{
    const b = document.createElement("button");
    b.className = "gal-btn";
    b.dataset.id = item.id;
    b.textContent = item.id.slice(0, 2) + " · " + item.label.slice(3, 30);
    b.addEventListener("click", () => showGalleryItem(item));
    gBtns.appendChild(b);
  }});
  if (matches.length && (!currentGalItem || !matches.some(m => m.id === currentGalItem.id))) {{
    showGalleryItem(matches[0]);
  }}
}}
document.getElementById("gallerySearch").addEventListener("input", e => renderGalleryButtons(e.target.value));
document.getElementById("galDownloadSvg").addEventListener("click", () => {{
  if (currentGalItem) downloadBlob(currentGalItem.svg, currentGalItem.id + ".svg", "image/svg+xml");
}});
document.getElementById("galCopySvg").addEventListener("click", async () => {{
  if (currentGalItem && navigator.clipboard) {{
    await navigator.clipboard.writeText(currentGalItem.svg);
    document.getElementById("galCopySvg").textContent = "Copied!";
    setTimeout(() => document.getElementById("galCopySvg").textContent = "Copy SVG", 1400);
  }}
}});
renderGalleryButtons("");

// TAB 2: LIVE PLAYGROUND
const PRESETS = {{
  prompt: {{ mode: "compose", style: "blueprint", text: "Arquitectura Fintech Zero-Trust: Cloudflare WAF protege API Gateway, enruta a Core de Pagos FastAPI para publicar eventos en Kafka y persistir en PostgreSQL Ledger y Redis Cache." }},
  sql: {{ mode: "import", style: "tech", text: "CREATE TABLE organizations (id UUID PRIMARY KEY, name TEXT, plan VARCHAR(20));\\nCREATE TABLE users (id UUID PRIMARY KEY, org_id UUID REFERENCES organizations(id), email TEXT);\\nCREATE TABLE invoices (id UUID PRIMARY KEY, org_id UUID REFERENCES organizations(id), amount_cents INT, status TEXT);" }},
  docker: {{ mode: "import", style: "blueprint", text: "services:\\n  web:\\n    image: nextjs:15\\n    ports: ['3000:3000']\\n    depends_on: [api]\\n  api:\\n    image: python:3.12-fastapi\\n    depends_on: [postgres, kafka]\\n  postgres:\\n    image: postgres:16\\n  kafka:\\n    image: bitnami/kafka:3.7" }},
  terraform: {{ mode: "import", style: "blueprint", text: 'resource "aws_cloudfront_distribution" "edge_cdn" {{\\n  origin = aws_apigatewayv2_api.payments_gw.id\\n}}\\nresource "aws_apigatewayv2_api" "payments_gw" {{\\n  target = aws_lambda_function.checkout_core.arn\\n}}\\nresource "aws_lambda_function" "checkout_core" {{\\n  depends_on = [aws_db_instance.ledger_postgres, aws_sqs_queue.settlement_events]\\n}}\\nresource "aws_sqs_queue" "settlement_events" {{}}\\nresource "aws_db_instance" "ledger_postgres" {{}}' }},
  c4: {{ mode: "render", style: "blueprint", archetype: "c4_model", text: JSON.stringify({{ level: "Container", system_name: "AI Billing Platform" }}, null, 2) }}
}};
document.getElementById("studioInput").value = PRESETS.prompt.text;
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
async function checkApi() {{
  try {{
    const r = await fetch("/api/health");
    if (r.ok) {{
      document.getElementById("apiStatusPill").textContent = "Live Engine Connected";
      document.getElementById("apiStatusPill").classList.add("ok");
      return;
    }}
  }} catch (_) {{}}
  document.getElementById("apiStatusPill").textContent = "Static Mode (run --serve for Live)";
}}
checkApi();

document.getElementById("studioRunBtn").addEventListener("click", async () => {{
  const fb = document.getElementById("studioFeedback");
  fb.textContent = "Compiling diagram with Sketion...";
  try {{
    const resp = await fetch("/api/generate", {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify({{
        mode: document.getElementById("studioMode").value,
        style: document.getElementById("studioStyle").value,
        archetype: document.getElementById("studioArchetype").value,
        input: document.getElementById("studioInput").value
      }})
    }});
    const data = await resp.json();
    if (!resp.ok || data.error) throw new Error(data.error || "Generation failed");
    lastStudioResult = data;
    resetStudioZoom();
    document.getElementById("studioStage").innerHTML = data.svg;
    document.getElementById("studioVcsPill").textContent = "VCS: " + Number(data.vcs).toFixed(1) + " / 100";
    document.getElementById("studioArchPill").textContent = "Archetype: " + data.archetype;
    document.getElementById("studioExplain").textContent = (data.explain || "") + "\\n\\n--- MERMAID ---\\n" + (data.mermaid || "");
    fb.textContent = "Generated in " + data.elapsed_ms + " ms (" + data.elements + " vector elements).";
  }} catch (err) {{
    fb.textContent = "Error: " + err.message + " (Start with: python3 sketion_cli.py viewer --serve)";
  }}
}});

document.getElementById("dlStudioSvg").addEventListener("click", () => {{
  if (lastStudioResult) downloadBlob(lastStudioResult.svg, "sketion_diagram.svg", "image/svg+xml");
}});
document.getElementById("dlStudioExcalidraw").addEventListener("click", () => {{
  if (lastStudioResult) downloadBlob(lastStudioResult.excalidraw, "sketion_diagram.excalidraw", "application/json");
}});
document.getElementById("dlStudioPdf").addEventListener("click", () => {{
  if (lastStudioResult) downloadBlob(lastStudioResult.pdf_b64, "sketion_diagram.pdf", "application/pdf", true);
}});
document.getElementById("dlStudioPptx").addEventListener("click", () => {{
  if (lastStudioResult && lastStudioResult.pptx_b64) downloadBlob(lastStudioResult.pptx_b64, "sketion_diagram.pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation", true);
}});
document.getElementById("dlStudioMmd").addEventListener("click", () => {{
  if (lastStudioResult) downloadBlob(lastStudioResult.mermaid, "sketion_diagram.mmd", "text/plain");
}});

// TAB 3: STYLE SWITCHER
let currentStyleKey = "TECH";
function renderStyle(key) {{
  const item = APP.styles[key];
  if (!item) return;
  currentStyleKey = key;
  resetStyZoom();
  document.querySelectorAll(".style-btn").forEach(b => b.classList.toggle("active", b.dataset.style === key));
  document.getElementById("styleStage").innerHTML = item.svg;
  document.getElementById("styleVcsPill").textContent = "VCS: " + item.vcs.toFixed(1) + " / 100";
  document.getElementById("styleExplain").textContent = item.explain;
}}
document.querySelectorAll(".style-btn").forEach(b => b.addEventListener("click", () => renderStyle(b.dataset.style)));
document.getElementById("styDownloadSvg").addEventListener("click", () => {{
  const item = APP.styles[currentStyleKey];
  if (item) downloadBlob(item.svg, "sketion_style_" + currentStyleKey.toLowerCase() + ".svg", "image/svg+xml");
}});
renderStyle("TECH");

// TAB 4: BLIND HUMAN A/B EVALUATOR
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
  }});
  taxEl.appendChild(btn);
}});

function loadPair(idx) {{
  currentPairIdx = idx;
  const pair = APP.ab_pairs[idx];
  candidateOnLeft = Math.random() >= 0.5;
  selectedWinnerSide = null;
  selectedFailures.clear();
  document.querySelectorAll(".win-btn").forEach(b => b.classList.remove("active"));
  document.querySelectorAll(".tax-chip").forEach(b => b.classList.remove("selected"));
  document.getElementById("abPromptPill").textContent = pair.prompt;
  document.getElementById("labelLeft").textContent = "DIAGRAM A (BLIND)";
  document.getElementById("labelRight").textContent = "DIAGRAM B (BLIND)";
  document.getElementById("stageLeft").innerHTML = candidateOnLeft ? pair.candidate_svg : pair.baseline_svg;
  document.getElementById("stageRight").innerHTML = candidateOnLeft ? pair.baseline_svg : pair.candidate_svg;
  document.getElementById("saveStatus").textContent = "";
}}
pairSel.addEventListener("change", e => loadPair(Number(e.target.value)));
document.querySelectorAll(".win-btn").forEach(b => {{
  b.addEventListener("click", () => {{
    selectedWinnerSide = b.dataset.win;
    document.querySelectorAll(".win-btn").forEach(x => x.classList.toggle("active", x === b));
  }});
}});
document.getElementById("revealBtn").addEventListener("click", () => {{
  document.getElementById("labelLeft").textContent = candidateOnLeft ? "DIAGRAM A — SKETION CANDIDATE" : "DIAGRAM A — FLAT-BOX BASELINE";
  document.getElementById("labelRight").textContent = candidateOnLeft ? "DIAGRAM B — FLAT-BOX BASELINE" : "DIAGRAM B — SKETION CANDIDATE";
}});

function loadEvals() {{
  try {{ return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]"); }} catch (_) {{ return []; }}
}}
function refreshStats() {{
  const evals = loadEvals();
  document.getElementById("statCount").textContent = evals.length;
  const histBox = document.getElementById("histBox");
  if (!evals.length) {{
    document.getElementById("statWin").textContent = "0%";
    document.getElementById("statDas").textContent = "0.0";
    histBox.innerHTML = "";
    return;
  }}
  const wins = evals.filter(e => e.winner === "candidate").length;
  const meanDas = evals.reduce((acc, e) => acc + (Number(e.das_score) || 0), 0) / evals.length;
  document.getElementById("statWin").textContent = Math.round((wins / evals.length) * 100) + "%";
  document.getElementById("statDas").textContent = meanDas.toFixed(1);

  const counts = {{}};
  evals.forEach(e => (e.failure_codes || []).forEach(c => counts[c] = (counts[c] || 0) + 1));
  const sorted = Object.entries(counts).sort((a, b) => b[1] - a[1]);
  if (sorted.length) {{
    const maxC = sorted[0][1];
    histBox.innerHTML = "<div class='meta-row'><strong>Failure Taxonomy Histogram:</strong></div>" +
      sorted.map(([code, cnt]) => `<div class='hist-bar'><span class='pill'>${{code}}</span><div class='hist-fill' style='width:${{Math.round((cnt / maxC) * 240)}}px'></div><span>${{cnt}}</span></div>`).join("");
  }} else {{
    histBox.innerHTML = "";
  }}
}}

document.getElementById("submitEvalBtn").addEventListener("click", () => {{
  if (!selectedWinnerSide) {{
    document.getElementById("saveStatus").textContent = "Select a blind winner first (A / Tie / B).";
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

  const rec = {{
    pair_id: pair.id,
    timestamp: new Date().toISOString(),
    winner,
    candidate_scores: candScores,
    baseline_scores: baseScores,
    das_score: Number(das.toFixed(1)),
    failure_codes: Array.from(selectedFailures),
  }};
  const evals = loadEvals();
  evals.push(rec);
  localStorage.setItem(STORAGE_KEY, JSON.stringify(evals));
  refreshStats();
  document.getElementById("saveStatus").textContent = "Saved blind evaluation #" + evals.length + " (" + winner + ").";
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
</script>
</body>
</html>
"""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_doc)
    return output_path


def _execute_live_studio_request(body: Dict[str, Any]) -> Dict[str, Any]:
    """Ejecuta una generación en vivo desde el Playground del Visor (compose / import / render)."""
    import time
    import sketion

    t0 = time.time()
    mode = str(body.get("mode") or "compose").strip().lower()
    style_key = str(body.get("style") or "tech").strip().lower()
    style_enum = STYLE_MAP_LOCAL.get(style_key, VisualStyleType.TECH)
    arch = str(body.get("archetype") or "c4_model").strip()
    raw_input = str(body.get("input") or "").strip()
    if not raw_input:
        raise ValueError("Input text cannot be empty.")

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

    with tempfile.TemporaryDirectory() as td:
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


MAX_STUDIO_BODY_BYTES = 262_144  # 256 KB guard para despliegues públicos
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
                self._send_json(200, {"status": "ok", "engine": "sketion-12.4"})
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
        print(f"[OK] Sketion Studio disponible en http://{host}:{port}/index.html (Ctrl+C para detener)")
        httpd.serve_forever()
