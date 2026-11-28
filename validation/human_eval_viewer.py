"""
Sketion Interactive Local HTML Viewer & Human Blind A/B Evaluator (v12.3)
Genera una aplicación web estática 100% autocontenida (cero dependencias externas) para:
  1. Inspeccionar diagramas del muestrario, hacer zoom/pan y revisar métricas + explain().
  2. Alternar en vivo entre 4 estilos oficiales (TECH, BLUEPRINT, MONO, INSTITUTIONAL) sobre un mismo sistema.
  3. Ejecutar evaluación humana ciega A/B con aleatorización de lado (A/B), sliders DAS
     y registro estructurado de la taxonomía F01..F12 con exportación JSON compatible con FailureAuditor.
"""

import html
import http.server
import json
import os
import socketserver
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from design.theme_engine import VisualStyleType
from export.svg_exporter import SVGExporter
from render.excalidraw_builder import ExcalidrawScene
from validation.failure_taxonomy import FailureAuditor


def _build_flat_box_baseline_svg(title: str, labels: List[str]) -> str:
    """Construye un diagrama baseline monocultivo (cajas planas) para evaluación ciega A/B."""
    sc = ExcalidrawScene(roughness=1, bg_color="#FFFFFF")
    fid = sc.add_frame(title, 20.0, 20.0, 1180.0, 320.0)
    x0 = 50.0
    y0 = 120.0
    bw, bh, gap = 165.0, 82.0, 42.0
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
                         title: str = "Sketion v12.3 — Interactive Inspector & Blind Human A/B Studio") -> str:
    """
    Genera una aplicación HTML estática autocontenida con:
      - Galería interactiva de los SVGs de `gallery_dir`
      - Selector de estilos en vivo (TECH / BLUEPRINT / MONO / INSTITUTIONAL) + panel explain()
      - Evaluador humano ciego A/B con taxonomía F01..F12, cálculo DAS y exportación JSON.
    """
    root_dir = Path(__file__).resolve().parent.parent
    gal_path = Path(gallery_dir) if gallery_dir else (root_dir / "docs" / "gallery" / "showcase_v11")

    showcase_items: List[Dict[str, Any]] = []
    if gal_path.is_dir():
        for svg_f in sorted(gal_path.glob("*.svg")):
            rel_href = os.path.relpath(svg_f, Path(output_path).resolve().parent).replace("\\", "/")
            showcase_items.append({
                "id": svg_f.stem,
                "label": svg_f.stem.replace("_", " ").title(),
                "href": rel_href,
                "size_kb": round(svg_f.stat().st_size / 1024.0, 1),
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
  header {{ display: flex; align-items: center; justify-content: space-between; padding: 14px 24px; background: var(--surface); border-bottom: 1px solid var(--border); position: sticky; top: 0; z-index: 20; }}
  header h1 {{ margin: 0; font-size: 16px; letter-spacing: 0.02em; }}
  .tabs {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  button {{ cursor: pointer; font: inherit; border-radius: 8px; border: 1px solid var(--border); background: var(--surface); color: var(--text); padding: 7px 14px; font-size: 13px; }}
  button.active, button.primary {{ background: var(--accent); color: var(--accent-fg); border-color: var(--accent); font-weight: 600; }}
  main {{ max-width: 1440px; margin: 0 auto; padding: 20px 24px 48px; }}
  .panel {{ display: none; }}
  .panel.active {{ display: block; }}
  .card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px; margin-bottom: 16px; }}
  .svg-stage {{ background: var(--elevated); border: 1px solid var(--border); border-radius: 10px; padding: 12px; overflow: auto; min-height: 360px; display: flex; align-items: center; justify-content: center; }}
  .svg-stage svg, .svg-stage img {{ max-width: 100%; height: auto; display: block; }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 16px; }}
  .showcase-bar {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }}
  .meta-row {{ display: flex; gap: 12px; align-items: center; flex-wrap: wrap; font-size: 12px; color: var(--muted); margin-bottom: 10px; }}
  .pill {{ display: inline-block; padding: 3px 10px; border-radius: 999px; background: var(--elevated); border: 1px solid var(--border); font-family: ui-monospace, monospace; font-size: 11px; }}
  pre {{ background: var(--elevated); border: 1px solid var(--border); border-radius: 8px; padding: 12px; overflow: auto; font-size: 12px; white-space: pre-wrap; }}
  .tax-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 8px; margin-top: 10px; }}
  .tax-chip {{ text-align: left; padding: 8px 10px; font-size: 12px; border-radius: 8px; }}
  .tax-chip.selected {{ background: #FEE2E2; border-color: #DC2626; color: #7F1D1D; }}
  [data-theme="dark"] .tax-chip.selected {{ background: #450A0A; border-color: #F87171; color: #FECACA; }}
  .sliders {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; margin: 12px 0; }}
  .slider-item {{ background: var(--elevated); padding: 10px; border-radius: 8px; font-size: 12px; }}
  .slider-item input {{ width: 100%; }}
  .stats-row {{ display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 14px; }}
  .stat-box {{ flex: 1; min-width: 160px; background: var(--elevated); border: 1px solid var(--border); border-radius: 10px; padding: 12px; }}
  .stat-val {{ font-size: 22px; font-weight: 700; color: var(--accent); }}
</style>
</head>
<body>
<header>
  <h1>SKETION v12.3 — VIEWER &amp; BLIND HUMAN A/B EVALUATOR</h1>
  <div class="tabs">
    <button class="tab-btn active" data-tab="styles">1. Style Switcher + Explain</button>
    <button class="tab-btn" data-tab="ab">2. Blind A/B Eval (F01-F12 / DAS)</button>
    <button class="tab-btn" data-tab="gallery">3. Showcase Gallery</button>
    <button id="themeToggle">Toggle Dark UI</button>
  </div>
</header>
<main>
  <section id="tab-styles" class="panel active">
    <div class="card">
      <div class="meta-row">
        <strong>Live Style Lock Preview:</strong>
        <button class="style-btn active" data-style="TECH">TECH</button>
        <button class="style-btn" data-style="BLUEPRINT">BLUEPRINT (Dark)</button>
        <button class="style-btn" data-style="MONO">MONO (Chroma=0)</button>
        <button class="style-btn" data-style="INSTITUTIONAL">INSTITUTIONAL</button>
        <span class="pill" id="styleVcsPill">VCS: --</span>
      </div>
      <div class="svg-stage" id="styleStage"></div>
      <details open style="margin-top: 12px;">
        <summary style="cursor:pointer; font-weight:600; font-size:13px;">DesignDecisionTrace — result.explain()</summary>
        <pre id="styleExplain"></pre>
      </details>
    </div>
  </section>

  <section id="tab-ab" class="panel">
    <div class="card">
      <div class="stats-row">
        <div class="stat-box"><div class="meta-row">Evaluations Recorded</div><div class="stat-val" id="statCount">0</div></div>
        <div class="stat-box"><div class="meta-row">Candidate Preference</div><div class="stat-val" id="statWin">0%</div></div>
        <div class="stat-box"><div class="meta-row">Mean Human DAS</div><div class="stat-val" id="statDas">0.0</div></div>
        <div class="stat-box" style="display:flex;align-items:center;gap:8px;">
          <button class="primary" id="exportJsonBtn">Export JSON Report</button>
          <button id="clearEvalBtn">Reset</button>
        </div>
      </div>
      <div class="meta-row">
        <strong>Pair:</strong>
        <select id="abPairSelect" style="padding:6px 10px;border-radius:6px;border:1px solid var(--border);background:var(--surface);color:var(--text);"></select>
        <span class="pill" id="abPromptPill"></span>
        <button id="revealBtn">Reveal Identities</button>
      </div>
      <div class="grid-2">
        <div class="card" style="margin:0;">
          <div class="meta-row"><strong id="labelLeft">DIAGRAM A (BLIND)</strong></div>
          <div class="svg-stage" id="stageLeft"></div>
        </div>
        <div class="card" style="margin:0;">
          <div class="meta-row"><strong id="labelRight">DIAGRAM B (BLIND)</strong></div>
          <div class="svg-stage" id="stageRight"></div>
        </div>
      </div>
      <div class="card" style="margin-top:16px;">
        <div class="meta-row">
          <strong>1. Blind Winner:</strong>
          <button class="win-btn" data-win="left">Prefer Diagram A</button>
          <button class="win-btn" data-win="tie">Tie</button>
          <button class="win-btn" data-win="right">Prefer Diagram B</button>
        </div>
        <div class="meta-row"><strong>2. Design Advantage Score (DAS) — Perceived Delta for Preferred Side (0-100):</strong></div>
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

  <section id="tab-gallery" class="panel">
    <div class="card">
      <div class="showcase-bar" id="galleryButtons"></div>
      <div class="meta-row" id="galleryMeta"></div>
      <div class="svg-stage" id="galleryStage"></div>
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

let currentPairIdx = 0;
let candidateOnLeft = true;
let selectedWinnerSide = null;
let selectedFailures = new Set();
let revealed = false;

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

// 1. Style Switcher
function renderStyle(key) {{
  const item = APP.styles[key];
  if (!item) return;
  document.querySelectorAll(".style-btn").forEach(b => b.classList.toggle("active", b.dataset.style === key));
  document.getElementById("styleStage").innerHTML = item.svg;
  document.getElementById("styleVcsPill").textContent = "VCS: " + item.vcs.toFixed(1) + " / 100";
  document.getElementById("styleExplain").textContent = item.explain;
}}
document.querySelectorAll(".style-btn").forEach(b => b.addEventListener("click", () => renderStyle(b.dataset.style)));
renderStyle("TECH");

// 2. Blind A/B Evaluator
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
  revealed = false;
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
  revealed = true;
  document.getElementById("labelLeft").textContent = candidateOnLeft ? "DIAGRAM A — SKETION CANDIDATE" : "DIAGRAM A — FLAT-BOX BASELINE";
  document.getElementById("labelRight").textContent = candidateOnLeft ? "DIAGRAM B — FLAT-BOX BASELINE" : "DIAGRAM B — SKETION CANDIDATE";
}});

function loadEvals() {{
  try {{ return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]"); }} catch (_) {{ return []; }}
}}
function refreshStats() {{
  const evals = loadEvals();
  document.getElementById("statCount").textContent = evals.length;
  if (!evals.length) {{
    document.getElementById("statWin").textContent = "0%";
    document.getElementById("statDas").textContent = "0.0";
    return;
  }}
  const wins = evals.filter(e => e.winner === "candidate").length;
  const meanDas = evals.reduce((acc, e) => acc + (Number(e.das_score) || 0), 0) / evals.length;
  document.getElementById("statWin").textContent = Math.round((wins / evals.length) * 100) + "%";
  document.getElementById("statDas").textContent = meanDas.toFixed(1);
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
  const blob = new Blob([JSON.stringify(loadEvals(), null, 2)], {{ type: "application/json" }});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "sketion_human_ab_evaluations.json";
  a.click();
}});
document.getElementById("clearEvalBtn").addEventListener("click", () => {{
  localStorage.removeItem(STORAGE_KEY);
  refreshStats();
}});

if (APP.ab_pairs.length) loadPair(0);
refreshStats();

// 3. Showcase Gallery
const gBtns = document.getElementById("galleryButtons");
function showGalleryItem(idx) {{
  const item = APP.showcase[idx];
  if (!item) return;
  document.querySelectorAll(".gal-btn").forEach((b, i) => b.classList.toggle("active", i === idx));
  document.getElementById("galleryMeta").innerHTML = `<span class="pill">${{item.id}}</span><span class="pill">${{item.size_kb}} KB SVG</span><a href="${{item.href}}" target="_blank">Open Raw SVG</a>`;
  document.getElementById("galleryStage").innerHTML = `<img src="${{item.href}}" alt="${{item.label}}"/>`;
}}
APP.showcase.forEach((item, idx) => {{
  const b = document.createElement("button");
  b.className = "gal-btn";
  b.textContent = item.id.slice(0, 2) + " · " + item.label.slice(3, 28);
  b.addEventListener("click", () => showGalleryItem(idx));
  gBtns.appendChild(b);
}});
if (APP.showcase.length) showGalleryItem(0);
</script>
</body>
</html>
"""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_doc)
    return output_path


def serve_viewer(directory: str, port: int = 8765) -> None:
    """Sirve localmente el Visor HTML de Sketion usando http.server de la librería estándar."""
    os.chdir(directory)
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        print(f"[OK] Sketion Viewer disponible en http://127.0.0.1:{port}/index.html (Ctrl+C para detener)")
        httpd.serve_forever()
