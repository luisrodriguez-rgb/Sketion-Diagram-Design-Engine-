"""
Sketion Input Adapter — Markdown & CSV -> Tree, Gantt, Quadrant, Radar & Value Chain (v12.1)
Detecta automáticamente la forma de los datos tabulares o jerárquicos y genera
el payload exacto para VisualTypes27Engine.
"""

import csv
import io
import re
from typing import Any, Dict, List, Optional, Tuple


def _to_float(raw: Any, default: float = 0.0) -> float:
    m = re.search(r"-?\d+(?:\.\d+)?", str(raw or ""))
    return float(m.group(0)) if m else default


def _classify_and_build_table(headers: List[str], rows: List[Dict[str, str]], title: Optional[str] = None) -> Tuple[str, Dict[str, Any]]:
    h_low = [h.strip().lower() for h in headers]
    if not rows:
        return "tree", {"title": title or "EMPTY TABLE", "root": title or "Root", "branches": []}

    def _find_col(candidates: Tuple[str, ...]) -> Optional[str]:
        for orig, low in zip(headers, h_low):
            if any(c in low for c in candidates):
                return orig
        return None

    label_col = _find_col(("task", "tarea", "name", "nombre", "stage", "etapa", "axis", "dimension", "eje", "item", "titulo", "title", "step", "paso")) or headers[0]
    start_col = _find_col(("start", "inicio", "from", "desde"))
    end_col = _find_col(("end", "fin", "to", "hasta", "duration"))
    impact_col = _find_col(("impact", "impacto", "value", "valor", "y"))
    effort_col = _find_col(("effort", "esfuerzo", "cost", "costo", "x"))
    score_col = _find_col(("score", "puntaje", "rating", "nivel", "pct"))
    desc_col = _find_col(("desc", "detail", "detalle", "owner", "responsable", "notes", "nota"))

    # 1. Cronograma -> GANTT
    if start_col and end_col:
        tasks = []
        for idx, r in enumerate(rows[:6]):
            st = _to_float(r.get(start_col), idx * 0.5)
            en = _to_float(r.get(end_col), st + 0.8)
            if en <= st:
                en = st + 0.6
            tasks.append({
                "label": str(r.get(label_col) or f"Task {idx+1}").strip(),
                "start": st,
                "end": en,
                "is_hero": (idx in (1, len(rows) - 1)),
            })
        return "gantt", {"title": title or "CRONOGRAMA TABULAR (GANTT)", "tasks": tasks}

    # 2. Impacto vs Esfuerzo -> QUADRANT
    if impact_col and effort_col:
        items = []
        for r in rows[:8]:
            lbl = str(r.get(label_col) or "Item").strip()
            imp = _to_float(r.get(impact_col), 5.0)
            eff = _to_float(r.get(effort_col), 5.0)
            items.append({"label": f"{lbl} ({imp:g}/{eff:g})", "impact": imp, "effort": eff})
        return "quadrant", {"title": title or "MATRIZ DE PRIORIZACIÓN (QUADRANT)", "items": items}

    # 3. Ejes + Puntaje -> RADAR_SPIDER
    if score_col and len(rows) >= 3:
        axes = [str(r.get(label_col) or f"Axis {i+1}").strip() for i, r in enumerate(rows[:6])]
        scores = [min(100.0, max(10.0, _to_float(r.get(score_col), 65.0))) for r in rows[:6]]
        return "radar_spider", {"title": title or "EVALUACIÓN MULTIDIMENSIONAL (RADAR)", "axes": axes, "scores": scores}

    # 4. Etapas / Pasos -> VALUE_CHAIN
    if any(k in " ".join(h_low) for k in ("stage", "etapa", "step", "paso", "fase", "phase")):
        stages = []
        for idx, r in enumerate(rows[:6]):
            stages.append({
                "label": str(r.get(label_col) or f"Paso {idx+1}").strip(),
                "description": str(r.get(desc_col) or "").strip() if desc_col else "",
                "is_hero": (idx == len(rows) // 2),
            })
        return "value_chain", {"title": title or "CADENA DE VALOR", "stages": stages}

    # 5. Fallback estructurado -> TREE
    branches = []
    for r in rows[:5]:
        leaves = [f"{k}: {v}" for k, v in r.items() if k != label_col and str(v or "").strip()][:3]
        branches.append({"title": str(r.get(label_col) or "Item").strip(), "leaves": leaves or ["Detalle"]})
    return "tree", {"title": title or "TAXONOMÍA DE DATOS", "root": title or "Dataset", "branches": branches}


def parse_csv(text: str, title: Optional[str] = None) -> Tuple[str, Dict[str, Any]]:
    """Convierte datos CSV en el tipo visual óptimo (Gantt, Quadrant, Radar, Value Chain o Tree)."""
    stream = io.StringIO((text or "").strip())
    reader = csv.DictReader(stream)
    headers = [h for h in (reader.fieldnames or []) if h]
    rows = [dict(r) for r in reader if any(str(v or "").strip() for v in r.values())]
    return _classify_and_build_table(headers, rows, title=title)


def parse_markdown(text: str, title: Optional[str] = None) -> Tuple[str, Dict[str, Any]]:
    """Convierte tablas Markdown o esquemas jerárquicos (# / bullets) en payload visual."""
    lines = (text or "").splitlines()

    # 1. Detectar tabla Markdown (| a | b |)
    table_lines = [ln.strip() for ln in lines if ln.strip().startswith("|") and ln.strip().endswith("|")]
    if len(table_lines) >= 3 and re.match(r"^\|[\s:\-|]+\|$", table_lines[1]):
        headers = [c.strip() for c in table_lines[0].strip("|").split("|")]
        rows: List[Dict[str, str]] = []
        for rln in table_lines[2:]:
            cells = [c.strip() for c in rln.strip("|").split("|")]
            if len(cells) >= len(headers):
                rows.append({headers[i]: cells[i] for i in range(len(headers))})
        inferred_title = title
        if not inferred_title:
            for ln in lines:
                if ln.lstrip().startswith("# "):
                    inferred_title = ln.lstrip("# ").strip()
                    break
        return _classify_and_build_table(headers, rows, title=inferred_title)

    # 2. Esquema jerárquico de encabezados y viñetas -> TREE
    root_title = title or "ESQUEMA MARKDOWN"
    branches: List[Dict[str, Any]] = []
    current_branch: Optional[Dict[str, Any]] = None

    for raw in lines:
        s = raw.strip()
        if not s:
            continue
        if s.startswith("# "):
            root_title = s[2:].strip()
        elif s.startswith("## ") or s.startswith("### "):
            b_title = s.lstrip("#").strip()
            current_branch = {"title": b_title, "leaves": []}
            branches.append(current_branch)
        elif re.match(r"^[-*+]\s+", s):
            item = re.sub(r"^[-*+]\s+", "", s).strip()
            if current_branch is None:
                current_branch = {"title": item, "leaves": []}
                branches.append(current_branch)
            else:
                current_branch["leaves"].append(item)

    if not branches:
        branches = [{"title": "Sección Principal", "leaves": [s[:36] for s in lines if s.strip()][:3]}]

    return "tree", {
        "title": title or root_title.upper(),
        "root": root_title,
        "branches": branches[:5],
    }
