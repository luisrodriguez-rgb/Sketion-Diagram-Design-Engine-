"""
Sketion Visual Matrix Engine (v11.0 GA - 9 Canonical Visual Archetypes)
Implementa 9 Arquetipos Canónicos de Estructuración Visual:
1. MATRIZ: Cuadrantes 2x2, Lean Canvas, RICE Matrix, Eisenhower, SWOT/FODA.
2. BOARD: Tableros Kanban, Scrum, Sprint Planning, Pipeline de Ventas.
3. FLUJO: User Journey Maps, SOPs, Procesos paso a paso, Swimlanes operativos.
4. TIMELINE: Roadmaps de producto, Cronogramas de entrega, Diagramas Gantt.
5. RED: Arquitecturas Cloud, Malla de Microservicios, Sistemas RAG de IA, VPCs.
6. DASHBOARD: Cockpit de KPIs, Métricas Financieras, Panel de Control Operativo.
7. CEREBRO: Mind Maps radiales, Hub & Spoke centralizado, Mapas de Empatía.
8. ARBOL: Organigramas, Jerarquías descendentes, Taxonomías, Desglose WBS.
9. STORYBOARD: Marcos de presentación secuenciales tipo Slides / Pitch Deck.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Dict, Any, List, Optional, Union
import math

from visual_intelligence.visual_composition import VisualCompositionEngine, VisualEntitySpec
from visual_intelligence.semantic_shapes import SemanticShapeType
from semantic.retrieval import extract_prompt_entities
from render.excalidraw_builder import ExcalidrawScene, place, _wrap_text


class SpatialArchetype(Enum):
    """9 Arquetipos Canónicos de Estructuración Visual de Sketion."""
    MATRIZ = "matriz"
    BOARD = "board"
    FLUJO = "flujo"
    TIMELINE = "timeline"
    RED = "red"
    DASHBOARD = "dashboard"
    CEREBRO = "cerebro"
    ARBOL = "arbol"
    STORYBOARD = "storyboard"

    # ── Alias retrocompatibles en inglés y variantes ──
    MATRIX = "matriz"
    SWOT = "matriz"
    LEAN_CANVAS = "matriz"
    RICE = "matriz"
    EISENHOWER = "matriz"
    MATRIX_2X2 = "matriz"

    KANBAN = "board"
    SCRUM = "board"
    SALES_PIPELINE = "board"

    FLOW = "flujo"
    JOURNEY = "flujo"
    USER_JOURNEY = "flujo"
    SOP = "flujo"
    PIPELINE = "flujo"
    SWIMLANE = "flujo"

    ROADMAP = "timeline"
    GANTT = "timeline"
    CRONOGRAMA = "timeline"
    CHRONOLOGY = "timeline"

    NETWORK = "red"
    CLOUD = "red"
    MICROSERVICES = "red"
    RAG_SYSTEMS = "red"
    LAYERED = "red"
    MESH = "red"

    KPIS = "dashboard"
    METRICS = "dashboard"
    FINANCIAL_METRICS = "dashboard"
    OPERATIONS = "dashboard"

    MIND_MAP = "cerebro"
    MINDMAP = "cerebro"
    EMPATHY_MAP = "cerebro"
    RADIAL_HUB = "cerebro"
    HUB_SPOKE = "cerebro"
    BRAIN = "cerebro"

    TREE = "arbol"
    ORGANIGRAMA = "arbol"
    HIERARCHY = "arbol"
    TAXONOMY = "arbol"
    WBS = "arbol"

    SLIDES = "storyboard"
    PRESENTATION = "storyboard"
    NARRATIVE_BOARD = "storyboard"
    SPLIT_DUEL = "matriz"

    @classmethod
    def resolve(cls, value: Union[str, "SpatialArchetype"]) -> "SpatialArchetype":
        """Resuelve de forma robusta cualquier alias, string o enum al arquetipo canónico correspondiente."""
        if isinstance(value, SpatialArchetype):
            # Normalizar al canónico básico
            target = value.value.lower()
            for arch in [cls.MATRIZ, cls.BOARD, cls.FLUJO, cls.TIMELINE, cls.RED, cls.DASHBOARD, cls.CEREBRO, cls.ARBOL, cls.STORYBOARD]:
                if arch.value == target:
                    return arch
            return cls.RED

        if isinstance(value, str):
            clean = value.lower().strip().replace("-", "_").replace(" ", "_")
            # Búsqueda directa por clave o alias
            for arch in cls:
                if arch.name.lower() == clean or arch.value.lower() == clean:
                    return cls.resolve(arch)

            # Búsqueda semántica por keywords
            if any(k in clean for k in ["swot", "foda", "lean_canvas", "rice", "eisenhower", "matriz", "matrix", "cuadrante", "2x2", "duel", "vs"]):
                return cls.MATRIZ
            elif any(k in clean for k in ["kanban", "scrum", "board", "tablero", "backlog", "sprint", "ventas", "lead"]):
                return cls.BOARD
            elif any(k in clean for k in ["journey", "flujo", "flow", "sop", "swimlane", "paso", "cliente", "proceso", "pipeline"]):
                return cls.FLUJO
            elif any(k in clean for k in ["timeline", "roadmap", "gantt", "cronograma", "hito", "q1", "q2", "fase"]):
                return cls.TIMELINE
            elif any(k in clean for k in ["cloud", "microserv", "rag", "red", "network", "mesh", "vpc", "aws", "k8s", "layered"]):
                return cls.RED
            elif any(k in clean for k in ["dashboard", "kpi", "metrica", "cockpit", "rendimiento", "ingreso", "finanz"]):
                return cls.DASHBOARD
            elif any(k in clean for k in ["cerebro", "mind", "mapa_mental", "empatia", "radial", "hub", "spoke", "central"]):
                return cls.CEREBRO
            elif any(k in clean for k in ["arbol", "tree", "organigrama", "jerarqu", "taxonom", "wbs", "piram"]):
                return cls.ARBOL
            elif any(k in clean for k in ["storyboard", "slide", "present", "pitch", "deck", "marco", "narrativ"]):
                return cls.STORYBOARD

        return cls.RED


class VisualMatrixEngine:
    """Motor central de orquestación visual de los 9 Arquetipos Canónicos."""

    @staticmethod
    def _resolve_theme_dict(theme: Any = None) -> Dict[str, Any]:
        """Normaliza los tokens visuales del dialecto/audiencia o devuelve defaults editoriales."""
        if theme is None:
            return {
                "primary": "#2563EB",
                "secondary": "#64748B",
                "accent_hero": "#D93829",
                "container_bg": "#F8FAFC",
                "border_style": "solid",
                "kpi_enabled": False,
                "pulse_enabled": False,
                "kicker": "SKETION 11.0 CANONICAL ARCHETYPE",
            }
        return {
            "primary": getattr(theme, "primary_stroke", "#2563EB"),
            "secondary": getattr(theme, "secondary_stroke", "#64748B"),
            "accent_hero": getattr(theme, "accent_hero", "#D93829"),
            "container_bg": getattr(theme, "container_bg", "#F8FAFC"),
            "border_style": getattr(theme, "container_border_style", "solid"),
            "kpi_enabled": bool(getattr(theme, "kpi_enabled", False)),
            "pulse_enabled": bool(getattr(theme, "status_pulse_enabled", False)),
            "kicker": getattr(theme, "kicker_tag", "SKETION 11.0 CANONICAL ARCHETYPE"),
        }

    @staticmethod
    def _extract_layers_from_payload(payload: Dict[str, Any]) -> Optional[List[Dict[str, Any]]]:
        """Extrae capas reales desde payload['layers'], ['entities'], ['nodes'] o ['prompt']."""
        if not payload:
            return None
        if isinstance(payload.get("layers"), list) and payload["layers"]:
            return payload["layers"]
        if isinstance(payload.get("entities"), list) and payload["entities"]:
            return [{"name": "1. COMPONENTES DEL SISTEMA", "entities": payload["entities"]}]
        if isinstance(payload.get("nodes"), list) and payload["nodes"]:
            return [{"name": "1. NODOS DE ARQUITECTURA", "entities": payload["nodes"]}]
        prompt = payload.get("prompt")
        title = payload.get("title", "")
        raw_txt = prompt if (isinstance(prompt, str) and len(prompt.strip()) > 12) else (title if isinstance(title, str) and len(title.strip()) > 25 else "")
        if raw_txt:
            ents = extract_prompt_entities(raw_txt, max_entities=16)
            if len(ents) >= 2:
                ingress = [e for e in ents if e["role"] in ("actor", "security")]
                core = [e for e in ents if e["role"] == "service"]
                data = [e for e in ents if e["role"] in ("database", "stream")]
                layers = []
                if ingress:
                    layers.append({"name": "1. CANALES, ACTORES & PERÍMETRO", "entities": ingress})
                if core:
                    layers.append({"name": "2. NÚCLEO DE SERVICIOS & ORQUESTACIÓN", "entities": core})
                if data:
                    layers.append({"name": "3. PERSISTENCIA, EVENTOS & ANALÍTICA", "entities": data})
                if len(layers) == 1 and len(ents) >= 4:
                    mid = len(ents) // 2
                    layers = [
                        {"name": "1. INGESTA & PROCESO PRINCIPAL", "entities": ents[:mid]},
                        {"name": "2. SERVICIOS & SALIDAS", "entities": ents[mid:]},
                    ]
                if layers:
                    return layers
        return None

    @classmethod
    def render_archetype(cls, scene: ExcalidrawScene,
                          archetype: Union[str, SpatialArchetype],
                          title: str,
                          payload: Dict[str, Any],
                          fx: float, fy: float,
                          target_w: float = 1600.0,
                          target_h: float = 850.0,
                          theme: Any = None) -> str:
        """Renderiza cualquier contenido dentro de uno de los 9 arquetipos canónicos."""
        arch = SpatialArchetype.resolve(archetype)
        td = cls._resolve_theme_dict(theme)
        fid = scene.add_frame(title, fx, fy, target_w, target_h)

        # Encabezado editorial adaptado a audiencia/dialecto
        kicker_txt = f"SKETION 11.0 · {arch.value.upper()} · {td['kicker']}"
        scene.add_text(fx + 50.0, fy + 30.0, kicker_txt, font_size=11, font_family=2, color=td["primary"], frame_id=fid)
        scene.add_text(fx + 50.0, fy + 50.0, title.upper(), font_size=20, font_family=2, color="#0F172A", frame_id=fid)
        if td["kpi_enabled"] or td["pulse_enabled"]:
            badge_lbl = "LIVE SLA MONITORING" if td["pulse_enabled"] else "EXECUTIVE KPI VIEW"
            scene.add_badge(fx + target_w - 235.0, fy + 38.0, badge_lbl, text_color=td["primary"], bg=td["container_bg"], frame_id=fid)
        scene.add_line(fx + 50.0, fy + 80.0, fx + target_w - 50.0, fy + 80.0, stroke=td["secondary"], stroke_w=1.2, dashed=(td["border_style"] == "dashed"), frame_id=fid)

        if arch == SpatialArchetype.MATRIZ:
            cls._render_matriz(scene, fid, fx, fy, target_w, target_h, payload, td)
        elif arch == SpatialArchetype.BOARD:
            cls._render_board(scene, fid, fx, fy, target_w, target_h, payload, td)
        elif arch == SpatialArchetype.FLUJO:
            cls._render_flujo(scene, fid, fx, fy, target_w, target_h, payload, td)
        elif arch == SpatialArchetype.TIMELINE:
            cls._render_timeline(scene, fid, fx, fy, target_w, target_h, payload, td)
        elif arch == SpatialArchetype.RED:
            cls._render_red(scene, fid, fx, fy, target_w, target_h, payload, td)
        elif arch == SpatialArchetype.DASHBOARD:
            cls._render_dashboard(scene, fid, fx, fy, target_w, target_h, payload, td)
        elif arch == SpatialArchetype.CEREBRO:
            cls._render_cerebro(scene, fid, fx, fy, target_w, target_h, payload, td)
        elif arch == SpatialArchetype.ARBOL:
            cls._render_arbol(scene, fid, fx, fy, target_w, target_h, payload, td)
        elif arch == SpatialArchetype.STORYBOARD:
            cls._render_storyboard(scene, fid, fx, fy, target_w, target_h, payload, td)

        scene.auto_fit_frame(fid, padding=45.0)
        return fid

    # ═════════════════════════════════════════════════════════════════════════
    # 1. MATRIZ (SWOT, Lean Canvas, RICE, Eisenhower, 2x2)
    # ═════════════════════════════════════════════════════════════════════════
    @classmethod
    def _render_matriz(cls, scene: ExcalidrawScene, fid: str, fx: float, fy: float, w: float, h: float, payload: Dict[str, Any], td: Optional[Dict[str, Any]] = None):
        td = td or cls._resolve_theme_dict(None)
        padding_x = 50.0
        usable_w = w - (padding_x * 2.0)
        start_y = fy + 105.0

        # Detectar si es Split Duel (Antes vs Después)
        if "left" in payload and "right" in payload:
            left = payload["left"]
            right = payload["right"]
            duel_h = 340.0
            scene.add_split_duel(
                fx + padding_x, start_y, usable_w, duel_h,
                left_title=left.get("title", "Legacy Architecture"), left_items=left.get("items", []),
                right_title=right.get("title", "Target Architecture"), right_items=right.get("items", []),
                left_label=left.get("label", "ANTES (LEGACY)"), right_label=right.get("label", "DESPUÉS (TARGET HERO)"),
                frame_id=fid
            )
            return

        # Detectar si es Lean Canvas (9 bloques en 5 columnas)
        variant = payload.get("variant", "").lower()
        if "lean" in variant or "canvas" in variant or len(payload.get("blocks", [])) >= 7:
            cls._render_lean_canvas(scene, fid, fx + padding_x, start_y, usable_w, payload)
            return

        # Matriz 2x2 por defecto (SWOT, RICE, Eisenhower, Priorización)
        quad_w = (usable_w - 24.0) * 0.5
        quad_h = 310.0

        if "quadrants" in payload:
            quads = payload["quadrants"]
        else:
            ext_layers = cls._extract_layers_from_payload(payload)
            if ext_layers:
                all_ents = [e for l in ext_layers for e in l.get("entities", [])]
                pal = [
                    ("#F0FDF4", td["primary"], "CORE / ALTO VALOR"),
                    ("#EFF6FF", td["primary"], "ARQUITECTURA / FLUJO"),
                    ("#FFFBEB", "#B45309", "INTEGRACIÓN / DATOS"),
                    ("#FEF2F2", td["accent_hero"], "SEGURIDAD / CRÍTICO"),
                ]
                quads = []
                n_layers = len(ext_layers)
                use_balanced_split = (n_layers == 1 and len(all_ents) > 0)
                if use_balanced_split:
                    k, rem = divmod(len(all_ents), 4)
                    chunks = []
                    pos = 0
                    for q_idx in range(4):
                        sz = k + (1 if q_idx < rem else 0)
                        chunks.append(all_ents[pos:pos + sz])
                        pos += sz
                for qi in range(4):
                    qbg, qstr, qbadge = pal[qi]
                    if use_balanced_split:
                        chunk = chunks[qi]
                        q_items = [str(e.get("label", e)) if isinstance(e, dict) else str(e) for e in chunk] or [f"Sin elementos en bloque {qi+1}"]
                        q_title = f"Eje {qi+1}"
                    elif qi < n_layers:
                        layer_src = ext_layers[qi]
                        q_items = [str(e.get("label", e)) if isinstance(e, dict) else str(e) for e in layer_src.get("entities", [])[:4]]
                        q_title = layer_src.get("name", f"Dimensión {qi+1}")
                    else:
                        overflow = [e for l in ext_layers for e in l.get("entities", [])[4:]]
                        sub = overflow[qi - n_layers::max(1, 4 - n_layers)]
                        q_items = [str(e.get("label", e)) if isinstance(e, dict) else str(e) for e in sub] or [f"Dimensión complementaria {qi+1}"]
                        q_title = f"Eje Complementario {qi+1}"
                    quads.append({"title": q_title, "badge": qbadge, "items": q_items, "bg": qbg, "stroke": qstr})
            else:
                quads = [
                    {"title": "1. FORTALEZAS / VALOR ALTO", "badge": "ALTO IMPACTO", "items": ["Liderazgo en tecnología core", "Patentes y moat defensivo", "Bajo costo de adquisición"], "bg": "#F0FDF4", "stroke": "#16A34A"},
                    {"title": "2. OPORTUNIDADES / ESCALA", "badge": "CRECIMIENTO", "items": ["Expansión a nuevos mercados", "Integraciones con partners Tier-1", "Monetización de API Enterprise"], "bg": "#EFF6FF", "stroke": "#2563EB"},
                    {"title": "3. DEBILIDADES / RIESGOS", "badge": "ATENCIÓN", "items": ["Deuda técnica en módulo legacy", "Dependencia de pocos clientes grandes", "Ciclos de venta prolongados"], "bg": "#FFFBEB", "stroke": "#D97706"},
                    {"title": "4. AMENAZAS / URGENTE", "badge": "CRÍTICO", "items": ["Presión de competidores low-cost", "Nuevas regulaciones de datos", "Obsolescencia tecnológica"], "bg": "#FEF2F2", "stroke": "#DC2626"}
                ]

        positions = [
            (fx + padding_x, start_y),
            (fx + padding_x + quad_w + 24.0, start_y),
            (fx + padding_x, start_y + quad_h + 20.0),
            (fx + padding_x + quad_w + 24.0, start_y + quad_h + 20.0)
        ]

        for i, q in enumerate(quads[:4]):
            qx, qy = positions[i]
            qbg = q.get("bg", "#F8FAFC")
            qstr = q.get("stroke", "#0F172A")
            qtit = q.get("title", f"Cuadrante {i+1}")
            qbadge = q.get("badge", f"Q{i+1}")
            qitems = q.get("items", [])

            # Contenedor del cuadrante
            scene.add_rect(qx, qy, quad_w, quad_h, bg=qbg, stroke=qstr, stroke_w=1.5, roundness_type=3, frame_id=fid)
            # Badge de cuadrante
            scene.add_rect(qx + 16.0, qy + 16.0, len(qbadge) * 7.5 + 20.0, 22.0, bg="#FFFFFF", stroke=qstr, stroke_w=1.0, roundness_type=3, frame_id=fid)
            scene.add_text(qx + 22.0, qy + 20.0, qbadge, font_size=9, font_family=3, color=qstr, frame_id=fid)
            # Título
            scene.add_text(qx + 16.0, qy + 48.0, qtit, font_size=13, font_family=2, color="#0F172A", frame_id=fid)
            scene.add_line(qx + 16.0, qy + 72.0, qx + quad_w - 16.0, qy + 72.0, stroke=qstr, stroke_w=1.0, dashed=True, frame_id=fid)

            # Tarjetas de elementos dentro del cuadrante
            item_y = qy + 84.0
            for it in qitems[:4]:
                scene.add_rect(qx + 16.0, item_y, quad_w - 32.0, 48.0, bg="#FFFFFF", stroke="#CBD5E1", stroke_w=1.0, roundness_type=3, frame_id=fid)
                scene.add_text(qx + 28.0, item_y + 16.0, it[:48], font_size=11, font_family=2, color="#334155", frame_id=fid)
                item_y += 56.0

        # Ejes cruzados cartesianos
        center_x = fx + padding_x + quad_w + 12.0
        center_y = start_y + quad_h + 10.0
        scene.add_line(center_x, start_y, center_x, start_y + (quad_h * 2) + 20.0, stroke="#94A3B8", stroke_w=1.5, frame_id=fid)
        scene.add_line(fx + padding_x, center_y, fx + padding_x + usable_w, center_y, stroke="#94A3B8", stroke_w=1.5, frame_id=fid)

        scene.add_legend_footer(fx + padding_x, start_y + (quad_h * 2) + 40.0, usable_w, swatches=[
            {"label": "Cuadrantes de Alto Valor / Prioridad", "bg": "#F0FDF4", "stroke": "#16A34A"},
            {"label": "Cuadrantes de Atención y Riesgo", "bg": "#FEF2F2", "stroke": "#DC2626"}
        ], note="Matriz 2x2: Estructuración ortogonal de priorización y análisis estratégico.", frame_id=fid)

    @classmethod
    def _render_lean_canvas(cls, scene: ExcalidrawScene, fid: str, fx: float, fy: float, w: float, payload: Dict[str, Any]):
        """Renderiza un Lean Canvas formal de 9 bloques."""
        col_w = (w - 32.0) / 5.0
        top_h = 420.0
        bot_h = 160.0

        blocks = payload.get("blocks", [
            {"col": 0, "row": 0, "span_r": 2, "title": "1. PROBLEMA", "sub": "3 principales problemas", "items": ["Fricción en reservas", "No-shows del 25%", "Falta de visibilidad"]},
            {"col": 1, "row": 0, "span_r": 1, "title": "4. SOLUCIÓN", "sub": "Top 3 features", "items": ["Plano 2D en tiempo real", "Recordatorios WhatsApp", "Depósito anti-no-show"]},
            {"col": 1, "row": 1, "span_r": 1, "title": "8. MÉTRICAS CLAVE", "sub": "KPIs principales", "items": ["Tasa de ocupación >85%", "Reducción No-Show a <5%", "NPS > 70"]},
            {"col": 2, "row": 0, "span_r": 2, "title": "3. PROPUESTA DE VALOR", "sub": "Mensaje claro y único", "items": ["Reserva visual de mesas exactas sin esperas ni llamadas", "Control operativo total en sala para el restaurante"]},
            {"col": 3, "row": 0, "span_r": 1, "title": "9. VENTAJA INJUSTA", "sub": "Difícil de copiar", "items": ["Algoritmo de optimización de mesas", "Red de 500+ restaurantes"]},
            {"col": 3, "row": 1, "span_r": 1, "title": "5. CANALES", "sub": "Ruta hacia clientes", "items": ["Instagram / TikTok Ads", "Buscadores locales Google", "Integración con KDS"]},
            {"col": 4, "row": 0, "span_r": 2, "title": "2. SEGMENTOS DE CLIENTES", "sub": "Público objetivo", "items": ["Comensales gastronómicos frecuentes", "Restaurantes de alta demanda", "Grupos y eventos corporativos"]}
        ])

        for b in blocks:
            bx = fx + b["col"] * (col_w + 8.0)
            by = fy if b["row"] == 0 else (fy + (top_h * 0.5) + 4.0)
            bh = top_h if b.get("span_r", 1) == 2 else ((top_h * 0.5) - 4.0)
            is_hero = (b["col"] == 2)

            scene.add_rect(bx, by, col_w, bh, bg="#FFF5F2" if is_hero else "#FFFFFF", stroke="#D93829" if is_hero else "#0F172A", stroke_w=1.8 if is_hero else 1.2, roundness_type=3, frame_id=fid)
            scene.add_text(bx + 12.0, by + 12.0, b["title"], font_size=10, font_family=3, color="#D93829" if is_hero else "#0F172A", frame_id=fid)
            scene.add_text(bx + 12.0, by + 28.0, b.get("sub", ""), font_size=8, font_family=2, color="#64748B", frame_id=fid)

            iy = by + 48.0
            for item in b.get("items", [])[:4]:
                scene.add_rect(bx + 8.0, iy, col_w - 16.0, 36.0, bg="#F8FAFC" if not is_hero else "#FFFFFF", stroke="#CBD5E1", stroke_w=1.0, roundness_type=3, frame_id=fid)
                scene.add_text(bx + 14.0, iy + 10.0, item[:32], font_size=9, font_family=2, color="#334155", frame_id=fid)
                iy += 42.0

        # Bloques inferiores: Costos y Fuentes de Ingresos
        half_w = (w - 8.0) * 0.5
        bot_y = fy + top_h + 12.0
        scene.add_rect(fx, bot_y, half_w, bot_h, bg="#F8FAFC", stroke="#0F172A", stroke_w=1.2, roundness_type=3, frame_id=fid)
        scene.add_text(fx + 16.0, bot_y + 14.0, "7. ESTRUCTURA DE COSTOS", font_size=11, font_family=3, color="#0F172A", frame_id=fid)
        scene.add_text(fx + 16.0, bot_y + 40.0, "• Infraestructura Cloud (Firestore, Cloud Functions)\n• Notificaciones WhatsApp Business API\n• Equipo de Ingeniería y Soporte 24/7", font_size=10, font_family=2, color="#475569", frame_id=fid)

        scene.add_rect(fx + half_w + 8.0, bot_y, half_w, bot_h, bg="#F0FDF4", stroke="#16A34A", stroke_w=1.5, roundness_type=3, frame_id=fid)
        scene.add_text(fx + half_w + 24.0, bot_y + 14.0, "6. FUENTES DE INGRESOS", font_size=11, font_family=3, color="#16A34A", frame_id=fid)
        scene.add_text(fx + half_w + 24.0, bot_y + 40.0, "• Suscripción mensual SaaS por local ($49 - $149/mes)\n• Comisión del 1.5% por reserva confirmada con pago\n• Add-on de analítica predictiva y fidelización VIP", font_size=10, font_family=2, color="#166534", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # 2. BOARD (Kanban, Scrum, Pipeline de Ventas)
    # ═════════════════════════════════════════════════════════════════════════
    @classmethod
    def _render_board(cls, scene: ExcalidrawScene, fid: str, fx: float, fy: float, w: float, h: float, payload: Dict[str, Any], td: Optional[Dict[str, Any]] = None):
        td = td or cls._resolve_theme_dict(None)
        padding_x = 50.0
        usable_w = w - (padding_x * 2.0)
        start_y = fy + 105.0

        columns = payload.get("columns", [
            {"title": "BACKLOG / TO DO", "badge": "5", "wip": "WIP: 10", "cards": [
                {"title": "Módulo de Facturación Electrónica", "sub": "Integración con DIAN / SAT", "tag": "BACKEND", "priority": "ALTA"},
                {"title": "Autenticación Biométrica FaceID", "sub": "Soporte en PWA iOS/Android", "tag": "SECURITY", "priority": "MEDIA"},
                {"title": "Exportación de Reportes a Excel/CSV", "sub": "Generación asíncrona en Worker", "tag": "REPORTS", "priority": "BAJA"}
            ]},
            {"title": "EN PROGRESO", "badge": "3", "wip": "WIP: 4", "is_hero": True, "cards": [
                {"title": "Sincronización en Tiempo Real", "sub": "Caché distribuida con Redis Streams", "tag": "CORE ENGINE", "priority": "CRÍTICA", "is_hero": True},
                {"title": "Rediseño de Checkout en 1-Click", "sub": "Pruebas A/B en pasarela de pago", "tag": "UX/UI", "priority": "ALTA"}
            ]},
            {"title": "CODE REVIEW / QA", "badge": "2", "wip": "WIP: 3", "cards": [
                {"title": "Pruebas de Carga 50k QPS", "sub": "Tests con k6 y Distributed Locust", "tag": "DEVOPS", "priority": "ALTA"},
                {"title": "Auditoría de Seguridad OWASP", "sub": "Escaneo SAST/DAST y Secretos", "tag": "SECURITY", "priority": "ALTA"}
            ]},
            {"title": "DESPLEGADO / DONE", "badge": "8", "wip": "LISTO", "cards": [
                {"title": "Migración a Clúster K8s EKS", "sub": "Zero-Downtime y HPA habilitado", "tag": "INFRA", "priority": "COMPLETADA"},
                {"title": "API Gateway con Rate Limiting", "sub": "Políticas Token Bucket en Envoy", "tag": "NETWORKING", "priority": "COMPLETADA"}
            ]}
        ])

        col_cnt = len(columns)
        gap = 16.0
        col_w = (usable_w - (col_cnt - 1) * gap) / col_cnt
        col_h = 620.0

        for i, col in enumerate(columns):
            cx = fx + padding_x + i * (col_w + gap)
            is_hero = col.get("is_hero", False)
            cbg = "#FFF5F2" if is_hero else "#F8FAFC"
            cstr = "#D93829" if is_hero else "#0F172A"

            # Columna contenedor
            scene.add_rect(cx, start_y, col_w, col_h, bg=cbg, stroke=cstr, stroke_w=1.8 if is_hero else 1.2, roundness_type=3, frame_id=fid)

            # Cabecera de Columna
            scene.add_rect(cx + 10.0, start_y + 10.0, col_w - 20.0, 36.0, bg="#FFFFFF", stroke=cstr, stroke_w=1.0, roundness_type=3, frame_id=fid)
            scene.add_text(cx + 18.0, start_y + 20.0, col["title"], font_size=10, font_family=3, color=cstr, frame_id=fid)

            # Badge contador
            badge_txt = col.get("badge", "0")
            scene.add_rect(cx + col_w - 46.0, start_y + 16.0, 24.0, 24.0, bg=cstr, stroke=cstr, stroke_w=1.0, roundness_type=3, frame_id=fid)
            scene.add_text(cx + col_w - 38.0, start_y + 21.0, badge_txt, font_size=10, font_family=3, color="#FFFFFF", frame_id=fid)

            # Tarjetas de Tareas
            card_y = start_y + 58.0
            for card in col.get("cards", []):
                card_hero = card.get("is_hero", False)
                scene.add_rect(cx + 10.0, card_y, col_w - 20.0, 110.0, bg="#FFFFFF", stroke="#D93829" if card_hero else "#CBD5E1", stroke_w=1.5 if card_hero else 1.0, roundness_type=3, frame_id=fid)

                # Tag de categoría
                tag = card.get("tag", "TASK")
                scene.add_text(cx + 20.0, card_y + 12.0, f"[ {tag} ]", font_size=8, font_family=3, color="#2563EB" if not card_hero else "#D93829", frame_id=fid)

                # Título de tarjeta
                scene.add_text(cx + 20.0, card_y + 28.0, card["title"][:28], font_size=11, font_family=2, color="#0F172A", frame_id=fid)
                scene.add_text(cx + 20.0, card_y + 48.0, card.get("sub", "")[:32], font_size=9, font_family=1, color="#64748B", frame_id=fid)

                # Badge de prioridad
                prio = card.get("priority", "MEDIA")
                prio_bg = "#FEE2E2" if prio in ["ALTA", "CRÍTICA"] else "#F1F5F9"
                prio_col = "#DC2626" if prio in ["ALTA", "CRÍTICA"] else "#475569"
                scene.add_rect(cx + 20.0, card_y + 76.0, len(prio) * 6.5 + 14.0, 20.0, bg=prio_bg, stroke=prio_bg, stroke_w=1.0, roundness_type=3, frame_id=fid)
                scene.add_text(cx + 26.0, card_y + 80.0, prio, font_size=8, font_family=3, color=prio_col, frame_id=fid)

                card_y += 122.0

        scene.add_legend_footer(fx + padding_x, start_y + col_h + 15.0, usable_w, swatches=[
            {"label": "Columna Activa / En Ejecución Hero", "bg": "#FFF5F2", "stroke": "#D93829"},
            {"label": "Límites WIP y Control de Cuellos de Botella", "bg": "#EFF6FF", "stroke": "#2563EB"}
        ], note="Tablero Kanban / Scrum: Gestión visual del flujo de trabajo con límites de trabajo en curso (WIP).", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # 3. FLUJO (User Journey, SOP, Procesos paso a paso, Swimlanes)
    # ═════════════════════════════════════════════════════════════════════════
    @classmethod
    def _render_flujo(cls, scene: ExcalidrawScene, fid: str, fx: float, fy: float, w: float, h: float, payload: Dict[str, Any], td: Optional[Dict[str, Any]] = None):
        td = td or cls._resolve_theme_dict(None)
        padding_x = 50.0
        usable_w = w - (padding_x * 2.0)
        start_y = fy + 105.0

        if "lanes" in payload:
            lanes = payload["lanes"]
        elif "steps" in payload and isinstance(payload["steps"], list) and payload["steps"]:
            raw_steps = payload["steps"]
            norm_steps = []
            for idx, st in enumerate(raw_steps):
                if isinstance(st, dict):
                    lbl = st.get("label") or st.get("step") or f"Paso {idx+1}"
                    desc = st.get("description") or st.get("desc") or st.get("role", "Proceso")
                    is_h = bool(st.get("is_hero", False))
                else:
                    lbl = str(st)
                    desc = "Etapa del flujo"
                    is_h = (idx == len(raw_steps) // 2)
                norm_steps.append({"step": f"{idx+1:02d}. {lbl}", "desc": desc, "is_hero": is_h})
            lanes = [{"role": "1. FLUJO OPERATIVO PRINCIPAL", "bg": td["container_bg"], "is_hero": True, "steps": norm_steps}]
        else:
            ext_layers = cls._extract_layers_from_payload(payload)
            if ext_layers:
                lanes = []
                for li, l in enumerate(ext_layers):
                    l_steps = []
                    for si, ent in enumerate(l.get("entities", [])):
                        if isinstance(ent, dict):
                            lbl = ent.get("label") or f"Paso {si+1}"
                            desc = ent.get("description") or ent.get("role", "")
                            is_h = bool(ent.get("is_hero", False))
                        else:
                            lbl = str(ent)
                            desc = ""
                            is_h = False
                        l_steps.append({"step": f"{si+1:02d}. {lbl}", "desc": desc, "is_hero": is_h})
                    if l_steps:
                        lanes.append({"role": l.get("name", f"CARRIL {li+1}"), "bg": td["container_bg"], "is_hero": any(s.get("is_hero") for s in l_steps), "steps": l_steps})
            else:
                lanes = [
                    {"role": "1. CLIENTE / COMENSAL", "bg": "#F8FAFC", "steps": [
                        {"step": "01. Descubrimiento", "desc": "Carta digital e imágenes 3D"},
                        {"step": "02. Selección Turno", "desc": "Disponibilidad en vivo"},
                        {"step": "03. Elección Mesa", "desc": "Ubicación en plano 2D"},
                        {"step": "04. Pago / Depósito", "desc": "Garantía anti-no-show"},
                        {"step": "05. Recepción Sala", "desc": "Check-in con código QR"}
                    ]},
                    {"role": "2. FRONTEND & API GATEWAY", "bg": "#FFFFFF", "steps": [
                        {"step": "01. SSR React / Vite", "desc": "Carga inicial < 800ms"},
                        {"step": "02. Query Disponibilidad", "desc": "Lectura en réplica Redis"},
                        {"step": "03. Lock Temporal Mesa", "desc": "Bloqueo de 5 min en Redis"},
                        {"step": "04. Tokenización Pasarela", "desc": "Stripe / Wompi Webhooks"},
                        {"step": "05. Emisión de Voucher", "desc": "Generación de JWT único"}
                    ]},
                    {"role": "3. BACKEND & BASE DE DATOS", "bg": "#EFF6FF", "is_hero": True, "steps": [
                        {"step": "01. Evento UserVisits", "desc": "Ingesta Kafka Analytics"},
                        {"step": "02. Motor de Turnos", "desc": "Optimización de aforo"},
                        {"step": "03. Saga Orchestrator", "desc": "Transacción distribuida", "is_hero": True},
                        {"step": "04. Escritura ACID", "desc": "PostgreSQL Aurora Multi-AZ"},
                        {"step": "05. Notificación KDS", "desc": "Alerta a pantalla de cocina"}
                    ]}
                ]

        lane_cnt = len(lanes)
        gap = 20.0
        cur_ly = start_y

        for l_idx, lane in enumerate(lanes):
            is_hero = lane.get("is_hero", False)
            lbg = td["container_bg"] if not is_hero else "#FFF5F2"
            lstr = td["accent_hero"] if is_hero else td["primary"]
            steps = lane.get("steps", [])
            s_cnt = max(1, len(steps))
            s_gap = 18.0
            sw = (usable_w - 40.0 - (s_cnt - 1) * s_gap) / s_cnt

            # Precalcular altura dinámica según longitud de títulos/descripciones wrapped
            max_card_h = 105.0
            for st in steps:
                t_lines = max(1, int(len(str(st.get("step", ""))) * 6.0 / max(80.0, sw - 24.0)) + 1)
                d_lines = max(1, int(len(str(st.get("desc", ""))) * 5.4 / max(80.0, sw - 24.0)) + 1)
                max_card_h = max(max_card_h, 48.0 + t_lines * 14.0 + d_lines * 13.0)

            lane_h = max(175.0, max_card_h + 62.0)

            scene.add_rect(fx + padding_x, cur_ly, usable_w, lane_h, bg=lbg, stroke=lstr, stroke_w=1.8 if is_hero else 1.2, stroke_style=td["border_style"], roundness_type=3, frame_id=fid)
            scene.add_text(fx + padding_x + 16.0, cur_ly + 14.0, lane["role"], font_size=10, font_family=3, color=lstr, frame_id=fid)

            sy = cur_ly + 42.0
            for s_idx, st in enumerate(steps):
                sx = fx + padding_x + 20.0 + s_idx * (sw + s_gap)
                step_hero = st.get("is_hero", False)
                scene.add_compact_node(
                    sx, sy, sw, max_card_h,
                    title=st["step"],
                    sublabel=st.get("desc", ""),
                    stroke=td["accent_hero"] if step_hero else "#CBD5E1",
                    bg="#FFFFFF",
                    frame_id=fid,
                )

                if s_idx < s_cnt - 1:
                    scene.add_arrow(sx + sw, sy + max_card_h * 0.5, sx + sw + s_gap, sy + max_card_h * 0.5, stroke=td["primary"] if not step_hero else td["accent_hero"], stroke_w=1.5, frame_id=fid)

            if l_idx < lane_cnt - 1:
                mid_x = fx + padding_x + usable_w * 0.5
                scene.add_arrow(mid_x, cur_ly + lane_h, mid_x, cur_ly + lane_h + gap, stroke=td["primary"], stroke_w=1.5, dashed=True, frame_id=fid)

            cur_ly += lane_h + gap

        scene.add_legend_footer(fx + padding_x, cur_ly + 10.0, usable_w, swatches=[
            {"label": "Flujo Horizontal Paso a Paso", "bg": td["container_bg"], "stroke": td["primary"], "is_arrow": True},
            {"label": "Sincronización Vertical entre Roles / Capas", "bg": "#FFF5F2", "stroke": td["accent_hero"], "is_arrow": True, "dashed": True}
        ], note="User Journey / Swimlanes: Trazabilidad horizontal con interacciones cruzadas entre actores del sistema.", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # 4. TIMELINE (Roadmaps, Cronogramas, Gantt, Milestones)
    # ═════════════════════════════════════════════════════════════════════════
    @classmethod
    def _render_timeline(cls, scene: ExcalidrawScene, fid: str, fx: float, fy: float, w: float, h: float, payload: Dict[str, Any], td: Optional[Dict[str, Any]] = None):
        td = td or cls._resolve_theme_dict(None)
        padding_x = 50.0
        usable_w = w - (padding_x * 2.0)
        spine_y = fy + 380.0

        # Espina central horizontal
        scene.add_line(fx + padding_x, spine_y, fx + padding_x + usable_w, spine_y, stroke="#0F172A", stroke_w=3.0, frame_id=fid)

        raw_ms = payload.get("milestones") or payload.get("events") or payload.get("steps")
        milestones: List[Dict[str, Any]] = []
        if raw_ms:
            for idx_m, item in enumerate(raw_ms[:6]):
                if isinstance(item, dict):
                    phase = str(item.get("phase") or item.get("date") or item.get("quarter") or f"FASE {idx_m+1}")
                    m_title = str(item.get("title") or item.get("label") or item.get("name") or f"Hito {idx_m+1}")
                    badge = str(item.get("badge") or item.get("status") or ("CORE" if item.get("is_hero") else f"M{idx_m+1}"))
                    raw_items = item.get("items") or item.get("deliverables") or ([item["description"]] if item.get("description") else [])
                    milestones.append({
                        "phase": phase,
                        "title": m_title,
                        "badge": badge,
                        "items": [str(x) for x in raw_items[:3]],
                        "is_hero": bool(item.get("is_hero", idx_m == len(raw_ms[:6]) // 2)),
                    })
                else:
                    milestones.append({
                        "phase": f"FASE {idx_m+1}",
                        "title": str(item),
                        "badge": f"STEP {idx_m+1}",
                        "items": ["Ejecución y verificación"],
                        "is_hero": idx_m == len(raw_ms[:6]) // 2,
                    })
        else:
            ext_layers = cls._extract_layers_from_payload(payload)
            if ext_layers:
                all_ents = [e for l in ext_layers for e in l.get("entities", [])][:6]
                for idx_m, ent in enumerate(all_ents):
                    lbl = str(ent.get("label", f"Hito {idx_m+1}")) if isinstance(ent, dict) else str(ent)
                    desc = str(ent.get("description", "")) if isinstance(ent, dict) else ""
                    role = str(ent.get("role", "STEP")) if isinstance(ent, dict) else "STEP"
                    milestones.append({
                        "phase": f"FASE {idx_m+1}",
                        "title": lbl,
                        "badge": role.upper()[:14],
                        "items": [desc] if desc else ["Hito del flujo"],
                        "is_hero": bool(ent.get("is_hero", False)) if isinstance(ent, dict) else (idx_m == len(all_ents) // 2),
                    })
            if not milestones:
                milestones = [
                    {"phase": "Q1 2026", "title": "MVP & ARQUITECTURA CORE", "status": "COMPLETADO", "badge": "RELEASE v1.0", "items": ["Clúster K8s y API Gateway", "Base de datos Aurora PostgreSQL", "Autenticación JWT / OIDC"], "is_hero": False},
                    {"phase": "Q2 2026", "title": "MOTOR SAGA & RESILIENCIA", "status": "EN CURSO", "badge": "RELEASE v1.5", "items": ["Transacciones distribuidas", "Caché Redis y circuit breakers", "Pipeline CI/CD Canary"], "is_hero": True},
                    {"phase": "Q3 2026", "title": "IA GENERATIVA & RAG", "status": "PLANIFICADO", "badge": "RELEASE v2.0", "items": ["Búsqueda vectorial con Milvus", "Model Serving con vLLM", "Guardrails de seguridad"], "is_hero": False},
                    {"phase": "Q4 2026", "title": "ESCALA GLOBAL & MULTI-REGIÓN", "status": "FUTURO", "badge": "RELEASE v3.0", "items": ["Despliegue Multi-Región Activo-Activo", "Malla de datos Data Mesh", "Certificación SOC2 Tipo II"], "is_hero": False},
                ]

        m_cnt = len(milestones)
        col_w = (usable_w - (m_cnt - 1) * 24.0) / m_cnt

        for i, m in enumerate(milestones):
            mx = fx + padding_x + i * (col_w + 24.0)
            is_top = (i % 2 == 0)
            my = (spine_y - 230.0) if is_top else (spine_y + 40.0)
            is_hero = m.get("is_hero", False)
            hero_col = td["accent_hero"]
            prim_col = td["primary"]

            # Círculo hito en la espina
            scene.add_ellipse(mx + (col_w * 0.5) - 10.0, spine_y - 10.0, 20.0, 20.0, bg=hero_col if is_hero else prim_col, stroke="#FFFFFF", stroke_w=2.5, frame_id=fid)
            # Línea conectora hacia la tarjeta
            line_end_y = (my + 190.0) if is_top else my
            scene.add_line(mx + (col_w * 0.5), spine_y, mx + (col_w * 0.5), line_end_y, stroke="#64748B", stroke_w=1.2, dashed=True, frame_id=fid)

            # Tarjeta de hito
            scene.add_rect(mx, my, col_w, 190.0, bg=td["container_bg"] if is_hero else "#FFFFFF", stroke=hero_col if is_hero else "#0F172A", stroke_w=1.8 if is_hero else 1.2, roundness_type=3, frame_id=fid)

            # Badge de Fase / Trimestre
            phase_txt = str(m.get("phase", f"FASE {i+1}"))
            badge_bg = hero_col if is_hero else "#0F172A"
            scene.add_rect(mx + 12.0, my + 12.0, max(54.0, len(phase_txt) * 7.5 + 16.0), 22.0, bg=badge_bg, stroke="#0F172A", stroke_w=1.0, roundness_type=3, frame_id=fid)
            scene.add_text(mx + 18.0, my + 16.0, phase_txt, font_size=9, font_family=3, color="#FFFFFF", frame_id=fid)

            # Badge de Release
            badge_txt = str(m.get("badge", ""))
            scene.add_text(mx + col_w - min(col_w * 0.45, len(badge_txt) * 6.2 + 16.0), my + 16.0, badge_txt[:18], font_size=8, font_family=3, color="#475569", frame_id=fid)

            # Título
            m_title = str(m.get("title", f"Hito {i+1}"))
            t_el = scene.add_text(mx + 12.0, my + 44.0, m_title if len(m_title) <= 32 else (m_title[:29] + "..."), font_size=11, font_family=2, color="#0F172A", frame_id=fid)
            t_el["width"] = max(60.0, col_w - 24.0)
            scene.add_line(mx + 12.0, my + 66.0, mx + col_w - 12.0, my + 66.0, stroke="#CBD5E1", stroke_w=1.0, frame_id=fid)

            # Entregables
            iy = my + 76.0
            for it in m.get("items", [])[:3]:
                it_s = str(it)
                scene.add_text(mx + 12.0, iy, f"• {it_s if len(it_s) <= 32 else (it_s[:29] + '...')}", font_size=9, font_family=1, color="#334155", frame_id=fid)
                iy += 24.0

        scene.add_legend_footer(fx + padding_x, spine_y + 260.0, usable_w, swatches=[
            {"label": "Hito en Ejecución Activa / Hero", "bg": td["container_bg"], "stroke": td["accent_hero"]},
            {"label": "Hitos Completados y Planificados", "bg": td["container_bg"], "stroke": td["primary"]}
        ], note="Roadmap Cronológico: Planificación estratégica por fases con hitos fechados y entregables clave.", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # 5. RED (Arquitecturas Cloud, Microservicios, Sistemas RAG)
    # ═════════════════════════════════════════════════════════════════════════
    @classmethod
    def _render_red(cls, scene: ExcalidrawScene, fid: str, fx: float, fy: float, w: float, h: float, payload: Dict[str, Any], td: Optional[Dict[str, Any]] = None):
        td = td or cls._resolve_theme_dict(None)
        padding_x = 50.0
        usable_w = w - (padding_x * 2.0)
        cur_y = fy + 105.0

        layers = cls._extract_layers_from_payload(payload)
        if not layers:
            layers = [
                {"name": "1. CAPA CLIENTES & CANALES DIGITALES", "entities": [
                    {"label": "Portal Web PWA", "role": "actor", "description": "React 19 + TypeScript"},
                    {"label": "Mobile App Nativa", "role": "actor", "description": "Flutter / Swift / Kotlin"},
                    {"label": "Dispositivos IoT / POS", "role": "actor", "description": "MQTT / WebSockets"},
                ]},
                {"name": "2. PERÍMETRO DE SEGURIDAD & INGRESS WAF", "entities": [
                    {"label": "Cloudflare Zero-Trust WAF", "role": "security", "description": "mTLS 1.3 + Rate Limiting + DDoS Shield"},
                    {"label": "Envoy API Gateway & OAuth2 Proxy", "role": "gateway", "description": "Validación JWT / OIDC + Routing Dinámico"},
                ]},
                {"name": "3. MALLA DE MICROSERVICIOS & SAGAS", "entities": [
                    {"label": "Payment Saga Orchestrator", "role": "service", "is_hero": True, "description": "Transacciones Distribuidas ACID"},
                    {"label": "RAG Inference Engine", "role": "service", "description": "LangChain + vLLM TensorRT"},
                    {"label": "Notification Worker", "role": "service", "description": "Push & SMS Webhooks"},
                ]},
                {"name": "4. PERSISTENCIA ACID & EVENT STREAMING", "entities": [
                    {"label": "Aurora PostgreSQL Multi-AZ", "role": "database", "description": "Persistencia Transaccional Master-Replica"},
                    {"label": "Kafka Event Streaming Bus", "role": "stream", "description": "tx.orders.v1 | ai.prompts.v1"},
                    {"label": "Milvus Vector Database", "role": "database", "description": "Embeddings HNSW Cosine Distance"},
                ]},
            ]

        gap_y = 22.0
        n_layers = len(layers)

        for tidx, layer in enumerate(layers):
            tname = layer.get("name", f"CAPA {tidx + 1}").upper()
            raw_ents = layer.get("entities") or layer.get("nodes") or layer.get("items") or []
            is_hero_tier = any(isinstance(e, dict) and e.get("is_hero") for e in raw_ents) or (tidx == n_layers // 2)
            tbg = "#FFFFFF" if tidx % 2 == 1 else td["container_bg"]
            tstroke = td["accent_hero"] if is_hero_tier else td["primary"]

            n_ent = max(1, len(raw_ents))
            gap_x = 24.0
            ew = (usable_w - 60.0 - (n_ent - 1) * gap_x) / n_ent
            ew = max(180.0, ew)

            # Precalcular altura requerida por la fila sin colisionar con el borde inferior
            card_h = 105.0
            specs = []
            for e in raw_ents:
                e_dict = e if isinstance(e, dict) else {"label": str(e), "role": "service"}
                spec = VisualCompositionEngine.analyze_entity(e_dict)
                specs.append((e_dict, spec))
                if spec.shape_type == SemanticShapeType.SECURITY_BARRIER:
                    card_h = max(card_h, 118.0)
                elif spec.shape_type == SemanticShapeType.DATABASE_CYLINDER:
                    card_h = max(card_h, 115.0)
                elif len(spec.label) > 36 or len(spec.description) > 45:
                    card_h = max(card_h, 125.0)

            tier_h = card_h + 52.0
            scene.add_rect(fx + padding_x, cur_y, usable_w, tier_h, bg=tbg, stroke=tstroke, stroke_w=1.8 if is_hero_tier else 1.2, stroke_style=td["border_style"], roundness_type=3, frame_id=fid)
            scene.add_text(fx + padding_x + 16.0, cur_y + 12.0, tname, font_size=9, font_family=3, color=tstroke, frame_id=fid)

            node_y = cur_y + 36.0
            for eidx, (e_dict, spec) in enumerate(specs):
                nx = fx + padding_x + 30.0 + eidx * (ew + gap_x)
                node_stroke = td["accent_hero"] if spec.is_hero else (spec.brand.brand_color if spec.brand else "#0F172A")
                if spec.shape_type == SemanticShapeType.DATABASE_CYLINDER:
                    scene.add_database_cylinder(nx, node_y, ew, card_h, spec.label, spec.description, badge=spec.badge, is_hero=spec.is_hero, bg="#F8FAFC" if not spec.is_hero else "#FFF5F2", stroke=node_stroke, icon=spec.icon or "database", frame_id=fid)
                elif spec.shape_type == SemanticShapeType.STREAMING_PIPE:
                    raw_desc = spec.description or "events.v1"
                    topics = [t.strip() for t in raw_desc.replace("|", ",").split(",") if t.strip()][:2]
                    scene.add_streaming_pipe(nx, node_y, ew, card_h, spec.label, topics, badge=spec.badge, is_hero=spec.is_hero, bg="#F8FAFC", stroke=node_stroke, icon=spec.icon or "queue", frame_id=fid)
                elif spec.shape_type == SemanticShapeType.SECURITY_BARRIER:
                    rules = e_dict.get("rules") or [r.strip() for r in (spec.description or "mTLS 1.3 · Rate Limiting · WAF").split("+") if r.strip()][:3]
                    scene.add_security_barrier(nx, node_y, ew, card_h, spec.label, rules, badge=spec.badge, stroke=node_stroke, icon=spec.icon or "shield", frame_id=fid)
                elif spec.shape_type == SemanticShapeType.ACTOR_PILL:
                    scene.add_actor_node(nx, node_y, ew, min(card_h, 90.0), spec.label, spec.description or spec.role, icon=spec.icon, is_hero=spec.is_hero, stroke=node_stroke, frame_id=fid)
                else:
                    scene.add_technical_node(nx, node_y, ew, card_h, spec.label, spec.description, node_type=spec.badge, is_hero=spec.is_hero, stroke=node_stroke, icon=spec.icon, frame_id=fid)

            if tidx < n_layers - 1:
                mid_x = fx + padding_x + usable_w * 0.5
                scene.add_arrow(mid_x, cur_y + tier_h, mid_x, cur_y + tier_h + gap_y, stroke=td["accent_hero"] if is_hero_tier else td["primary"], stroke_w=2.0, frame_id=fid)

            cur_y += tier_h + gap_y

        scene.add_legend_footer(fx + padding_x, cur_y + 4.0, usable_w, swatches=[
            {"label": "Núcleo / Flujo Crítico Hero", "bg": "#FFF5F2", "stroke": td["accent_hero"]},
            {"label": "Componentes & Persistencia", "bg": td["container_bg"], "stroke": td["primary"]}
        ], note="Arquitectura en Red: Topología polimórfica desacoplada por capas y dialecto de audiencia.", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # 6. DASHBOARD (KPIs, Métricas Financieras, Operaciones)
    # ═════════════════════════════════════════════════════════════════════════
    @classmethod
    def _render_dashboard(cls, scene: ExcalidrawScene, fid: str, fx: float, fy: float, w: float, h: float, payload: Dict[str, Any], td: Optional[Dict[str, Any]] = None):
        td = td or cls._resolve_theme_dict(None)
        padding_x = 50.0
        usable_w = w - (padding_x * 2.0)
        start_y = fy + 105.0

        ext_layers = cls._extract_layers_from_payload(payload)
        all_ents = [e for l in (ext_layers or []) for e in l.get("entities", [])]

        # 1. Fila de Chips de Métricas KPI Gigantes
        if "kpis" in payload:
            kpis = payload["kpis"]
        elif all_ents:
            kpis = [
                {"number": f"{len(all_ents)}", "label": "COMPONENTES ACTIVOS", "bg": "#0F172A", "col": "#FFFFFF"},
                {"number": f"{len(ext_layers)}", "label": "CAPAS DEL ECOSISTEMA", "bg": td["primary"], "col": "#FFFFFF"},
                {"number": "99.95%", "label": "DISPONIBILIDAD OBJETIVO", "bg": "#0F172A", "col": "#FFFFFF"},
                {"number": "< 200ms", "label": "SLA LATENCIA P99", "bg": td["accent_hero"], "col": "#FFFFFF"},
            ]
        else:
            kpis = [
                {"number": "99.99%", "label": "DISPONIBILIDAD SLA", "bg": "#0F172A", "col": "#FFFFFF"},
                {"number": "$18.4M", "label": "VOLUMEN TRANSACCIONAL", "bg": "#1E3A8A", "col": "#FFFFFF"},
                {"number": "14ms", "label": "LATENCIA P99 API", "bg": "#065F46", "col": "#FFFFFF"},
                {"number": "2.4M", "label": "QUERIES POR SEGUNDO", "bg": "#831843", "col": "#FFFFFF"}
            ]

        kpi_cnt = len(kpis)
        chip_gap = 16.0
        chip_w = (usable_w - (kpi_cnt - 1) * chip_gap) / kpi_cnt
        chip_h = 135.0

        for i, kpi in enumerate(kpis):
            cx = fx + padding_x + i * (chip_w + chip_gap)
            scene.add_chip(cx, start_y, chip_w, chip_h, number=kpi["number"], label=kpi["label"], bg=kpi.get("bg", "#0F172A"), text_color=kpi.get("col", "#FFFFFF"), frame_id=fid)

        # 2. Paneles Operativos Principales (Grid 2 Columnas)
        panel_y = start_y + chip_h + 24.0
        half_w = (usable_w - 20.0) * 0.5
        panel_h = 420.0

        if all_ents:
            half_idx = max(1, len(all_ents) // 2)
            left_title = "OPERACIÓN DE MÓDULOS Y SERVICIOS"
            right_title = "PERSISTENCIA, EVENTOS Y GOBERNANZA"
            metrics_items = [
                (str(e.get("label", e))[:42], str(e.get("description") or f"Rol: {e.get('role', 'service')}")[:52], td["primary"], str(e.get("role", "ACTIVO")).upper()[:12])
                for e in all_ents[:min(4, half_idx + (1 if len(all_ents) > 1 else 0))]
            ]
            fin_items = [
                (str(e.get("label", e))[:42], str(e.get("description") or f"Rol: {e.get('role', 'data')}")[:52], td["accent_hero"] if e.get("is_hero") else td["primary"])
                for e in all_ents[len(metrics_items):len(metrics_items) + 4]
            ] or [(str(e.get("label", e))[:42], "Monitoreo & Trazabilidad", td["primary"]) for e in all_ents[:2]]
        else:
            left_title = "MONITORIZACIÓN DE CLÚSTER & RECURSOS (K8S)"
            right_title = "ESTADO TRANSACCIONAL EN TIEMPO REAL (ACID)"
            metrics_items = [
                ("Uso de CPU Clúster EKS", "42% de capacidad asignada", "#16A34A", "SALUDABLE"),
                ("Memoria RAM Nodos Worker", "68% (Caché Redis y Sagas)", "#2563EB", "ÓPTIMO"),
                ("Tasa de Error 5xx Gateway", "0.002% (< umbral 0.05%)", "#16A34A", "SALUDABLE"),
                ("Dead Letter Queue (DLQ)", "0 mensajes atascados", "#16A34A", "SIN INCIDENTES")
            ]
            fin_items = [
                ("Ingreso Recurrente Mensual (MRR)", "$482,500 USD (+14.2% MoM)", "#059669"),
                ("Volumen Liquidado ISO 20022", "$3.4M USD en las últimas 24h", "#2563EB"),
                ("Tasa de Conversión Checkout", "84.6% en reservas completadas", "#059669"),
                ("Tasa de Churn Global", "0.8% anualizado (Enterprise)", "#059669")
            ]

        # Panel Izquierdo
        scene.add_rect(fx + padding_x, panel_y, half_w, panel_h, bg="#FFFFFF", stroke=td["primary"], stroke_w=1.2, roundness_type=3, frame_id=fid)
        scene.add_text(fx + padding_x + 18.0, panel_y + 18.0, left_title, font_size=11, font_family=3, color="#0F172A", frame_id=fid)
        scene.add_line(fx + padding_x + 18.0, panel_y + 44.0, fx + padding_x + half_w - 18.0, panel_y + 44.0, stroke="#CBD5E1", stroke_w=1.0, frame_id=fid)

        iy = panel_y + 60.0
        for m_name, m_val, m_col, m_tag in metrics_items[:4]:
            scene.add_rect(fx + padding_x + 18.0, iy, half_w - 36.0, 70.0, bg="#F8FAFC", stroke="#E2E8F0", stroke_w=1.0, roundness_type=3, frame_id=fid)
            scene.add_text(fx + padding_x + 32.0, iy + 14.0, m_name, font_size=11, font_family=2, color="#0F172A", frame_id=fid)
            scene.add_text(fx + padding_x + 32.0, iy + 36.0, m_val, font_size=9, font_family=2, color="#64748B", frame_id=fid)
            scene.add_rect(fx + padding_x + half_w - 140.0, iy + 22.0, 110.0, 24.0, bg="#FFFFFF", stroke=m_col, stroke_w=1.0, roundness_type=3, frame_id=fid)
            scene.add_text(fx + padding_x + half_w - 132.0, iy + 27.0, m_tag, font_size=8, font_family=3, color=m_col, frame_id=fid)
            iy += 82.0

        # Panel Derecho
        scene.add_rect(fx + padding_x + half_w + 20.0, panel_y, half_w, panel_h, bg="#FFF5F2", stroke=td["accent_hero"], stroke_w=1.5, roundness_type=3, frame_id=fid)
        scene.add_text(fx + padding_x + half_w + 38.0, panel_y + 18.0, right_title, font_size=11, font_family=3, color=td["accent_hero"], frame_id=fid)
        scene.add_line(fx + padding_x + half_w + 38.0, panel_y + 44.0, fx + padding_x + usable_w - 18.0, panel_y + 44.0, stroke="#FCA5A5", stroke_w=1.0, frame_id=fid)

        fy_pos = panel_y + 60.0
        for f_name, f_val, f_col in fin_items[:4]:
            scene.add_rect(fx + padding_x + half_w + 38.0, fy_pos, half_w - 56.0, 70.0, bg="#FFFFFF", stroke="#FECACA", stroke_w=1.0, roundness_type=3, frame_id=fid)
            scene.add_text(fx + padding_x + half_w + 52.0, fy_pos + 14.0, f_name, font_size=11, font_family=2, color="#0F172A", frame_id=fid)
            scene.add_text(fx + padding_x + half_w + 52.0, fy_pos + 36.0, f_val, font_size=10, font_family=3, color=f_col, frame_id=fid)
            fy_pos += 82.0

        scene.add_legend_footer(fx + padding_x, panel_y + panel_h + 15.0, usable_w, swatches=[
            {"label": "KPIs Operativos y de Negocio Clave", "bg": "#0F172A", "stroke": "#0F172A"},
            {"label": "Panel Transaccional y Control", "bg": "#FFF5F2", "stroke": td["accent_hero"]}
        ], note="Dashboard / Cockpit: Visualización ejecutiva de alto impacto con agregación de métricas críticas.", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # 7. CEREBRO (Mind Maps radiales, Mapas de Empatía, Hub & Spoke)
    # ═════════════════════════════════════════════════════════════════════════
    @classmethod
    def _render_cerebro(cls, scene: ExcalidrawScene, fid: str, fx: float, fy: float, w: float, h: float, payload: Dict[str, Any], td: Optional[Dict[str, Any]] = None):
        td = td or cls._resolve_theme_dict(None)
        padding_x = 50.0
        usable_w = w - (padding_x * 2.0)
        cx = fx + (w * 0.5)
        cy = fy + 420.0

        ext_layers = cls._extract_layers_from_payload(payload)
        all_ents = [e for l in (ext_layers or []) for e in l.get("entities", [])]

        if "hub" in payload:
            hub_data = payload["hub"]
        elif all_ents:
            hero_ent = next((e for e in all_ents if isinstance(e, dict) and e.get("is_hero")), all_ents[0])
            hub_data = hero_ent if isinstance(hero_ent, dict) else {"title": str(hero_ent), "sub": "Núcleo Central", "is_hero": True}
        else:
            hub_data = {"title": "CORE ORCHESTRATOR", "sub": "El Cerebro Transaccional del Sistema", "is_hero": True}

        hub_title = hub_data.get("title") or hub_data.get("label") or "CORE ORCHESTRATOR"
        hub_sub = hub_data.get("sub") or hub_data.get("description") or "Núcleo Orquestador Central"
        hw, hh = 320.0, 120.0
        scene.add_technical_node(cx - (hw * 0.5), cy - (hh * 0.5), hw, hh, hub_title, hub_sub, node_type="EL CEREBRO CENTRAL", is_hero=True, stroke=td["accent_hero"], bg="#FFF5F2", frame_id=fid)

        if "satellites" in payload:
            satellites = payload["satellites"]
        elif len(all_ents) > 1:
            satellites = [e for e in all_ents if e is not hub_data][:8]
        else:
            satellites = [
                {"title": "Módulo de Reservas & Aforo", "sub": "Algoritmo de Optimización 2D", "tag": "BUSINESS"},
                {"title": "Motor de Pagos & Sagas", "sub": "Liquidación Instantánea ISO", "tag": "FINANCE"},
                {"title": "IA Predictiva & RAG", "sub": "Modelos Llama 3 + Embeddings", "tag": "AI ENGINE"},
                {"title": "Gestor de Notificaciones", "sub": "WhatsApp & SMS Real-Time", "tag": "COMMS"},
                {"title": "Auditoría & Cumplimiento", "sub": "Registro Inmutable SOC2", "tag": "SECURITY"},
                {"title": "Data Lake & Analítica BI", "sub": "ClickHouse + Apache Iceberg", "tag": "BIG DATA"}
            ]

        sat_cnt = max(1, len(satellites))
        rx_orbit = 420.0
        ry_orbit = 230.0

        for i, sat in enumerate(satellites):
            angle = (i * 2 * math.pi / sat_cnt) - (math.pi / 2.0)
            sx = cx + rx_orbit * math.cos(angle)
            sy = cy + ry_orbit * math.sin(angle)
            sw, sh = 270.0, 100.0

            spx = sx - (sw * 0.5)
            spy = sy - (sh * 0.5)

            sat_title = sat.get("title") or sat.get("label") or f"Satélite {i+1}"
            sat_sub = sat.get("sub") or sat.get("description") or sat.get("role", "")
            sat_tag = sat.get("tag") or sat.get("role", "NODE").upper()

            scene.add_technical_node(spx, spy, sw, sh, sat_title, sat_sub, node_type=sat_tag, stroke=td["primary"], bg="#FFFFFF", frame_id=fid)

            hub_edge_x = cx + math.copysign(min(hw * 0.5, abs((hh * 0.5) / max(0.001, math.tan(angle)))), math.cos(angle)) if abs(math.cos(angle)) > 0.3 else cx
            hub_edge_y = cy + math.copysign(min(hh * 0.5, abs((hw * 0.5) * math.tan(angle))), math.sin(angle)) if abs(math.sin(angle)) > 0.3 else cy
            sat_edge_x = sx - math.copysign(min(sw * 0.5, abs((sh * 0.5) / max(0.001, math.tan(angle)))), math.cos(angle)) if abs(math.cos(angle)) > 0.3 else sx
            sat_edge_y = sy - math.copysign(min(sh * 0.5, abs((sw * 0.5) * math.tan(angle))), math.sin(angle)) if abs(math.sin(angle)) > 0.3 else sy

            scene.add_arrow(hub_edge_x, hub_edge_y, sat_edge_x, sat_edge_y, stroke=td["primary"], stroke_w=1.2, dashed=True, frame_id=fid)

        scene.add_legend_footer(fx + padding_x, cy + ry_orbit + 90.0, usable_w, swatches=[
            {"label": "Núcleo Orquestador / Hub Cerebral", "bg": "#FFF5F2", "stroke": td["accent_hero"]},
            {"label": "Satélites Cognitivos / Módulos Especializados", "bg": td["container_bg"], "stroke": td["primary"]}
        ], note="Cerebro / Hub & Spoke: Arquitectura radial de orquestación centralizada con satélites autónomos.", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # 8. ARBOL (Organigramas, Jerarquías descendentes, Taxonomías)
    # ═════════════════════════════════════════════════════════════════════════
    @classmethod
    def _render_arbol(cls, scene: ExcalidrawScene, fid: str, fx: float, fy: float, w: float, h: float, payload: Dict[str, Any], td: Optional[Dict[str, Any]] = None):
        td = td or cls._resolve_theme_dict(None)
        padding_x = 50.0
        usable_w = w - (padding_x * 2.0)
        start_y = fy + 105.0

        # Nivel 0: Raíz (dinámica si hay layers/entities/prompt)
        root_w, root_h = 380.0, 100.0
        root_x = fx + (w * 0.5) - (root_w * 0.5)
        root_y = start_y

        has_explicit_root = "root" in payload
        has_explicit_branches = "branches" in payload
        ext_layers = cls._extract_layers_from_payload(payload) if (not has_explicit_root and not has_explicit_branches) else None

        if has_explicit_root or has_explicit_branches:
            root_data = payload.get("root", {"title": str(payload.get("title") or "SISTEMA RAÍZ"), "sub": "Nivel Principal & Gobernanza", "badge": "ROOT"})
            branches = payload.get("branches", [])
        elif ext_layers:
            all_ents = [e for l in ext_layers for e in l.get("entities", [])]
            if len(ext_layers) >= 2:
                hero_e = next((e for e in all_ents if isinstance(e, dict) and e.get("is_hero")), None)
                r_title = str(payload.get("title") or (hero_e.get("label") if hero_e else ext_layers[0]["name"]))
                root_data = {"title": r_title, "sub": "Núcleo Jerárquico del Sistema", "badge": "ROOT"}
                branches = []
                for bi, lr in enumerate(ext_layers[:4]):
                    l_ents = lr.get("entities", [])
                    branches.append({
                        "title": lr.get("name", f"Rama {bi+1}"),
                        "sub": f"{len(l_ents)} elementos",
                        "badge": f"NIVEL {bi+1}",
                        "leaves": [str(e.get("label", e)) if isinstance(e, dict) else str(e) for e in l_ents[:4]],
                    })
            else:
                first_e = all_ents[0] if all_ents else {"label": str(payload.get("title") or "Sistema Raíz")}
                root_data = {
                    "title": str(first_e.get("label", first_e)) if isinstance(first_e, dict) else str(first_e),
                    "sub": str(first_e.get("description", "Nodo Raíz")) if isinstance(first_e, dict) else "Nodo Raíz",
                    "badge": "ROOT",
                }
                rest = all_ents[1:]
                n_b = min(3, max(1, (len(rest) + 1) // 2)) if rest else 2
                branches = []
                for bi in range(n_b):
                    chunk = rest[bi::n_b]
                    head = chunk[0] if chunk else {"label": f"Rama {bi+1}"}
                    head_lbl = str(head.get("label", head)) if isinstance(head, dict) else str(head)
                    head_sub = str(head.get("description", "Subnivel")) if isinstance(head, dict) else "Subnivel"
                    leaf_list = [str(x.get("label", x)) if isinstance(x, dict) else str(x) for x in chunk[1:4]]
                    branches.append({"title": head_lbl, "sub": head_sub, "badge": f"RAMA {bi+1}", "leaves": leaf_list})
        else:
            root_data = {"title": "DIRECTORIO EJECUTIVO / CEO", "sub": "Dirección Estratégica & Gobernanza", "badge": "LEADERSHIP"}
            branches = [
                {"title": "VP TECNOLOGÍA & IA", "sub": "Arquitectura, Core & DevOps", "badge": "VP TECH", "leaves": ["Equipo Cloud & K8s", "Equipo Datos & RAG"]},
                {"title": "VP PRODUCTO & DISEÑO", "sub": "UX/UI, Discovery & Roadmap", "badge": "VP PRODUCT", "leaves": ["Equipo Checkout PWA", "Equipo KDS & Sala"]},
                {"title": "VP OPERACIONES & VENTAS", "sub": "Alianzas, Soporte & Finanzas", "badge": "VP OPS", "leaves": ["Customer Success", "Enterprise Sales"]}
            ]

        hero_col = td["accent_hero"]
        prim_col = td["primary"]
        r_tit = _wrap_text(str(root_data.get("title", "ROOT")), root_w - 32.0, 12)
        r_sub = _wrap_text(str(root_data.get("sub", "")), root_w - 32.0, 9)
        r_tit_lines = len(r_tit.split("\n"))
        r_sub_lines = len(r_sub.split("\n")) if r_sub else 0
        root_h = max(100.0, 32.0 + r_tit_lines * 16.0 + 6.0 + r_sub_lines * 13.0 + 12.0)

        scene.add_rect(root_x, root_y, root_w, root_h, bg=td["container_bg"], stroke=hero_col, stroke_w=2.0, roundness_type=3, frame_id=fid)
        scene.add_text(root_x + 16.0, root_y + 12.0, f"[ {root_data.get('badge', 'ROOT')} ]", font_size=8, font_family=3, color=hero_col, frame_id=fid)
        t_rt = scene.add_text(root_x + 16.0, root_y + 28.0, r_tit, font_size=12, font_family=2, color="#0F172A", frame_id=fid)
        t_rt["width"] = root_w - 32.0
        if r_sub:
            t_rs = scene.add_text(root_x + 16.0, root_y + 32.0 + r_tit_lines * 16.0, r_sub, font_size=9, font_family=1, color="#475569", frame_id=fid)
            t_rs["width"] = root_w - 32.0

        b_cnt = max(1, len(branches))
        b_gap = 36.0
        b_w = (usable_w - (b_cnt - 1) * b_gap) / b_cnt
        wrapped_branches = []
        max_b_h = 104.0
        for branch in branches:
            bt = _wrap_text(str(branch.get("title", "")), max(90.0, b_w - 28.0), 11)
            bs = _wrap_text(str(branch.get("sub", "")), max(90.0, b_w - 28.0), 9)
            bh_req = 32.0 + len(bt.split("\n")) * 15.0 + 6.0 + (len(bs.split("\n")) * 13.0 if bs else 0.0) + 12.0
            max_b_h = max(max_b_h, bh_req)
            wrapped_branches.append((branch, bt, bs))
        b_h = max_b_h
        b_y = root_y + root_h + 80.0

        # Conectores de bifurcación desde la Raíz hacia las ramas
        root_center_x = root_x + (root_w * 0.5)
        root_bottom_y = root_y + root_h
        bus_y = root_bottom_y + 40.0

        scene.add_line(root_center_x, root_bottom_y, root_center_x, bus_y, stroke="#0F172A", stroke_w=1.5, frame_id=fid)
        left_bx = fx + padding_x + (b_w * 0.5)
        right_bx = fx + padding_x + (b_cnt - 1) * (b_w + b_gap) + (b_w * 0.5)
        if b_cnt > 1:
            scene.add_line(left_bx, bus_y, right_bx, bus_y, stroke="#0F172A", stroke_w=1.5, frame_id=fid)

        for i, (branch, b_tit, b_sub) in enumerate(wrapped_branches):
            bx = fx + padding_x + i * (b_w + b_gap)
            scene.add_arrow(bx + (b_w * 0.5), bus_y, bx + (b_w * 0.5), b_y, stroke="#0F172A", stroke_w=1.5, frame_id=fid)

            # Tarjeta de Rama
            scene.add_rect(bx, b_y, b_w, b_h, bg=td["container_bg"], stroke=prim_col, stroke_w=1.5, roundness_type=3, frame_id=fid)
            scene.add_text(bx + 14.0, b_y + 12.0, f"[ {branch.get('badge', 'BRANCH')} ]", font_size=8, font_family=3, color=prim_col, frame_id=fid)
            t_bt = scene.add_text(bx + 14.0, b_y + 28.0, b_tit, font_size=11, font_family=2, color="#0F172A", frame_id=fid)
            t_bt["width"] = max(90.0, b_w - 28.0)
            if b_sub:
                t_bs = scene.add_text(bx + 14.0, b_y + 32.0 + len(b_tit.split("\n")) * 15.0, b_sub, font_size=9, font_family=1, color="#475569", frame_id=fid)
                t_bs["width"] = max(90.0, b_w - 28.0)

            # Nivel 2: Hojas / Equipos por Rama
            leaves = branch.get("leaves", [])
            leaf_cnt = len(leaves)
            if leaf_cnt > 0:
                l_gap = 12.0
                lw = (b_w - (leaf_cnt - 1) * l_gap) / leaf_cnt
                lh = 84.0
                ly = b_y + b_h + 60.0

                b_center_x = bx + (b_w * 0.5)
                b_bottom_y = b_y + b_h
                leaf_bus_y = b_bottom_y + 30.0

                scene.add_line(b_center_x, b_bottom_y, b_center_x, leaf_bus_y, stroke="#475569", stroke_w=1.2, frame_id=fid)
                if leaf_cnt > 1:
                    scene.add_line(bx + (lw * 0.5), leaf_bus_y, bx + (leaf_cnt - 1) * (lw + l_gap) + (lw * 0.5), leaf_bus_y, stroke="#475569", stroke_w=1.2, frame_id=fid)

                for j, leaf in enumerate(leaves):
                    lx = bx + j * (lw + l_gap)
                    scene.add_arrow(lx + (lw * 0.5), leaf_bus_y, lx + (lw * 0.5), ly, stroke="#475569", stroke_w=1.2, frame_id=fid)

                    leaf_txt = str(leaf.get("label") or leaf.get("title") or leaf) if isinstance(leaf, dict) else str(leaf)
                    scene.add_rect(lx, ly, lw, lh, bg="#FFFFFF", stroke="#CBD5E1", stroke_w=1.0, roundness_type=3, frame_id=fid)
                    scene.add_text(lx + 10.0, ly + 12.0, "[ NODO ]", font_size=8, font_family=3, color="#475569", frame_id=fid)
                    t_lf = scene.add_text(lx + 10.0, ly + 30.0, _wrap_text(leaf_txt, max(60.0, lw - 20.0), 10), font_size=10, font_family=2, color="#0F172A", frame_id=fid)
                    t_lf["width"] = max(60.0, lw - 20.0)

        scene.add_legend_footer(fx + padding_x, b_y + b_h + 166.0, usable_w, swatches=[
            {"label": "Nodo Raíz / Sistema Principal", "bg": td["container_bg"], "stroke": td["accent_hero"]},
            {"label": "Ramas de División y Nodos Hojas", "bg": td["container_bg"], "stroke": td["primary"]}
        ], note="Árbol Jerárquico: Estructuración piramidal top-down con bifurcaciones ortogonales a 90°.", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # 9. STORYBOARD (Marcos de presentación secuenciales tipo Slides)
    # ═════════════════════════════════════════════════════════════════════════
    @classmethod
    def _render_storyboard(cls, scene: ExcalidrawScene, fid: str, fx: float, fy: float, w: float, h: float, payload: Dict[str, Any], td: Optional[Dict[str, Any]] = None):
        td = td or cls._resolve_theme_dict(None)
        padding_x = 50.0
        usable_w = w - (padding_x * 2.0)
        start_y = fy + 105.0

        slides = payload.get("slides", [
            {
                "num": "01",
                "title": "EL PROBLEMA & FRICCIÓN",
                "takeaway": "Pérdidas del 25% por no-shows y saturación operativa en horas pico.",
                "bullets": ["Llamadas manuales y reservas en papel", "Falta de confirmación automática", "Mesas vacías en turnos de alta demanda"],
                "bg": "#FFF5F2", "stroke": "#DC2626"
            },
            {
                "num": "02",
                "title": "ARQUITECTURA PROPUESTA",
                "takeaway": "Plataforma Cloud-Native en tiempo real con plano 2D interactivo.",
                "bullets": ["Frontend PWA en React 19 + Vite", "Motor Saga para transacciones ACID", "Sincronización instantánea con Firestore"],
                "bg": "#EFF6FF", "stroke": "#2563EB", "is_hero": True
            },
            {
                "num": "03",
                "title": "ROADMAP DE EJECUCIÓN",
                "takeaway": "Lanzamiento escalonado en 4 fases durante 2026.",
                "bullets": ["Q1: MVP y validación en 10 locales", "Q2: Integración de pagos y depósitos", "Q3: IA predictiva de aforo y KDS"],
                "bg": "#F8FAFC", "stroke": "#0F172A"
            },
            {
                "num": "04",
                "title": "IMPACTO & ROI ESTIMADO",
                "takeaway": "Retorno de inversión del 340% y reducción de no-shows a <3%.",
                "bullets": ["+$140k USD en ingresos recuperados", "Ahorro de 18h/semana en atención", "NPS del cliente final superior a 82"],
                "bg": "#F0FDF4", "stroke": "#16A34A"
            }
        ])

        s_cnt = len(slides)
        gap = 20.0
        slide_w = (usable_w - (s_cnt - 1) * gap) / s_cnt
        slide_h = 580.0

        for i, s in enumerate(slides):
            sx = fx + padding_x + i * (slide_w + gap)
            is_hero = s.get("is_hero", False)
            sbg = s.get("bg", "#FFFFFF")
            sstr = s.get("stroke", "#0F172A")

            # Marco de Slide individual (16:9 feel)
            scene.add_rect(sx, start_y, slide_w, slide_h, bg=sbg, stroke=sstr, stroke_w=1.8 if is_hero else 1.2, roundness_type=3, frame_id=fid)

            # Barra superior de slide
            scene.add_rect(sx + 12.0, start_y + 12.0, slide_w - 24.0, 34.0, bg="#FFFFFF", stroke=sstr, stroke_w=1.0, roundness_type=3, frame_id=fid)
            scene.add_text(sx + 20.0, start_y + 20.0, f"SLIDE {s['num']}", font_size=10, font_family=3, color=sstr, frame_id=fid)

            # Título de Slide
            scene.add_text(sx + 16.0, start_y + 60.0, s["title"], font_size=12, font_family=2, color="#0F172A", frame_id=fid)
            scene.add_line(sx + 16.0, start_y + 84.0, sx + slide_w - 16.0, start_y + 84.0, stroke=sstr, stroke_w=1.0, dashed=True, frame_id=fid)

            # Recuadro de Conclusión / Takeaway Hero
            scene.add_rect(sx + 16.0, start_y + 98.0, slide_w - 32.0, 90.0, bg="#FFFFFF", stroke=sstr, stroke_w=1.2, roundness_type=3, frame_id=fid)
            scene.add_text(sx + 26.0, start_y + 110.0, "TAKEAWAY CLAVE:", font_size=8, font_family=3, color=sstr, frame_id=fid)
            scene.add_text(sx + 26.0, start_y + 128.0, s.get("takeaway", "")[:60], font_size=10, font_family=2, color="#0F172A", frame_id=fid)

            # Puntos clave / Contenido del Slide
            by = start_y + 204.0
            for bullet in s.get("bullets", [])[:4]:
                scene.add_rect(sx + 16.0, by, slide_w - 32.0, 52.0, bg="#FFFFFF", stroke="#CBD5E1", stroke_w=1.0, roundness_type=3, frame_id=fid)
                scene.add_text(sx + 26.0, by + 18.0, f"• {bullet[:34]}", font_size=9, font_family=1, color="#334155", frame_id=fid)
                by += 60.0

            # Conector de narrativa entre slides secuenciales
            if i < s_cnt - 1:
                scene.add_arrow(sx + slide_w, start_y + 290.0, sx + slide_w + gap, start_y + 290.0, stroke="#D93829" if is_hero else "#2563EB", stroke_w=2.0, frame_id=fid)

        scene.add_legend_footer(fx + padding_x, start_y + slide_h + 15.0, usable_w, swatches=[
            {"label": "Slide Central / Propuesta Hero", "bg": "#EFF6FF", "stroke": "#2563EB"},
            {"label": "Flujo Narrativo Secuencial entre Slides", "bg": "#FFF5F2", "stroke": "#D93829", "is_arrow": True}
        ], note="Storyboard: Secuencia de marcos de presentación ejecutiva para pitch decks e historias técnicas.", frame_id=fid)
