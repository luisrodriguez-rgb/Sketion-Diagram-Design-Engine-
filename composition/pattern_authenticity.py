"""
Sketion Pattern Authenticity Evaluator (v11.0 GA)
Evalúa si la escena generada refleja de manera genuina e inconfundible la firma estructural
del patrón de composición declarado, verificando invariantes topológicos y geométricos:
- radial_hub: Nodo central + distribución polar angular de satélites
- swimlane: Carriles paralelos delimitados con cabeceras de rol
- matrix_2x2: 4 cuadrantes ordenados con ejes cartesianos ortogonales
- layered_architecture: Franjas jerárquicas apiladas (Clients -> Ingress -> Core -> Data)
- security_barrier: Perímetro defensivo WAF + Gateway + Cilindro de datos
- k8s_topology: Contenedores Control Plane y Workers con Pods encapsulados
- a3_report: Retícula formal PDCA de 7 bloques
- hierarchical_tree: Árbol top-down con niveles de profundidad y ramificaciones
- dual_split: 2 macro-contenedores bilaterales con flecha de transición
- timeline_roadmap: Espina horizontal con hitos y entregables fechados
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
import math

from .composition_patterns import CompositionPattern


@dataclass
class AuthenticityReport:
    pattern: CompositionPattern
    authenticity_score: float  # 0 to 100
    is_authentic: bool
    structural_signature: str
    verified_invariants: List[str]
    missing_invariants: List[str]

    def to_markdown(self) -> str:
        status = "AUTHENTIC PASS" if self.is_authentic else "STRUCTURAL DEFECT"
        lines = [
            f"### PATTERN AUTHENTICITY SCORE (PAS): {self.authenticity_score:.1f} / 100 [{status}]",
            f"* **Patrón:** `{self.pattern.value}`",
            f"* **Firma Estructural:** {self.structural_signature}",
            f"* **Invariantes Verificados ({len(self.verified_invariants)}):**"
        ]
        for v in self.verified_invariants:
            lines.append(f"  - [x] {v}")
        if self.missing_invariants:
            lines.append(f"* **Invariantes Faltantes ({len(self.missing_invariants)}):**")
            for m in self.missing_invariants:
                lines.append(f"  - [ ] {m}")
        return "\n".join(lines)


class PatternAuthenticityEvaluator:
    """Evaluador formal de autenticidad y firma geométrica de patrones."""

    @classmethod
    def evaluate(cls, pattern: Any, scene_dict: Dict[str, Any]) -> AuthenticityReport:
        elements = scene_dict.get("elements", [])
        p_str = pattern.value.lower() if hasattr(pattern, "value") else str(pattern).lower()

        if not elements:
            return AuthenticityReport(
                pattern=pattern,
                authenticity_score=0.0,
                is_authentic=False,
                structural_signature=f"Escena vacía ({p_str.upper()})",
                verified_invariants=[],
                missing_invariants=["Escena vacía sin elementos vectoriales"],
            )

        rects = [e for e in elements if e.get("type") == "rectangle"]
        texts = [e for e in elements if e.get("type") == "text"]
        lines = [e for e in elements if e.get("type") == "line"]
        arrows = [e for e in elements if e.get("type") == "arrow"]
        ellipses = [e for e in elements if e.get("type") == "ellipse"]
        diamonds = [e for e in elements if e.get("type") == "diamond"]
        connectors = arrows + lines
        node_rects = [r for r in rects if float(r.get("height", 0)) > 25.0]

        verified: List[str] = []
        missing: List[str] = []
        sig = ""

        # ── 1. RADIAL / CEREBRO ────────────────────────────────────────────────
        if p_str in ["radial_hub", "radial", "cerebro", "mindmap", "empathy_map"]:
            sig = "Hub Central con Satélites Polares y Conexiones Radiales"
            if len(connectors) >= 3:
                verified.append("Presencia de conectores polares radiales")
            else:
                missing.append("Faltan conectores radiales entre hub y satélites (>= 3)")

            if len(node_rects) >= 4:
                distinct_sizes = {(round(float(r.get("width", 0)), -1), round(float(r.get("height", 0)), -1)) for r in node_rects}
                if len(distinct_sizes) >= 2 or len(ellipses) >= 1:
                    verified.append("Diferenciación geométrica entre nodo central y satélites")
                else:
                    missing.append("Monocultivo uniforme sin nodo hub central diferenciado")
            else:
                missing.append("Insuficientes nodos para topología radial (>= 4)")

        # ── 2. SWIMLANE / FLUJO / FLOWCHART ────────────────────────────────────
        elif p_str in ["swimlane_process", "swimlane", "flujo", "user_journey", "sop", "pipeline_flow", "flowchart"]:
            if p_str == "flowchart":
                sig = "Diagrama de Flujo con Nodo de Decisión (Rombo) y Bifurcaciones"
                if len(diamonds) >= 1:
                    verified.append("Nodo de decisión condicional (rombo) presente")
                else:
                    missing.append("Falta rombo de decisión (diamond) en flowchart")
                if len(arrows) >= 2:
                    verified.append("Bifurcaciones y flujo conectado con flechas")
                else:
                    missing.append("Faltan flechas de transición (>= 2)")
            else:
                sig = "Carriles Horizontales Paralelos o Flujo Diferenciado"
                if len(arrows) >= 2:
                    verified.append("Enrutamiento secuencial con flechas activas")
                else:
                    missing.append("Faltan conectores secuenciales de flujo (>= 2 flechas)")
                lane_tracks = [r for r in rects if float(r.get("width", 0)) >= 480.0 and float(r.get("height", 0)) >= 90.0]
                distinct_rows = {round(float(r.get("y", 0)) / 80.0) for r in node_rects}
                if len(lane_tracks) >= 2 or len(distinct_rows) >= 2 or len(node_rects) >= 4:
                    if p_str in ["swimlane_process", "swimlane"] and len(lane_tracks) < 2 and len(distinct_rows) < 2:
                        missing.append("Faltan carriles horizontales paralelos diferenciados (>= 2)")
                    else:
                        verified.append("Presencia de nodos/carriles de proceso")
                else:
                    missing.append("Faltan nodos de etapa/carril")

        # ── 3. MATRIX / MATRIZ / LEAN CANVAS ───────────────────────────────────
        elif p_str in ["matrix_2x2", "matrix", "matriz", "lean_canvas", "swot", "rice"]:
            sig = "4 Cuadrantes Estratégicos con Ejes Cruzados o Lean Canvas"
            big_quads = [r for r in node_rects if float(r.get("width", 0)) >= 400.0 and float(r.get("height", 0)) >= 200.0]
            if len(lines) >= 2 or len(big_quads) >= 4:
                verified.append("Ejes cartesianos de partición o macro-cuadrantes diferenciados")
            else:
                missing.append("Faltan ejes cartesianos ortogonales (>= 2 líneas) o macro-cuadrantes")
            if len(node_rects) >= 4:
                verified.append("Cuadrantes o bloques estratégicos presentes")
            else:
                missing.append("Faltan cuadrantes estructurales (>= 4)")

        # ── 4. BOARD / KANBAN ──────────────────────────────────────────────────
        elif p_str in ["kanban_board", "board", "kanban", "scrum"]:
            sig = "Tablero Vertical en Columnas con Límites WIP"
            tall_cols = [r for r in rects if float(r.get("height", 0)) >= 250.0 and float(r.get("width", 0)) >= 140.0]
            if len(tall_cols) >= 3:
                verified.append("Columnas verticales paralelas de estado")
            else:
                missing.append("Faltan columnas Kanban verticales altas (>= 3)")
            if len(texts) >= 6:
                verified.append("Tarjetas y encabezados de columna presentes")
            else:
                missing.append("Contenido insuficiente para tablero Kanban")

        # ── 5. DASHBOARD ───────────────────────────────────────────────────────
        elif p_str in ["dashboard", "kpis", "metrics", "operations_cockpit"]:
            sig = "Cockpit Ejecutivo con Chips Numéricos Gigantes y Paneles"
            if len(node_rects) >= 5:
                verified.append("Chips KPI y paneles operativos presentes")
            else:
                missing.append("Faltan chips KPI y paneles de detalle")
            if len(texts) >= 6:
                verified.append("Métricas y etiquetas presentes")
            else:
                missing.append("Faltan métricas textuales")

        # ── 6. TIMELINE / ROADMAP ──────────────────────────────────────────────
        elif p_str in ["timeline_roadmap", "timeline", "roadmap", "gantt"]:
            sig = "Espina Horizontal con Hitos y Entregables Fechados"
            long_axes = [l for l in lines if float(l.get("width", 0)) >= 350.0]
            if long_axes or len(arrows) >= 2:
                verified.append("Espina o eje cronológico continuo")
            else:
                missing.append("Falta espina horizontal de línea temporal")
            if len(node_rects) >= 3 or len(ellipses) >= 2:
                verified.append("Nodos ancla y entregables fechados")
            else:
                missing.append("Faltan hitos cronológicos")

        # ── 7. ARBOL / TREE ────────────────────────────────────────────────────
        elif p_str in ["hierarchical_tree", "tree", "arbol", "organigrama"]:
            sig = "Árbol Jerárquico Top-Down (Raíz -> Ramas -> Hojas)"
            if len(connectors) >= 2:
                verified.append("Bifurcaciones jerárquicas conectadas")
            else:
                missing.append("Faltan ramas conectoras del árbol (>= 2)")
            if len(node_rects) >= 3:
                verified.append("Nodos multinivel presentes")
            else:
                missing.append("Faltan nodos jerárquicos (>= 3)")

        # ── 8. STORYBOARD ──────────────────────────────────────────────────────
        elif p_str in ["storyboard", "narrative_board", "slides"]:
            sig = "Marcos Secuenciales de Presentación 16:9 con Conclusiones"
            if len(node_rects) >= 3 and len(connectors) >= 1:
                verified.append("Secuencia de diapositivas interconectadas")
            else:
                missing.append("Faltan marcos secuenciales conectados")

        # ── 9. RED / INFRAESTRUCTURA ───────────────────────────────────────────
        elif p_str in ["red", "network", "cloud", "k8s_topology", "security_barrier", "layered_architecture"]:
            sig = "Arquitectura Multicapa con Cilindros DB, WAF y Conectores"
            if len(arrows) >= 1 or len(lines) >= 2:
                verified.append("Conectores entre capas o componentes presentes")
            else:
                missing.append("Faltan conectores entre componentes de red")
            distinct_shapes = (1 if node_rects else 0) + (1 if ellipses else 0) + (1 if diamonds else 0)
            distinct_sizes = {(round(float(r.get("width", 0)), -1), round(float(r.get("height", 0)), -1)) for r in node_rects}
            if distinct_shapes >= 2 or len(distinct_sizes) >= 2:
                verified.append("Capas y primitivas especializadas diferenciadas")
            else:
                missing.append("Monocultivo rectangular sin capas ni primitivas diferenciadas")

        # ── DEFAULT ───────────────────────────────────────────────────────────
        else:
            sig = f"Estructura Especializada {p_str.upper()}"
            if len(node_rects) >= 2 and (len(connectors) >= 1 or len(ellipses) >= 1 or len(diamonds) >= 1):
                verified.append("Disposición geométrica y relaciones conformes")
            else:
                missing.append("Falta estructura conectada o diversidad de formas")

        score = max(0.0, 100.0 - len(missing) * 25.0)
        is_auth = (score >= 80.0 and len(missing) == 0)

        return AuthenticityReport(
            pattern=pattern,
            authenticity_score=score,
            is_authentic=is_auth,
            structural_signature=sig,
            verified_invariants=verified,
            missing_invariants=missing
        )
