"""
Sketion Input Adapter — Meeting Notes & Business Narratives -> Diagrama Automático (v13.0)
Convierte minutas de reunión, descripciones operativas o narrativas de negocio (ES/EN)
sin formato rígido en el arquetipo más útil:
  - Roles/Áreas ("Ventas: ...", "Legal: ...", "TI: ...") -> Topología Swimlane/Flujo con handoffs
  - Cronograma ("Semana 1-2: ...", "Q1: ...", "Fase 1: ...") -> Gantt
  - Experiencia/Cliente ("fricción", "onboarding", "touchpoint") -> Customer Journey
  - Decisiones ("si ...", "aprobado/rechazado", "if ...") -> Flowchart
  - Pasos narrativos generales -> Value Chain / Process
"""

import re
from typing import Any, Dict, List, Optional, Tuple


def _clean_sentence(s: str) -> str:
    s = re.sub(r"^\s*(?:[-*•]+|\d+[.)])\s*", "", s or "").strip()
    s = re.sub(r"\s+", " ", s)
    return s.strip(" .;")


def parse_meeting_notes(text: str, title: Optional[str] = None) -> Tuple[str, Dict[str, Any], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Analiza notas de reunión / narrativas de negocio en lenguaje natural.
    Retorna `(archetype, payload, nodes, edges)`:
      - Si `nodes` no está vacío, `adapters/__init__.py` renderiza como topología polimórfica.
      - Si `nodes` está vacío, renderiza con `VisualTypes27` o arquetipos v12.2 (`customer_journey`, `gantt`, `flowchart`, `value_chain`).
    """
    raw = (text or "").strip()
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]

    # Extraer título desde primera línea si empieza por # o "Reunión:" / "Meeting:" / "Acta:"
    inferred_title = title
    content_lines: List[str] = []
    for i, ln in enumerate(lines):
        if i == 0 and (ln.startswith("#") or re.match(r"^(?:reuni[oó]n|acta|minuta|meeting|proyecto|proceso|objetivo)\s*:", ln, flags=re.IGNORECASE)):
            if not inferred_title:
                inferred_title = re.sub(r"^#+\s*", "", ln).strip()
            continue
        content_lines.append(ln)
    if not content_lines:
        content_lines = lines

    full_low = raw.lower()

    # 1. Detectar cronograma / hitos temporales -> GANTT
    time_re = re.compile(
        r"^(?:[-*•]\s*)?(?:semana|sem|week|mes|month|fase|phase|sprint|q)\s*(\d+(?:\.\d+)?)(?:\s*[-–aA]\s*(\d+(?:\.\d+)?))?\s*[:\-–]\s*(.+)$",
        flags=re.IGNORECASE,
    )
    gantt_tasks: List[Dict[str, Any]] = []
    for ln in content_lines:
        m = time_re.match(ln)
        if m:
            s_val = max(0.0, float(m.group(1)) - 1.0)
            e_val = float(m.group(2)) if m.group(2) else (s_val + 1.0)
            gantt_tasks.append({
                "label": _clean_sentence(m.group(3))[:38],
                "start": s_val,
                "end": max(s_val + 0.6, e_val),
                "is_hero": False,
            })
    if len(gantt_tasks) >= 2:
        gantt_tasks[len(gantt_tasks) // 2]["is_hero"] = True
        return "gantt", {"title": (inferred_title or "PLAN DE PROYECTO (NOTAS)").upper(), "tasks": gantt_tasks[:8]}, [], []

    # 2. Detectar experiencia de cliente / viaje -> CUSTOMER JOURNEY
    if any(k in full_low for k in ("customer journey", "viaje del cliente", "fricción", "friccion", "touchpoint", "punto de contacto", "onboarding del cliente")):
        raw_steps = [_clean_sentence(ln) for ln in content_lines if _clean_sentence(ln)]
        if len(raw_steps) < 3:
            raw_steps = [_clean_sentence(p) for p in re.split(r"(?:\.\s+|->|=>)", raw) if _clean_sentence(p)]
        stages: List[Dict[str, Any]] = []
        for idx, st in enumerate(raw_steps[:6]):
            parts = st.split(":", 1)
            sname = parts[0].strip()[:22] if len(parts) == 2 else f"Etapa {idx + 1}"
            act = parts[1].strip() if len(parts) == 2 else st
            is_fric = any(w in act.lower() for w in ("fricción", "friccion", "lento", "demora", "error", "problema", "queja", "manual", "friction", "delay"))
            is_pos = any(w in act.lower() for w in ("rápido", "rapido", "feliz", "encanta", "recomienda", "éxito", "exito", "delight", "fast", "loyal"))
            emo = -1.0 if is_fric else (2.0 if is_pos else 1.0)
            stages.append({
                "name": sname,
                "channel": "Punto de Contacto",
                "action": act[:84],
                "emotion": emo,
                "emotion_label": "-1 Fricción" if emo < 0 else ("+2 Alto" if emo >= 2 else "+1 Positivo"),
                "is_hero": (idx == 1),
                "opportunity": "Automatizar y reducir espera" if is_fric else "Escalar experiencia clave",
            })
        if stages:
            return "customer_journey", {
                "title": (inferred_title or "MAPA DE EXPERIENCIA (MINUTA)").upper(),
                "persona": "Cliente / Usuario Clave",
                "stages": stages,
            }, [], []

    # 3. Detectar handoffs entre áreas / roles ("Ventas: ...", "Legal: ...", "Finanzas: ...") -> Grafo de roles conectados
    role_re = re.compile(r"^(?:[-*•]\s*|\d+[.)]\s*)?([A-Za-zÁÉÍÓÚÑáéíóúñ][A-Za-zÁÉÍÓÚÑáéíóúñ0-9 /&\-]{1,24})\s*:\s*(.+)$")
    role_steps: List[Tuple[str, str]] = []
    for ln in content_lines:
        m = role_re.match(ln)
        if m:
            rname = m.group(1).strip()
            raction = _clean_sentence(m.group(2))
            if raction:
                role_steps.append((rname, raction))

    if len(role_steps) >= 3:
        nodes: List[Dict[str, Any]] = []
        edges: List[Dict[str, Any]] = []
        hero_idx = len(role_steps) // 2
        for idx, (rname, raction) in enumerate(role_steps[:8]):
            nid = f"step_{idx}"
            low_r = f"{rname} {raction}".lower()
            if idx == 0 or any(k in low_r for k in ("cliente", "usuario", "comercial", "ventas", "sales", "customer")):
                shape, role = "actor", "actor"
            elif any(k in low_r for k in ("legal", "riesgo", "seguridad", "auditor", "compliance", "aprob")):
                shape, role = "security", "security"
            elif any(k in low_r for k in ("erp", "crm", "base", "datos", "factura", "pago", "banco", "contab", "db")):
                shape, role = "database", "database"
            elif any(k in low_r for k in ("doc", "contrato", "acta", "reporte", "informe", "propuesta")):
                shape, role = "document", "service"
            else:
                shape, role = "hexagon", "service"
            nodes.append({
                "id": nid,
                "label": rname[:26],
                "role": role,
                "shape": shape,
                "layer_index": min(3, idx // 2),
                "badge": "CORE HERO" if idx == hero_idx else f"PASO {idx + 1}",
                "description": raction[:44],
                "is_hero": (idx == hero_idx),
                "width": 236.0,
                "height": 114.0,
            })
            if idx > 0:
                edges.append({
                    "source": f"step_{idx - 1}",
                    "target": nid,
                    "label": "handoff",
                    "relation_type": "critical" if (idx == hero_idx or idx - 1 == hero_idx) else "sync",
                })
        return "notes_process_flow", {"title": (inferred_title or "FLUJO OPERATIVO DE REUNION").upper()}, nodes, edges

    # 4. Detectar decisiones condicionales -> FLOWCHART
    raw_items = [_clean_sentence(ln) for ln in content_lines if _clean_sentence(ln)]
    if len(raw_items) < 3:
        raw_items = [_clean_sentence(p) for p in re.split(r"(?:\.\s+|->|=>|\n)", raw) if _clean_sentence(p)]
    raw_items = raw_items[:7] or ["Inicio del Proceso", "Evaluación Clave", "Ejecución", "Cierre"]

    if any(k in full_low for k in ("si ", "decisión", "decision", "aprobad", "rechaz", "validar", "if ", "approve", "reject")):
        steps = [{"label": it[:36], "description": it[:56], "is_hero": (i == len(raw_items) // 2)} for i, it in enumerate(raw_items)]
        return "flowchart", {"title": (inferred_title or "FLUJO DE DECISION (NOTAS)").upper(), "steps": steps}, [], []

    # 5. Default ejecutivo limpio -> VALUE CHAIN
    stages = [
        {"label": it.split(":")[0][:28] if ":" in it else it[:28], "description": it[:54], "is_hero": (i == len(raw_items) // 2)}
        for i, it in enumerate(raw_items[:6])
    ]
    return "value_chain", {"title": (inferred_title or "CADENA DE VALOR (NOTAS)").upper(), "stages": stages}, [], []
