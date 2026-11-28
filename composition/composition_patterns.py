"""
Sketion 20 Structural Composition Patterns (v11.0 GA)
Catálogo de los 20 patrones de composición visual que transforman un ContentModel
en una disposición gráfica armónica, conectada, diferenciada y determinista.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Dict, Any, List, Optional
import math

from semantic.content_model import ContentModel, SystemNodeType
from layout.layout_solver import LayoutSolver, LayoutAlgorithm
from design.theme_engine import ThemeEngine, VisualStyleType, SemanticColorRole
from render.excalidraw_builder import ExcalidrawScene, _wrap_text


class CompositionPattern(Enum):
    LAYERED_ARCHITECTURE = "layered_architecture"
    RADIAL_HUB = "radial_hub"
    HIERARCHICAL_TREE = "hierarchical_tree"
    PIPELINE_FLOW = "pipeline_flow"
    MATRIX_2X2 = "matrix_2x2"
    SWIMLANE_PROCESS = "swimlane_process"
    DUAL_SPLIT = "dual_split"
    TIMELINE_ROADMAP = "timeline_roadmap"
    CORNELL_NOTES = "cornell_notes"
    A3_REPORT = "a3_report"
    KANBAN_BOARD = "kanban_board"
    RADAR_SPIDER = "radar_spider"
    HEXAGONAL_PORTS = "hexagonal_ports"
    K8S_TOPOLOGY = "k8s_topology"
    UML_CLASS_MODEL = "uml_class_model"
    SERVICE_BLUEPRINT = "service_blueprint"
    FUNNEL_CONVERSION = "funnel_conversion"
    DATA_LAKEHOUSE = "data_lakehouse"
    SECURITY_BARRIER = "security_barrier"
    NARRATIVE_BOARD = "narrative_board"


@dataclass
class PatternMetadata:
    pattern: CompositionPattern
    name: str
    preferred_domain: str
    layout_algorithm: LayoutAlgorithm
    typical_density: str
    expected_card_ratio: float
    description: str


class CompositionPatternRegistry:
    """Registro y descriptor de los 20 patrones estructurales de Sketion."""

    _PATTERNS: Dict[CompositionPattern, PatternMetadata] = {
        CompositionPattern.LAYERED_ARCHITECTURE: PatternMetadata(
            CompositionPattern.LAYERED_ARCHITECTURE, "Layered Architecture", "software",
            LayoutAlgorithm.LAYERED, "high", 0.45, "Capas horizontales o verticales (Clients -> Edge -> Core -> DB)"
        ),
        CompositionPattern.RADIAL_HUB: PatternMetadata(
            CompositionPattern.RADIAL_HUB, "Radial Ecosystem / Mind Map", "education",
            LayoutAlgorithm.RADIAL, "medium", 0.30, "Hub central con nodos satélites distribuidos polarmente"
        ),
        CompositionPattern.HIERARCHICAL_TREE: PatternMetadata(
            CompositionPattern.HIERARCHICAL_TREE, "Hierarchical Tree", "business",
            LayoutAlgorithm.TREE, "medium", 0.50, "Árbol jerárquico de arriba a abajo con niveles de desglose"
        ),
        CompositionPattern.PIPELINE_FLOW: PatternMetadata(
            CompositionPattern.PIPELINE_FLOW, "Pipeline Flow", "data",
            LayoutAlgorithm.TIMELINE, "medium", 0.40, "Secuencia de etapas lineales con validaciones intermedias"
        ),
        CompositionPattern.MATRIX_2X2: PatternMetadata(
            CompositionPattern.MATRIX_2X2, "Matrix 2x2 Quadrant", "business",
            LayoutAlgorithm.MATRIX, "medium", 0.50, "Cuatro cuadrantes estratégicos sobre dos ejes continuos"
        ),
        CompositionPattern.SWIMLANE_PROCESS: PatternMetadata(
            CompositionPattern.SWIMLANE_PROCESS, "Swimlane Process", "engineering",
            LayoutAlgorithm.SWIMLANE, "high", 0.40, "Carriles horizontales funcionales por rol o departamento"
        ),
        CompositionPattern.DUAL_SPLIT: PatternMetadata(
            CompositionPattern.DUAL_SPLIT, "Dual Split Comparison", "ux",
            LayoutAlgorithm.HIERARCHICAL, "medium", 0.40, "Comparativa bilateral (Antes vs Después / Problema vs Solución)"
        ),
        CompositionPattern.TIMELINE_ROADMAP: PatternMetadata(
            CompositionPattern.TIMELINE_ROADMAP, "Timeline Roadmap", "agile",
            LayoutAlgorithm.TIMELINE, "medium", 0.30, "Espina cronológica con hitos y entregables fechados"
        ),
        CompositionPattern.CORNELL_NOTES: PatternMetadata(
            CompositionPattern.CORNELL_NOTES, "Cornell Notes", "education",
            LayoutAlgorithm.HIERARCHICAL, "medium", 0.20, "Formato áureo con columna de ideas, notas y resumen"
        ),
        CompositionPattern.A3_REPORT: PatternMetadata(
            CompositionPattern.A3_REPORT, "Toyota A3 Report", "engineering",
            LayoutAlgorithm.MATRIX, "high", 0.30, "Retícula de 7 cuadrantes PDCA para resolución de problemas"
        ),
        CompositionPattern.KANBAN_BOARD: PatternMetadata(
            CompositionPattern.KANBAN_BOARD, "Kanban Board", "agile",
            LayoutAlgorithm.HIERARCHICAL, "high", 0.80, "Columnas de estado de flujo con tarjetas de trabajo y badges"
        ),
        CompositionPattern.RADAR_SPIDER: PatternMetadata(
            CompositionPattern.RADAR_SPIDER, "Radar Evaluation", "ux",
            LayoutAlgorithm.RADIAL, "high", 0.10, "Gráfico polar con polígonos concéntricos de evaluación de métricas"
        ),
        CompositionPattern.HEXAGONAL_PORTS: PatternMetadata(
            CompositionPattern.HEXAGONAL_PORTS, "Hexagonal Ports & Adapters", "software",
            LayoutAlgorithm.HIERARCHICAL, "high", 0.40, "Core de dominio central aislado con adaptadores in/out"
        ),
        CompositionPattern.K8S_TOPOLOGY: PatternMetadata(
            CompositionPattern.K8S_TOPOLOGY, "Kubernetes Node Topology", "software",
            LayoutAlgorithm.LAYERED, "very_high", 0.30, "Nodos Master y Workers con Pods y servicios encapsulados"
        ),
        CompositionPattern.UML_CLASS_MODEL: PatternMetadata(
            CompositionPattern.UML_CLASS_MODEL, "UML Class Model", "software",
            LayoutAlgorithm.HIERARCHICAL, "high", 0.20, "Clases de 3 compartimentos con visibilidad y tipado"
        ),
        CompositionPattern.SERVICE_BLUEPRINT: PatternMetadata(
            CompositionPattern.SERVICE_BLUEPRINT, "Service Blueprint", "ux",
            LayoutAlgorithm.SWIMLANE, "very_high", 0.35, "4 capas de interacción: Evidencia, Cliente, Frontstage, Backstage"
        ),
        CompositionPattern.FUNNEL_CONVERSION: PatternMetadata(
            CompositionPattern.FUNNEL_CONVERSION, "Conversion Funnel", "business",
            LayoutAlgorithm.TIMELINE, "medium", 0.25, "Embudo decreciente de conversión con tasas de retención"
        ),
        CompositionPattern.DATA_LAKEHOUSE: PatternMetadata(
            CompositionPattern.DATA_LAKEHOUSE, "Data Lakehouse Medallion", "data",
            LayoutAlgorithm.TIMELINE, "high", 0.35, "Capas Bronze (Raw) -> Silver (Cleaned) -> Gold (Aggregated)"
        ),
        CompositionPattern.SECURITY_BARRIER: PatternMetadata(
            CompositionPattern.SECURITY_BARRIER, "Defense-in-Depth Security", "software",
            LayoutAlgorithm.HIERARCHICAL, "high", 0.35, "Perímetro WAF con barreras defensivas y enlaces mTLS"
        ),
        CompositionPattern.NARRATIVE_BOARD: PatternMetadata(
            CompositionPattern.NARRATIVE_BOARD, "Narrative Executive Board", "business",
            LayoutAlgorithm.HIERARCHICAL, "very_high", 0.35, "Historia técnica completa: Contexto -> Problema -> Análisis -> Solución -> Métricas"
        )
    }

    @classmethod
    def select_pattern(cls, content: ContentModel) -> CompositionPattern:
        """Selecciona el patrón de composición óptimo a partir del contenido semántico."""
        if content.composition_pattern_hint:
            hint = content.composition_pattern_hint.lower()
            for pat in cls._PATTERNS:
                if pat.value == hint or hint in pat.value:
                    return pat

        d = content.domain.lower()
        title_lower = content.title.lower()

        if "mind map" in title_lower or "ecosystem" in title_lower or "ecosistema" in title_lower or "porter" in title_lower:
            return CompositionPattern.RADIAL_HUB
        elif "cornell" in title_lower or "apuntes" in title_lower:
            return CompositionPattern.CORNELL_NOTES
        elif "a3" in title_lower or "toyota" in title_lower or "5s" in title_lower or "fmea" in title_lower:
            return CompositionPattern.A3_REPORT
        elif "kanban" in title_lower or "sprint" in title_lower and "board" in title_lower:
            return CompositionPattern.KANBAN_BOARD
        elif "k8s" in title_lower or "kubernetes" in title_lower:
            return CompositionPattern.K8S_TOPOLOGY
        elif "uml" in title_lower or "class" in title_lower:
            return CompositionPattern.UML_CLASS_MODEL
        elif "security" in title_lower or "zero-trust" in title_lower or "waf" in title_lower or "seguridad" in title_lower:
            return CompositionPattern.SECURITY_BARRIER
        elif "lakehouse" in title_lower or "medallion" in title_lower:
            return CompositionPattern.DATA_LAKEHOUSE
        elif "radar" in title_lower or "spider" in title_lower or "competencia" in title_lower:
            return CompositionPattern.RADAR_SPIDER
        elif "blueprint" in title_lower or "service" in title_lower and "frontstage" in title_lower:
            return CompositionPattern.SERVICE_BLUEPRINT
        elif "tree" in title_lower or "desglose" in title_lower or "wbs" in title_lower or "arquitectura de informacion" in title_lower:
            return CompositionPattern.HIERARCHICAL_TREE
        elif "timeline" in title_lower or "roadmap" in title_lower or "hitos" in title_lower:
            return CompositionPattern.TIMELINE_ROADMAP
        elif "matrix" in title_lower or "swot" in title_lower or "bcg" in title_lower or "riesgo" in title_lower:
            return CompositionPattern.MATRIX_2X2
        elif "swimlane" in title_lower or "balanceo" in title_lower or "carril" in title_lower:
            return CompositionPattern.SWIMLANE_PROCESS
        elif "empatia" in title_lower or "scamper" in title_lower or "heuristica" in title_lower or "rice" in title_lower or "usabilidad" in title_lower:
            return CompositionPattern.DUAL_SPLIT
        elif d == "software":
            return CompositionPattern.LAYERED_ARCHITECTURE
        elif d == "data":
            return CompositionPattern.PIPELINE_FLOW
        elif d == "engineering":
            return CompositionPattern.HIERARCHICAL_TREE
        elif d == "ux":
            return CompositionPattern.DUAL_SPLIT
        else:
            return CompositionPattern.NARRATIVE_BOARD

    @classmethod
    def render_pattern(cls,
                       pattern: CompositionPattern,
                       content: ContentModel,
                       scene: ExcalidrawScene,
                       frame_id: Optional[str] = None,
                       style: VisualStyleType = VisualStyleType.EDITORIAL):
        """
        Renderiza la firma geométrica auténtica y especializada de cualquiera de los 20 patrones.
        Evita absolutamente la 'monocultura de cajas en línea horizontal'.
        """
        theme = ThemeEngine.get_palette(style)
        nodes = content.systems
        labels = [n.label for n in nodes] if nodes else ["Elemento 1", "Elemento 2", "Elemento 3", "Elemento 4"]

        def _brand_ico(lbl: str, desc: str = "", default_icon: Optional[str] = None) -> Optional[str]:
            try:
                from visual_intelligence.brand_registry import BrandRegistry
                br = BrandRegistry.match_brand(lbl) or (BrandRegistry.match_brand(desc) if desc else None)
                if br:
                    return BrandRegistry.resolve_brand_icon(br)
            except Exception:
                pass
            return default_icon

        # ── 1. RADIAL_HUB (Hub polar con satélites en círculo) ────────────────
        if pattern == CompositionPattern.RADIAL_HUB:
            cx, cy = 720.0, 480.0
            r_hub = 260.0
            # Hub central
            hero_label = nodes[0].label if nodes else "NODO CENTRAL"
            scene.add_rect(cx - 130.0, cy - 50.0, 260.0, 100.0, bg=theme.surface_elevated, stroke=theme.accent, stroke_w=2.0, roundness_type=3, frame_id=frame_id)
            scene.add_text(cx - 110.0, cy - 12.0, hero_label[:28].upper(), font_size=12, font_family=theme.font_family, color=theme.accent, frame_id=frame_id)

            satellites = labels[1:] if len(labels) > 1 else ["Satélite A", "Satélite B", "Satélite C", "Satélite D"]
            n_sat = len(satellites)
            for i, sat in enumerate(satellites):
                angle = (i * 2.0 * math.pi / n_sat) - (math.pi / 2.0)
                sx = cx + r_hub * math.cos(angle)
                sy = cy + r_hub * math.sin(angle)
                scene.add_rect(sx - 100.0, sy - 35.0, 200.0, 70.0, bg=theme.surface, stroke=theme.border, stroke_w=1.2, roundness_type=3, frame_id=frame_id)
                scene.add_text(sx - 85.0, sy - 10.0, sat[:24], font_size=11, font_family=theme.font_family, color=theme.text_main, frame_id=frame_id)
                # Conector bidireccional al centro
                scene.add_arrow(sx, sy, cx, cy, stroke=theme.secondary, stroke_w=1.5, frame_id=frame_id)

        # ── 2. A3_REPORT (7 cuadrantes PDCA) ──────────────────────────────────
        elif pattern == CompositionPattern.A3_REPORT:
            scene.add_a3_report(60.0, 100.0, 1320.0, 740.0, title=content.title, frame_id=frame_id)

        # ── 3. CORNELL_NOTES (3 zonas áureas) ──────────────────────────────────
        elif pattern == CompositionPattern.CORNELL_NOTES:
            cues = labels[:3] if len(labels) >= 3 else ["Cuestión Clave 1", "Concepto Central", "Duda Metodológica"]
            notes_p = labels[3:] if len(labels) > 3 else ["Desarrollo de la idea principal", "Evidencias y fórmulas", "Aplicaciones prácticas"]
            scene.add_cornell_notes(60.0, 100.0, 1320.0, 740.0, topic=content.title, cues=cues, notes=notes_p, summary=content.goal or "Síntesis ejecutiva de la lección.", frame_id=frame_id)

        # ── 4. KANBAN_BOARD (Columnas verticales con tarjetas) ────────────────
        elif pattern == CompositionPattern.KANBAN_BOARD:
            cols = [
                {"title": "BACKLOG", "cards": [{"title": labels[0] if len(labels) > 0 else "Tarea A", "desc": "Prioridad Alta", "tag": "P0"}]},
                {"title": "EN PROCESO", "is_hero": True, "cards": [{"title": labels[1] if len(labels) > 1 else "Tarea B", "desc": "En desarrollo", "tag": "DEV"}]},
                {"title": "EN REVISIÓN", "cards": [{"title": labels[2] if len(labels) > 2 else "Tarea C", "desc": "Code Review", "tag": "QA"}]},
                {"title": "COMPLETADO", "cards": [{"title": labels[3] if len(labels) > 3 else "Tarea D", "desc": "Desplegado en Prod", "tag": "DONE"}]}
            ]
            scene.add_kanban_board(60.0, 100.0, 1320.0, 740.0, board_title=content.title or "KANBAN", columns=cols, frame_id=frame_id)

        # ── 5. RADAR_SPIDER (Evaluación polar) ─────────────────────────────────
        elif pattern == CompositionPattern.RADAR_SPIDER:
            axes = labels[:6] if len(labels) >= 6 else ["Escalabilidad", "Seguridad", "Mantenibilidad", "Rendimiento", "Costos", "Observabilidad"]
            scene.add_radar_chart(720.0, 480.0, 260.0, axes=axes, scores=[0.85, 0.90, 0.75, 0.95, 0.70, 0.88], title=content.title, frame_id=frame_id)

        # ── 6. MATRIX_2X2 (4 cuadrantes estratégicos) ─────────────────────────
        elif pattern == CompositionPattern.MATRIX_2X2:
            mw, mh = 1320.0, 740.0
            ox, oy = 60.0, 100.0
            qw = (mw - 40.0) * 0.5
            qh = (mh - 40.0) * 0.5

            # Ejes cruzados
            scene.add_line(ox + qw + 20.0, oy, ox + qw + 20.0, oy + mh, stroke=theme.border, stroke_w=2.0, frame_id=frame_id)
            scene.add_line(ox, oy + qh + 20.0, ox + mw, oy + qh + 20.0, stroke=theme.border, stroke_w=2.0, frame_id=frame_id)

            quads = [
                (ox, oy, "Q1: ALTO IMPACTO / BAJO ESFUERZO", labels[0] if len(labels) > 0 else "Iniciativa Rápida", theme.surface_elevated),
                (ox + qw + 40.0, oy, "Q2: ALTO IMPACTO / ALTO ESFUERZO", labels[1] if len(labels) > 1 else "Apuesta Estratégica", theme.surface),
                (ox, oy + qh + 40.0, "Q3: BAJO IMPACTO / BAJO ESFUERZO", labels[2] if len(labels) > 2 else "Mejora Menor", theme.surface),
                (ox + qw + 40.0, oy + qh + 40.0, "Q4: BAJO IMPACTO / ALTO ESFUERZO", labels[3] if len(labels) > 3 else "Descartar / Evaluar", theme.surface)
            ]
            for qx, qy, qtitle, qdesc, qbg in quads:
                scene.add_rect(qx, qy, qw, qh, bg=qbg, stroke=theme.border, stroke_w=1.2, roundness_type=3, frame_id=frame_id)
                scene.add_text(qx + 20.0, qy + 25.0, qtitle, font_size=12, font_family=theme.font_family, color=theme.accent, frame_id=frame_id)
                scene.add_text(qx + 20.0, qy + 70.0, f"• {qdesc}", font_size=12, font_family=theme.font_family, color=theme.text_main, frame_id=frame_id)

        # ── 7. SWIMLANE_PROCESS (Carriles horizontales funcionales) ────────────
        elif pattern == CompositionPattern.SWIMLANE_PROCESS:
            lanes = ["1. PLANIFICACIÓN", "2. INGENIERÍA / DEV", "3. VALIDACIÓN / QA", "4. DESPLIEGUE / OPS"]
            lh = 175.0
            for i, lane in enumerate(lanes):
                ly = 100.0 + i * 185.0
                # Header de carril
                scene.add_rect(60.0, ly, 220.0, lh, bg=theme.surface_elevated, stroke=theme.border, stroke_w=1.2, roundness_type=3, frame_id=frame_id)
                scene.add_text(75.0, ly + 75.0, lane, font_size=11, font_family=theme.font_family, color=theme.accent, frame_id=frame_id)
                # Cuerpo de carril
                scene.add_rect(290.0, ly, 1090.0, lh, bg=theme.surface, stroke=theme.border, stroke_w=1.0, stroke_style="dashed", roundness_type=3, frame_id=frame_id)
                # Tarjeta de actividad dentro del carril
                act_label = labels[i] if i < len(labels) else f"Actividad {i+1}"
                scene.add_rect(330.0 + i * 220.0, ly + 40.0, 240.0, 95.0, bg=theme.background, stroke=theme.accent if i==1 else theme.border, stroke_w=1.5 if i==1 else 1.0, roundness_type=3, frame_id=frame_id)
                scene.add_text(345.0 + i * 220.0, ly + 75.0, act_label[:22], font_size=11, font_family=theme.font_family, color=theme.text_main, frame_id=frame_id)
                if i < len(lanes) - 1:
                    # Flecha escalonada al siguiente carril
                    scene.add_arrow(450.0 + i * 220.0, ly + 135.0, 450.0 + (i+1) * 220.0, ly + 185.0 + 40.0, stroke=theme.accent, stroke_w=1.5, frame_id=frame_id)

        # ── 8. K8S_TOPOLOGY (Master Control Plane + Workers con Pods) ─────────
        elif pattern == CompositionPattern.K8S_TOPOLOGY:
            if nodes:
                cp_pods = [labels[0]]
                mid = max(1, len(labels[1:]) // 2)
                w1_pods = labels[1:1 + mid] or [labels[0]]
                w2_pods = labels[1 + mid:] or [labels[-1]]
                scene.add_k8s_node(60.0, 100.0, 400.0, 740.0, node_name="k8s-control-plane", role="control_plane", pods=cp_pods, is_hero=bool(nodes[0].is_hero), frame_id=frame_id)
                scene.add_k8s_node(490.0, 100.0, 430.0, 740.0, node_name="k8s-worker-01", role="worker", pods=w1_pods, is_hero=True, frame_id=frame_id)
                scene.add_k8s_node(950.0, 100.0, 430.0, 740.0, node_name="k8s-worker-02", role="worker", pods=w2_pods, frame_id=frame_id)
            else:
                scene.add_k8s_node(60.0, 100.0, 400.0, 740.0, node_name="k8s-master-01", role="control_plane", pods=["apiserver", "etcd-cluster", "kube-scheduler", "controller-mgr"], frame_id=frame_id)
                scene.add_k8s_node(490.0, 100.0, 430.0, 740.0, node_name="k8s-worker-01", role="worker", pods=["payment-api-pod-1", "payment-api-pod-2", "envoy-sidecar"], frame_id=frame_id)
                scene.add_k8s_node(950.0, 100.0, 430.0, 740.0, node_name="k8s-worker-02", role="worker", pods=["settlement-worker", "kafka-consumer", "fluent-bit"], frame_id=frame_id)
            scene.add_arrow(460.0, 400.0, 490.0, 400.0, stroke=theme.accent, stroke_w=2.0, frame_id=frame_id)
            scene.add_arrow(920.0, 400.0, 950.0, 400.0, stroke=theme.accent, stroke_w=2.0, frame_id=frame_id)

        # ── 9. SECURITY_BARRIER (Perímetro WAF con mTLS y DB Cifrada) ─────────
        elif pattern == CompositionPattern.SECURITY_BARRIER:
            used_indices = set()

            def _pick_node(match_types: tuple) -> Optional[Any]:
                for idx_n, nd in enumerate(nodes):
                    if idx_n not in used_indices and nd.node_type.value in match_types:
                        used_indices.add(idx_n)
                        return nd
                return None

            def _pick_any() -> Optional[Any]:
                for idx_n, nd in enumerate(nodes):
                    if idx_n not in used_indices:
                        used_indices.add(idx_n)
                        return nd
                return None

            actor_nd = _pick_node(("actor",)) or _pick_any()
            sec_nd = _pick_node(("security_gate",)) or _pick_any()
            hero_nd = next(((idx_n, nd) for idx_n, nd in enumerate(nodes) if idx_n not in used_indices and nd.is_hero), None)
            if hero_nd is not None:
                used_indices.add(hero_nd[0])
                hero_nd = hero_nd[1]
            else:
                hero_nd = _pick_any()
            stream_nd = _pick_node(("queue",)) or _pick_any()
            db_nd = _pick_node(("database",)) or _pick_any()

            actor_lbl = actor_nd.label if actor_nd else "Cliente / Usuario"
            actor_role = (actor_nd.description[:32] if (actor_nd and actor_nd.description) else "HTTPS / TLS 1.3")
            sec_lbl = sec_nd.label if sec_nd else "Cloudflare WAF"
            sec_rules = (sec_nd.tech_tags[:3] if (sec_nd and sec_nd.tech_tags) else (
                [sec_nd.description[:34]] if (sec_nd and sec_nd.description) else ["DDoS Layer 7", "Zero-Trust RBAC", "TLS Inspection"]
            ))
            hero_lbl = hero_nd.label if hero_nd else "Payment Core"
            hero_desc = (hero_nd.description if (hero_nd and hero_nd.description) else "Core Orchestration")
            stream_lbl = stream_nd.label if stream_nd else "Kafka Audit Stream"
            stream_topics = (stream_nd.tech_tags[:2] if (stream_nd and stream_nd.tech_tags) else (
                [stream_nd.description[:32]] if (stream_nd and stream_nd.description) else ["audit.events.v1"]
            ))
            db_lbl = db_nd.label if db_nd else "Aurora PostgreSQL"
            db_desc = (db_nd.description if (db_nd and db_nd.description) else "AES-256 Storage")

            scene.add_actor_node(60.0, 360.0, 200.0, 180.0, actor_lbl, actor_role, icon=_brand_ico(actor_lbl, actor_role, "user") or "user", bg=theme.surface, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)
            scene.add_security_barrier(300.0, 180.0, 240.0, 540.0, sec_lbl, sec_rules, icon=_brand_ico(sec_lbl, "", "shield") or "shield", bg=theme.surface, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)
            hero_el = scene.add_quad_card(580.0, 330.0, 280.0, 240.0, hero_lbl, hero_desc, badge="CORE SERVICE", icon=_brand_ico(hero_lbl, hero_desc), is_hero=True, bg=theme.surface_elevated, stroke=theme.accent, text_color=theme.text_main, frame_id=frame_id)
            scene.add_streaming_pipe(900.0, 360.0, 220.0, 180.0, stream_lbl, stream_topics, icon=_brand_ico(stream_lbl, "", "queue") or "queue", bg=theme.surface, stroke=theme.secondary, text_color=theme.text_main, frame_id=frame_id)
            db_el = scene.add_database_cylinder(1160.0, 330.0, 220.0, 240.0, db_lbl, db_desc, icon=_brand_ico(db_lbl, db_desc, "database") or "database", bg=theme.surface_elevated, stroke=theme.accent, text_color=theme.text_main, frame_id=frame_id)

            scene.add_arrow(260.0, 450.0, 300.0, 450.0, stroke=theme.connector, stroke_w=1.8, frame_id=frame_id)
            scene.add_arrow(540.0, 450.0, 580.0, 450.0, stroke=theme.accent, stroke_w=2.0, frame_id=frame_id)
            scene.add_arrow(860.0, 450.0, 900.0, 450.0, stroke=theme.connector, stroke_w=1.5, frame_id=frame_id)
            # Rutear bypass directo sin cruzar el pipe intermedio
            hero_card = hero_el[0] if isinstance(hero_el, tuple) else hero_el
            db_card = db_el[0] if isinstance(db_el, tuple) else db_el
            hero_bot = hero_card["y"] + hero_card["height"]
            db_bot = db_card["y"] + db_card["height"]
            bypass_y = max(hero_bot, db_bot, 570.0) + 36.0
            scene.add_arrow(720.0, hero_bot, 1270.0, db_bot, stroke=theme.accent, stroke_w=2.0, orthogonal=True, track_y=bypass_y, frame_id=frame_id)

            extra_nodes = [nd for idx_n, nd in enumerate(nodes) if idx_n not in used_indices]
            if extra_nodes:
                cols = min(4, len(extra_nodes))
                card_w = min(310.0, (1320.0 - (cols - 1) * 32.0) / cols)
                base_y = max(760.0, bypass_y + 44.0)
                for e_idx, ex in enumerate(extra_nodes):
                    erow = e_idx // 4
                    ecol = e_idx % 4
                    ex_x = 60.0 + ecol * (card_w + 32.0)
                    ex_y = base_y + erow * 140.0
                    ex_desc = ex.description or "Componente integrado"
                    ex_ico = _brand_ico(ex.label, ex_desc)
                    ntype = ex.node_type.value
                    if ntype == "database":
                        scene.add_database_cylinder(ex_x, ex_y, card_w, 112.0, ex.label, ex_desc, icon=ex_ico or "database", bg=theme.surface, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)
                    elif ntype == "queue":
                        scene.add_streaming_pipe(ex_x, ex_y, card_w, 108.0, ex.label, ex.tech_tags[:2] or [ex_desc[:28]], icon=ex_ico or "queue", bg=theme.surface, stroke=theme.secondary, text_color=theme.text_main, frame_id=frame_id)
                    elif ntype == "actor":
                        scene.add_actor_node(ex_x, ex_y, card_w, 108.0, ex.label, ex_desc, icon=ex_ico or "user", bg=theme.surface, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)
                    else:
                        scene.add_quad_card(ex_x, ex_y, card_w, 112.0, ex.label, ex_desc, badge=ntype.upper(), icon=ex_ico, is_hero=ex.is_hero, bg=theme.surface_elevated if ex.is_hero else theme.surface, stroke=theme.accent if ex.is_hero else theme.border, text_color=theme.text_main, frame_id=frame_id)
                    if erow == 0:
                        scene.add_arrow(720.0, bypass_y, ex_x + card_w * 0.5, ex_y, stroke=theme.connector, stroke_w=1.4, dashed=True, frame_id=frame_id)

        # ── 10. DATA_LAKEHOUSE (Medallion Bronze, Silver, Gold) ───────────────
        elif pattern == CompositionPattern.DATA_LAKEHOUSE:
            tiers = [
                (60.0, "BRONZE ZONE (RAW)", theme.surface, theme.warning, labels[0] if nodes else "Bronze Storage", labels[3] if len(labels) > 3 else "Ingesta cruda JSON/Avro"),
                (500.0, "SILVER ZONE (CLEANSED)", theme.surface, theme.secondary, labels[1] if len(labels) > 1 else "Silver Storage", labels[4] if len(labels) > 4 else "Modelos limpios dbt"),
                (940.0, "GOLD ZONE (AGGREGATED)", theme.surface_elevated, theme.accent, labels[2] if len(labels) > 2 else "Gold Storage", labels[5] if len(labels) > 5 else "Datamarts y Métricas BI"),
            ]
            for tidx, (tx, tname, tbg, tstroke, t_store, t_eng) in enumerate(tiers):
                scene.add_rect(tx, 100.0, 420.0, 740.0, bg=tbg, stroke=tstroke, stroke_w=1.8, roundness_type=3, frame_id=frame_id)
                scene.add_text(tx + 20.0, 130.0, tname, font_size=13, font_family=theme.font_family, color=tstroke, frame_id=frame_id)
                scene.add_database_cylinder(tx + 40.0, 200.0, 340.0, 200.0, t_store, tname.split()[0] + " Layer", icon=_brand_ico(t_store, "", "database") or "database", bg=theme.surface_elevated, stroke=tstroke, text_color=theme.text_main, is_hero=(tidx == 2), frame_id=frame_id)
                scene.add_quad_card(tx + 40.0, 440.0, 340.0, 140.0, t_eng, "Procesamiento y calidad", badge="ENGINE", icon=_brand_ico(t_eng), bg=theme.surface, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)

            scene.add_arrow(480.0, 300.0, 500.0, 300.0, stroke=theme.warning, stroke_w=2.0, frame_id=frame_id)
            scene.add_arrow(920.0, 300.0, 940.0, 300.0, stroke=theme.accent, stroke_w=2.0, frame_id=frame_id)

        # ── 11. UML_CLASS_MODEL (Clases de 3 compartimentos) ───────────────────
        elif pattern == CompositionPattern.UML_CLASS_MODEL:
            uml_defs = []
            if nodes:
                for i in range(3):
                    nd = nodes[i] if i < len(nodes) else None
                    cname = nd.label if nd else f"EntityClass{i+1}"
                    attrs = (nd.tech_tags[:3] if (nd and nd.tech_tags) else [nd.description[:32] if (nd and nd.description) else "id: UUID", "status: String"])
                    meths = ["validate", "execute"]
                    uml_defs.append((100.0 + i * 460.0, cname, attrs, meths, bool(nd.is_hero) if nd else (i == 1)))
            else:
                uml_defs = [
                    (100.0, "PaymentTransaction", ["id: UUID", "amount: Decimal", "currency: String"], ["execute: Bool", "refund: Bool"], False),
                    (560.0, "LedgerEntry", ["entryId: UUID", "accountId: UUID", "balance: Decimal"], ["postEntry: Void", "lock: Void"], True),
                    (1020.0, "SettlementBatch", ["batchId: UUID", "itemsCount: Int", "status: BatchStatus"], ["closeBatch: Void", "exportISO: File"], False),
                ]
            for ux, cname, attrs, meths, is_h in uml_defs:
                scene.add_uml_class(ux, 200.0, 320.0, 260.0, cname, attributes=attrs, methods=meths, is_hero=is_h, frame_id=frame_id)
            scene.add_arrow(420.0, 330.0, 560.0, 330.0, stroke=theme.connector, stroke_w=1.5, frame_id=frame_id)
            scene.add_arrow(880.0, 330.0, 1020.0, 330.0, stroke=theme.connector, stroke_w=1.5, frame_id=frame_id)

        # ── 12. DUAL_SPLIT (Bilateral Antes vs Después / Problema vs Solución)
        elif pattern == CompositionPattern.DUAL_SPLIT:
            scene.add_rect(60.0, 100.0, 630.0, 740.0, bg=theme.surface, stroke=theme.danger, stroke_w=1.5, stroke_style="dashed", roundness_type=3, frame_id=frame_id)
            scene.add_text(90.0, 140.0, "ESTADO ACTUAL / FRICCIÓN", font_size=13, font_family=theme.font_family, color=theme.danger, frame_id=frame_id)
            l0_desc = nodes[0].description if nodes and nodes[0].description else "Punto de partida"
            l1_desc = nodes[1].description if len(nodes) > 1 and nodes[1].description else "Restricción operativa"
            scene.add_quad_card(100.0, 220.0, 550.0, 160.0, labels[0] if len(labels) > 0 else "Monolito Acoplado", l0_desc, badge="FRICTION", bg=theme.surface_elevated, stroke=theme.danger, text_color=theme.text_main, frame_id=frame_id)
            scene.add_quad_card(100.0, 420.0, 550.0, 160.0, labels[1] if len(labels) > 1 else "Base de Datos Saturada", l1_desc, badge="BOTTLENECK", bg=theme.surface_elevated, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)

            scene.add_rect(750.0, 100.0, 630.0, 740.0, bg=theme.surface_elevated, stroke=theme.accent, stroke_w=2.0, roundness_type=3, frame_id=frame_id)
            scene.add_text(780.0, 140.0, "ESTADO OBJETIVO / PROPUESTA", font_size=13, font_family=theme.font_family, color=theme.accent, frame_id=frame_id)
            r0_desc = nodes[2].description if len(nodes) > 2 and nodes[2].description else "Arquitectura desacoplada"
            r1_desc = nodes[3].description if len(nodes) > 3 and nodes[3].description else "Escalabilidad y resiliencia"
            scene.add_quad_card(790.0, 220.0, 550.0, 160.0, labels[2] if len(labels) > 2 else "Microservicios Autónomos", r0_desc, badge="SOLUTION", is_hero=True, bg=theme.surface, stroke=theme.accent, text_color=theme.text_main, frame_id=frame_id)
            scene.add_quad_card(790.0, 420.0, 550.0, 160.0, labels[3] if len(labels) > 3 else "Bases de Datos Políglotas", r1_desc, badge="RESILIENCE", bg=theme.surface, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)

            scene.add_arrow(690.0, 450.0, 750.0, 450.0, stroke=theme.accent, stroke_w=2.5, frame_id=frame_id)

        # ── 13. HIERARCHICAL_TREE (Árbol de arriba a abajo) ────────────────────
        elif pattern == CompositionPattern.HIERARCHICAL_TREE:
            tree_labels = labels if nodes else ["Sistema Raíz", "Rama A", "Rama B", "Hoja A1", "Hoja A2", "Hoja B1", "Hoja B2"]
            root_lbl = tree_labels[0]
            # Nivel 0 (Raíz)
            scene.add_quad_card(
                560.0, 100.0, 320.0, 110.0,
                root_lbl, "Nivel Principal",
                badge="ROOT", is_hero=True,
                bg=theme.surface_elevated, stroke=theme.accent, text_color=theme.text_main,
                frame_id=frame_id,
            )
            branches = tree_labels[1:3] if len(tree_labels) > 1 else ["Rama A", "Rama B"]
            branch_x = [260.0, 900.0] if len(branches) >= 2 else [580.0]
            for bi, b_lbl in enumerate(branches):
                bx = branch_x[bi]
                scene.add_quad_card(
                    bx, 300.0, 280.0, 110.0,
                    b_lbl, f"Subnivel {bi + 1}",
                    badge="BRANCH",
                    bg=theme.surface, stroke=theme.border, text_color=theme.text_main,
                    frame_id=frame_id,
                )
                scene.add_arrow(720.0, 210.0, bx + 140.0, 300.0, stroke=theme.accent, stroke_w=1.6, frame_id=frame_id)

            leaves = tree_labels[3:7]
            if not leaves and not nodes:
                leaves = ["Hoja A1", "Hoja A2", "Hoja B1", "Hoja B2"]
            leaf_x = [120.0, 400.0, 760.0, 1040.0]
            for li, l_lbl in enumerate(leaves):
                lx = leaf_x[li]
                parent_idx = 0 if (li < 2 or len(branches) < 2) else 1
                px = branch_x[parent_idx] + 140.0
                scene.add_quad_card(
                    lx, 500.0, 240.0, 100.0,
                    l_lbl, "Unidad / Detalle",
                    badge="LEAF",
                    bg=theme.surface, stroke=theme.border, text_color=theme.text_main,
                    frame_id=frame_id,
                )
                scene.add_arrow(px, 410.0, lx + 120.0, 500.0, stroke=theme.neutral, stroke_w=1.3, frame_id=frame_id)

        # ── 14. TIMELINE_ROADMAP (Espina cronológica con hitos alternos) ──────
        elif pattern == CompositionPattern.TIMELINE_ROADMAP:
            scene.add_line(100.0, 450.0, 1340.0, 450.0, stroke=theme.accent, stroke_w=3.0, frame_id=frame_id)
            m_labels = labels[:4] if len(labels) >= 2 else ["Q1: MVP", "Q2: Alpha", "Q3: Beta", "Q4: GA Launch"]
            step_x = (1040.0 / max(1, len(m_labels) - 1)) if len(m_labels) > 1 else 300.0
            for i, ml in enumerate(m_labels):
                mx = 140.0 + i * min(320.0, step_x)
                is_top = (i % 2 == 0)
                my = 220.0 if is_top else 520.0
                scene.add_ellipse(mx + 90.0, 442.0, 16.0, 16.0, bg=theme.accent, stroke=theme.background, stroke_w=2.0, frame_id=frame_id)
                scene.add_line(mx + 98.0, 442.0 if is_top else 458.0, mx + 98.0, my + (120.0 if is_top else 0.0), stroke=theme.neutral, stroke_w=1.2, dashed=True, frame_id=frame_id)
                scene.add_quad_card(mx, my, 220.0, 120.0, ml, f"Entregable #{i+1}", badge=f"FASE {i+1}", is_hero=(i == 0), bg=theme.surface_elevated if i == 0 else theme.surface, stroke=theme.accent if i == 0 else theme.border, text_color=theme.text_main, frame_id=frame_id)

        # ── 15. LAYERED_ARCHITECTURE (Capas horizontales dinámicas) ────────────
        elif pattern == CompositionPattern.LAYERED_ARCHITECTURE:
            if not nodes:
                tiers = ["1. CAPA CLIENTE / CANALES", "2. INGRESS & SEGURIDAD", "3. CORE MICROSERVICIOS", "4. PERSISTENCIA & EVENTOS"]
                for i, tname in enumerate(tiers):
                    ty = 100.0 + i * 200.0
                    scene.add_rect(60.0, ty, 1320.0, 170.0, bg=theme.surface_elevated if i == 2 else theme.surface, stroke=theme.accent if i == 2 else theme.border, stroke_w=1.8 if i == 2 else 1.2, roundness_type=3, frame_id=frame_id)
                    scene.add_text(80.0, ty + 20.0, tname, font_size=13, font_family=theme.font_family, color=theme.accent if i == 2 else theme.text_muted, frame_id=frame_id)

                    if i == 0:
                        scene.add_actor_node(300.0, ty + 52.0, 240.0, 95.0, "Web Portal", "HTTPS / Client", icon=_brand_ico("Web Portal", "", "browser") or "browser", bg=theme.surface, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)
                        scene.add_actor_node(800.0, ty + 52.0, 240.0, 95.0, "Mobile App", "iOS / Android", icon=_brand_ico("Mobile App", "", "phone") or "phone", bg=theme.surface, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)
                    elif i == 1:
                        scene.add_security_barrier(240.0, ty + 48.0, 400.0, 102.0, "Cloudflare WAF", ["DDoS", "TLS 1.3"], icon=_brand_ico("Cloudflare WAF", "", "shield") or "shield", bg=theme.surface, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)
                        scene.add_quad_card(740.0, ty + 52.0, 360.0, 95.0, "Envoy API Gateway", "JWT Auth & Routing", badge="INGRESS", icon=_brand_ico("Envoy API Gateway", "", "gateway"), bg=theme.surface_elevated, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)
                    elif i == 2:
                        scene.add_quad_card(200.0, ty + 52.0, 280.0, 95.0, "Payment Service", "Saga Orchestration", badge="SERVICE", icon=_brand_ico("Payment Service"), is_hero=True, bg=theme.surface_elevated, stroke=theme.accent, text_color=theme.text_main, frame_id=frame_id)
                        scene.add_quad_card(540.0, ty + 52.0, 280.0, 95.0, "Accounts Engine", "Balance Management", badge="SERVICE", icon=_brand_ico("Accounts Engine"), bg=theme.surface, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)
                        scene.add_quad_card(880.0, ty + 52.0, 280.0, 95.0, "Notification Worker", "Email & Push", badge="ASYNC", icon=_brand_ico("Notification Worker"), bg=theme.surface, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)
                    elif i == 3:
                        scene.add_database_cylinder(240.0, ty + 56.0, 300.0, 100.0, "Aurora PostgreSQL", "ACID Master-Replica", icon=_brand_ico("Aurora PostgreSQL", "", "database") or "database", bg=theme.surface_elevated, stroke=theme.accent, text_color=theme.text_main, frame_id=frame_id)
                        scene.add_streaming_pipe(600.0, ty + 56.0, 300.0, 95.0, "Kafka Event Bus", ["events.tx.v1"], icon=_brand_ico("Kafka Event Bus", "", "queue") or "queue", bg=theme.surface, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)
                        scene.add_database_cylinder(960.0, ty + 56.0, 300.0, 100.0, "Redis Cache", "Sub-ms Session Store", icon=_brand_ico("Redis Cache", "", "redis") or "redis", bg=theme.surface, stroke=theme.border, text_color=theme.text_main, frame_id=frame_id)

                    if i < len(tiers) - 1:
                        scene.add_arrow(720.0, ty + 170.0, 720.0, ty + 200.0, stroke=theme.accent if i == 1 else theme.connector, stroke_w=1.8, frame_id=frame_id)
            else:
                # Agrupar nodos reales extraídos del prompt sin inyectar nombres bancarios ajenos
                t_actors = [n for n in nodes if n.node_type.value == "actor"]
                t_sec = [n for n in nodes if n.node_type.value == "security_gate"]
                t_data = [n for n in nodes if n.node_type.value in ("database", "queue")]
                used_set = set(id(x) for x in (t_actors + t_sec + t_data))
                t_core = [n for n in nodes if id(n) not in used_set]

                active_tiers = []
                if t_actors:
                    active_tiers.append(("CAPA DE CANALES & ACTORES", t_actors, False))
                if t_sec:
                    active_tiers.append(("CAPA DE SEGURIDAD & CONTROL", t_sec, False))
                if t_core:
                    active_tiers.append(("CAPA DE PROCESOS & SERVICIOS CORE", t_core, True))
                if t_data:
                    active_tiers.append(("CAPA DE DATOS, FLUJOS & PERSISTENCIA", t_data, False))

                if len(active_tiers) == 1 and len(nodes) >= 4:
                    mid = max(2, len(nodes) // 2)
                    active_tiers = [
                        ("1. ENTRADA & PROCESAMIENTO INICIAL", nodes[:mid], False),
                        ("2. RESULTADO, CONTROL & PERSISTENCIA", nodes[mid:], True),
                    ]

                cur_ty = 100.0
                for ti, (tname, t_nodes, is_core_tier) in enumerate(active_tiers):
                    per_row = 4 if len(t_nodes) >= 4 else max(1, len(t_nodes))
                    rows_needed = max(1, (len(t_nodes) + 3) // 4)
                    tier_has_hero = is_core_tier or any(nd.is_hero for nd in t_nodes)
                    tier_h = 56.0 + rows_needed * 134.0
                    scene.add_rect(60.0, cur_ty, 1320.0, tier_h, bg=theme.surface_elevated if tier_has_hero else theme.surface, stroke=theme.accent if tier_has_hero else theme.border, stroke_w=1.8 if tier_has_hero else 1.2, roundness_type=3, frame_id=frame_id)
                    scene.add_text(84.0, cur_ty + 18.0, f"{ti + 1}. {tname}", font_size=13, font_family=theme.font_family, color=theme.accent if tier_has_hero else theme.text_muted, frame_id=frame_id)

                    row_start_y = cur_ty + 52.0
                    for r_idx in range(rows_needed):
                        row_slice = t_nodes[r_idx * 4:(r_idx + 1) * 4]
                        n_r = len(row_slice)
                        gap = 28.0
                        avail_w = 1260.0 - (n_r - 1) * gap
                        cw = min(360.0, avail_w / n_r)
                        total_row_w = n_r * cw + (n_r - 1) * gap
                        start_x = 60.0 + (1320.0 - total_row_w) * 0.5
                        ry = row_start_y + r_idx * 134.0

                        for ci, nd in enumerate(row_slice):
                            cx_box = start_x + ci * (cw + gap)
                            nd_desc = nd.description or "Módulo del dominio"
                            nd_ico = _brand_ico(nd.label, nd_desc)
                            nt = nd.node_type.value
                            if nt == "actor":
                                scene.add_actor_node(cx_box, ry + 4.0, cw, 102.0, nd.label, nd_desc, icon=nd_ico or "user", is_hero=nd.is_hero, bg=theme.surface, stroke=theme.accent if nd.is_hero else theme.border, text_color=theme.text_main, frame_id=frame_id)
                            elif nt == "security_gate":
                                sec_items = nd.tech_tags[:2] if nd.tech_tags else [nd_desc[:30]]
                                scene.add_security_barrier(cx_box, ry + 4.0, cw, 106.0, nd.label, sec_items, icon=nd_ico or "shield", bg=theme.surface, stroke=theme.accent if nd.is_hero else theme.border, text_color=theme.text_main, frame_id=frame_id)
                            elif nt == "database":
                                scene.add_database_cylinder(cx_box, ry + 12.0, cw, 102.0, nd.label, nd_desc, icon=nd_ico or "database", bg=theme.surface_elevated if nd.is_hero else theme.surface, stroke=theme.accent if nd.is_hero else theme.border, text_color=theme.text_main, is_hero=nd.is_hero, frame_id=frame_id)
                            elif nt == "queue":
                                scene.add_streaming_pipe(cx_box, ry + 6.0, cw, 102.0, nd.label, nd.tech_tags[:2] or [nd_desc[:30]], icon=nd_ico or "queue", bg=theme.surface, stroke=theme.secondary, text_color=theme.text_main, frame_id=frame_id)
                            else:
                                scene.add_quad_card(cx_box, ry + 4.0, cw, 106.0, nd.label, nd_desc, badge="CORE" if nd.is_hero else nt.upper(), icon=nd_ico, is_hero=nd.is_hero, bg=theme.surface_elevated if nd.is_hero else theme.surface, stroke=theme.accent if nd.is_hero else theme.border, text_color=theme.text_main, frame_id=frame_id)

                    if ti < len(active_tiers) - 1:
                        scene.add_arrow(720.0, cur_ty + tier_h, 720.0, cur_ty + tier_h + 36.0, stroke=theme.accent if tier_has_hero else theme.connector, stroke_w=1.8, frame_id=frame_id)
                    cur_ty += tier_h + 36.0

        # ── 16. PIPELINE_FLOW (Secuencia horizontal con wrapping real) ──────────
        elif pattern == CompositionPattern.PIPELINE_FLOW:
            if nodes:
                stage_objs = nodes[:8]
                stages = [(nd.label, nd.description or "", nd.is_hero) for nd in stage_objs]
            else:
                stages = [(s, "", i == 2) for i, s in enumerate(["1. Ingesta", "2. Validación", "3. Transformación", "4. Enriquecimiento", "5. Destino"])]
            per_row = min(len(stages), 5 if len(stages) > 5 else len(stages))
            rows = (len(stages) + per_row - 1) // per_row
            prev_row_end: Optional[tuple] = None
            for r_idx in range(rows):
                chunk = stages[r_idx * per_row:(r_idx + 1) * per_row]
                gap_x = 40.0
                pw = (1320.0 - (len(chunk) - 1) * gap_x) / len(chunk)
                ry = 220.0 if rows > 1 else 320.0
                ry = ry + r_idx * 290.0
                for ci, (stg, stg_desc, is_h) in enumerate(chunk):
                    g_idx = r_idx * per_row + ci
                    sx = 60.0 + ci * (pw + gap_x)
                    is_mid = is_h or (not any(x[2] for x in stages) and g_idx == min(2, len(stages) // 2))
                    scene.add_rect(sx, ry, pw, 220.0, bg=theme.surface_elevated if is_mid else theme.surface, stroke=theme.accent if is_mid else theme.border, stroke_w=1.8 if is_mid else 1.2, roundness_type=3, frame_id=frame_id)
                    scene.add_text(sx + 16.0, ry + 20.0, f"FASE {g_idx+1:02d}", font_size=10, font_family=theme.font_family, color=theme.accent if is_mid else theme.text_muted, frame_id=frame_id)
                    wrapped_title = _wrap_text(stg, max(90.0, pw - 32.0), 12)
                    t_el = scene.add_text(sx + 16.0, ry + 54.0, wrapped_title, font_size=12, font_family=theme.font_family, color=theme.text_main, frame_id=frame_id)
                    t_el["width"] = max(80.0, pw - 32.0)
                    if stg_desc:
                        wrapped_desc = _wrap_text(stg_desc, max(90.0, pw - 32.0), 10)
                        d_el = scene.add_text(sx + 16.0, ry + 118.0, wrapped_desc, font_size=10, font_family=theme.font_family, color=theme.text_muted, frame_id=frame_id)
                        d_el["width"] = max(80.0, pw - 32.0)
                    if ci < len(chunk) - 1:
                        scene.add_arrow(sx + pw, ry + 110.0, sx + pw + gap_x, ry + 110.0, stroke=theme.accent if (g_idx == 0 or is_mid) else theme.connector, stroke_w=2.0, frame_id=frame_id)
                if prev_row_end is not None and chunk:
                    scene.add_arrow(prev_row_end[0], prev_row_end[1], 60.0 + pw * 0.5, ry, stroke=theme.accent, stroke_w=1.8, orthogonal=True, track_y=ry - 35.0, frame_id=frame_id)
                if chunk:
                    last_sx = 60.0 + (len(chunk) - 1) * (pw + gap_x)
                    prev_row_end = (last_sx + pw * 0.5, ry + 220.0)

        # ── DEFAULT FALLBACK (Layout Solver Declarativo) ──────────────────────
        else:
            algo = cls._PATTERNS.get(pattern, cls._PATTERNS[CompositionPattern.LAYERED_ARCHITECTURE]).layout_algorithm
            solver = LayoutSolver(algorithm=algo, origin_x=80.0, origin_y=100.0)
            for i, node in enumerate(nodes):
                solver.add_node(node.id, node.label, is_hero=node.is_hero, layer_index=node.layer_index, shape=node.node_type.value)
            for r in content.relationships:
                solver.connect(r.source_id, r.target_id, label=r.label)
            solver.render_to_scene(scene, frame_id=frame_id, theme=theme)
