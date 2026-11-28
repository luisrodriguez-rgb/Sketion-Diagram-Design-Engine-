"""
Sketion Declarative Layout Solver (v11.0)
Motor geométrico multi-algorítmico para posicionamiento automático de nodos y contenedores.
Soporta: Hierarchical (DAG), Radial, Layered, Tree, Matrix, Timeline, Swimlane y Network Mesh.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple, Union
from enum import Enum
import math

from .ports import NodeBoundary, PortPosition
from .manhattan_router import ManhattanRouter, RoutingContext, RoutedPath
from render.excalidraw_builder import ExcalidrawScene


class LayoutAlgorithm(Enum):
    HIERARCHICAL = "hierarchical"
    RADIAL = "radial"
    LAYERED = "layered"
    TREE = "tree"
    MATRIX = "matrix"
    TIMELINE = "timeline"
    SWIMLANE = "swimlane"
    NETWORK = "network"
    BOARD = "board"
    DASHBOARD = "dashboard"
    STORYBOARD = "storyboard"
    FREEFORM = "freeform"

    # ── 9 Arquetipos Canónicos (Español / Alias Oficiales) ──
    MATRIZ = "matrix"
    FLUJO = "swimlane"
    RED = "network"
    CEREBRO = "radial"
    ARBOL = "tree"


@dataclass
class LayoutNode:
    """Nodo declarativo en el grafo del LayoutSolver."""
    id: str
    label: str
    role: str = "service"
    shape: str = "card"
    width: float = 240.0
    height: float = 110.0
    layer_index: int = 0
    group: Optional[str] = None
    is_hero: bool = False
    badge: Optional[str] = None
    icon: Optional[str] = None
    image: Optional[str] = None
    description: str = ""
    properties: Dict[str, Any] = field(default_factory=dict)
    
    # Coordenadas resueltas por el solver
    x: float = 0.0
    y: float = 0.0

    @property
    def boundary(self) -> NodeBoundary:
        return NodeBoundary(self.x, self.y, self.width, self.height, self.id, self.label, self.role)


@dataclass
class LayoutEdge:
    """Relación o conector declarativo entre dos nodos."""
    source_id: str
    target_id: str
    relation_type: str = "sync"
    label: Optional[str] = None
    bidirectional: bool = False


class LayoutSolver:
    """Solver geométrico multi-algorítmico para diagramación técnica sin coordenadas fijas."""

    def __init__(self,
                 algorithm: Union[str, LayoutAlgorithm] = LayoutAlgorithm.HIERARCHICAL,
                 direction: str = "LR",
                 origin_x: float = 80.0,
                 origin_y: float = 100.0,
                 spacing_x: float = 120.0,
                 spacing_y: float = 90.0,
                 canvas_width: float = 1440.0,
                 canvas_height: float = 900.0):
        if isinstance(algorithm, str):
            clean = algorithm.lower().strip()
            if clean in ["matriz", "matrix", "swot", "lean_canvas", "rice", "eisenhower", "2x2"]:
                self.algorithm = LayoutAlgorithm.MATRIX
            elif clean in ["board", "kanban", "scrum", "sales_pipeline"]:
                self.algorithm = LayoutAlgorithm.BOARD
            elif clean in ["flujo", "flow", "swimlane", "journey", "user_journey", "sop", "pipeline"]:
                self.algorithm = LayoutAlgorithm.SWIMLANE
            elif clean in ["timeline", "roadmap", "gantt", "cronograma"]:
                self.algorithm = LayoutAlgorithm.TIMELINE
            elif clean in ["red", "network", "cloud", "mesh", "microservices", "rag_systems"]:
                self.algorithm = LayoutAlgorithm.NETWORK
            elif clean in ["dashboard", "kpis", "metrics", "financial_metrics", "operations"]:
                self.algorithm = LayoutAlgorithm.DASHBOARD
            elif clean in ["cerebro", "radial", "mind_map", "mindmap", "empathy_map", "hub_spoke"]:
                self.algorithm = LayoutAlgorithm.RADIAL
            elif clean in ["arbol", "tree", "organigrama", "hierarchy", "taxonomy", "wbs"]:
                self.algorithm = LayoutAlgorithm.TREE
            elif clean in ["storyboard", "slides", "presentation", "narrative_board"]:
                self.algorithm = LayoutAlgorithm.STORYBOARD
            else:
                try:
                    self.algorithm = LayoutAlgorithm(clean)
                except ValueError:
                    self.algorithm = LayoutAlgorithm.HIERARCHICAL
        else:
            self.algorithm = algorithm
        self.direction = direction.upper()
        self.origin_x = origin_x
        self.origin_y = origin_y
        self.spacing_x = spacing_x
        self.spacing_y = spacing_y
        self.canvas_width = canvas_width
        self.canvas_height = canvas_height
        
        self.nodes: Dict[str, LayoutNode] = {}
        self.edges: List[LayoutEdge] = []
        self.groups: Dict[str, List[str]] = {}
        self._computed_lanes: List[Tuple[str, float, float, float, float]] = []

    def add_node(self,
                 node_id: str,
                 label: str,
                 role: str = "service",
                 shape: str = "card",
                 width: float = 240.0,
                 height: float = 110.0,
                 layer_index: int = 0,
                 group: Optional[str] = None,
                 is_hero: bool = False,
                 badge: Optional[str] = None,
                 description: str = "",
                 icon: Optional[str] = None,
                 image: Optional[str] = None,
                 properties: Optional[Dict[str, Any]] = None) -> LayoutNode:
        """Añade un nodo declarativo al solver."""
        node = LayoutNode(
            id=node_id,
            label=label,
            role=role,
            shape=shape,
            width=width,
            height=height,
            layer_index=layer_index,
            group=group,
            is_hero=is_hero,
            badge=badge,
            icon=icon,
            image=image,
            description=description,
            properties=dict(properties or {})
        )
        self.nodes[node_id] = node
        if group:
            if group not in self.groups:
                self.groups[group] = []
            self.groups[group].append(node_id)
        return node

    def connect(self, source_id: str, target_id: str, relation_type: str = "sync", label: Optional[str] = None, bidirectional: bool = False):
        """Añade una conexión entre nodos."""
        self.edges.append(LayoutEdge(source_id, target_id, relation_type, label, bidirectional))

    def solve(self):
        """Ejecuta el algoritmo de distribución espacial seleccionado."""
        self._computed_lanes = []
        if self.algorithm in [LayoutAlgorithm.HIERARCHICAL, LayoutAlgorithm.LAYERED]:
            self._solve_hierarchical()
        elif self.algorithm == LayoutAlgorithm.RADIAL:
            self._solve_radial()
        elif self.algorithm == LayoutAlgorithm.TREE:
            self._solve_tree()
        elif self.algorithm == LayoutAlgorithm.MATRIX:
            self._solve_matrix()
        elif self.algorithm == LayoutAlgorithm.TIMELINE:
            self._solve_timeline()
        elif self.algorithm == LayoutAlgorithm.SWIMLANE:
            self._solve_swimlane()
        elif self.algorithm == LayoutAlgorithm.NETWORK:
            self._solve_network()
        elif self.algorithm == LayoutAlgorithm.BOARD:
            self._solve_board()
        elif self.algorithm == LayoutAlgorithm.DASHBOARD:
            self._solve_dashboard()
        elif self.algorithm == LayoutAlgorithm.STORYBOARD:
            self._solve_storyboard()
        else:
            self._solve_hierarchical()

    def _compute_automatic_layers(self):
        """
        Calcula automáticamente la estratificación por capas (Layering Sugiyama)
        utilizando ordenamiento topológico y detección/ruptura de ciclos (DFS Back-Edge Detection).
        Solo se ejecuta si todos los nodos tienen layer_index == 0 y existen aristas declaradas.
        """
        if not self.nodes or not self.edges:
            return

        # Si el usuario ya asignó capas distintas manualmente, respetar su diseño
        explicit_layers = {n.layer_index for n in self.nodes.values()}
        if len(explicit_layers) > 1 or (0 not in explicit_layers):
            return

        # 1. Construir grafo de adyacencia
        adj: Dict[str, List[str]] = {nid: [] for nid in self.nodes}
        in_degree: Dict[str, int] = {nid: 0 for nid in self.nodes}

        for edge in self.edges:
            if edge.source_id in adj and edge.target_id in adj:
                adj[edge.source_id].append(edge.target_id)

        # 2. Romper ciclos mediante DFS (eliminar aristas hacia atrás / back-edges para el cálculo)
        visited: Dict[str, int] = {nid: 0 for nid in self.nodes}  # 0=unvisited, 1=visiting, 2=visited
        dag_adj: Dict[str, List[str]] = {nid: [] for nid in self.nodes}

        def dfs_break_cycles(u: str):
            visited[u] = 1
            for v in adj[u]:
                if visited[v] == 1:
                    # Ciclo detectado (back-edge): omitir en dag_adj para evitar ciclos en layering
                    continue
                dag_adj[u].append(v)
                in_degree[v] += 1
                if visited[v] == 0:
                    dfs_break_cycles(v)
            visited[u] = 2

        for nid in self.nodes:
            if visited[nid] == 0:
                dfs_break_cycles(nid)

        # 3. Asignación de capas por camino más largo (Longest Path Layering)
        queue = [nid for nid in self.nodes if in_degree[nid] == 0]
        layer_map: Dict[str, int] = {nid: 0 for nid in self.nodes}

        while queue:
            u = queue.pop(0)
            u_layer = layer_map[u]
            for v in dag_adj[u]:
                if u_layer + 1 > layer_map[v]:
                    layer_map[v] = u_layer + 1
                in_degree[v] -= 1
                if in_degree[v] == 0:
                    queue.append(v)

        # Asignar capas calculadas a los nodos
        for nid, layer in layer_map.items():
            self.nodes[nid].layer_index = layer

    def _solve_hierarchical(self):
        """Distribución en capas ordenadas (Sugiyama DAG) horizontal o vertical."""
        # Computar capas automáticas si no fueron especificadas
        self._compute_automatic_layers()

        # Agrupar nodos por layer_index
        layers: Dict[int, List[LayoutNode]] = {}
        for node in self.nodes.values():
            l_idx = node.layer_index
            if l_idx not in layers:
                layers[l_idx] = []
            layers[l_idx].append(node)

        sorted_layers = sorted(layers.keys())

        if self.direction == "LR":
            curr_x = self.origin_x
            for l_idx in sorted_layers:
                layer_nodes = layers[l_idx]
                max_w = max((n.width for n in layer_nodes), default=240.0)
                total_h = sum(n.height for n in layer_nodes) + (len(layer_nodes) - 1) * self.spacing_y
                start_y = max(self.origin_y, (self.canvas_height - total_h) * 0.5)

                curr_y = start_y
                for n in layer_nodes:
                    n.x = curr_x
                    n.y = curr_y
                    curr_y += n.height + self.spacing_y

                curr_x += max_w + self.spacing_x
        else:  # TB (Top to Bottom)
            curr_y = self.origin_y
            for l_idx in sorted_layers:
                layer_nodes = layers[l_idx]
                max_h = max((n.height for n in layer_nodes), default=110.0)
                total_w = sum(n.width for n in layer_nodes) + (len(layer_nodes) - 1) * self.spacing_x
                start_x = max(self.origin_x, (self.canvas_width - total_w) * 0.5)

                curr_x = start_x
                for n in layer_nodes:
                    n.x = curr_x
                    n.y = curr_y
                    curr_x += n.width + self.spacing_x

                curr_y += max_h + self.spacing_y

    def _solve_radial(self):
        """Distribución angular polar alrededor de un nodo central (Hub)."""
        node_list = list(self.nodes.values())
        if not node_list:
            return

        # El primer nodo o el marcado como hero es el centro
        center_node = next((n for n in node_list if n.is_hero), node_list[0])
        cx = self.origin_x + (self.canvas_width - self.origin_x * 2) * 0.5
        cy = self.origin_y + (self.canvas_height - self.origin_y * 2) * 0.5

        center_node.x = cx - center_node.width * 0.5
        center_node.y = cy - center_node.height * 0.5

        outer_nodes = [n for n in node_list if n.id != center_node.id]
        n_outer = len(outer_nodes)
        if n_outer == 0:
            return

        radius = min(self.canvas_width, self.canvas_height) * 0.35
        for i, n in enumerate(outer_nodes):
            angle = (i * 2.0 * math.pi / n_outer) - (math.pi / 2.0)
            nx = cx + radius * math.cos(angle) - n.width * 0.5
            ny = cy + radius * math.sin(angle) - n.height * 0.5
            n.x = nx
            n.y = ny

    def _solve_tree(self):
        """Distribución en árbol jerárquico estricto."""
        # Top-down tree
        self.direction = "TB"
        self._solve_hierarchical()

    def _solve_matrix(self):
        """Distribución en matriz de cuadrículas regulares (ej. 2x2, 3x3)."""
        node_list = list(self.nodes.values())
        n = len(node_list)
        if n == 0:
            return

        cols = 2 if n <= 4 else 3
        cell_w = (self.canvas_width - self.origin_x * 2 - (cols - 1) * self.spacing_x) / cols
        
        for i, node in enumerate(node_list):
            c = i % cols
            r = i // cols
            node.width = min(node.width, cell_w)
            node.x = self.origin_x + c * (cell_w + self.spacing_x)
            node.y = self.origin_y + r * (node.height + self.spacing_y)

    def _solve_timeline(self):
        """Distribución horizontal secuencial para líneas de tiempo y pipelines."""
        node_list = list(self.nodes.values())
        if not node_list:
            return

        curr_x = self.origin_x
        fixed_y = self.origin_y + 80.0
        for node in node_list:
            node.x = curr_x
            node.y = fixed_y
            curr_x += node.width + self.spacing_x

    def _solve_swimlane(self):
        """Distribución real en carriles funcionales horizontales (Swimlanes)."""
        node_list = list(self.nodes.values())
        if not node_list:
            return

        order_index = {n.id: i for i, n in enumerate(node_list)}
        lanes_map: Dict[str, List[LayoutNode]] = {}
        for n in node_list:
            g_name = (n.group or "").strip() or f"CARRIL {n.layer_index + 1}"
            lanes_map.setdefault(g_name, []).append(n)

        lane_header_w = 180.0
        lane_pad_x = 36.0
        lane_pad_y = 32.0
        lane_gap = 40.0
        step_gap = max(150.0, self.spacing_x * 1.25)
        lane_left = self.origin_x
        content_start_x = lane_left + lane_header_w + lane_pad_x

        raw_lanes: List[Tuple[str, float, float, float, float]] = []
        curr_y = self.origin_y
        max_content_right = content_start_x + 320.0

        for g_name, lane_nodes in lanes_map.items():
            # Ordenar nodos dentro del carril según su avance de etapa o inserción
            lane_nodes.sort(key=lambda n: (n.layer_index, order_index[n.id]))
            max_h = max((n.height for n in lane_nodes), default=110.0)
            lane_h = max_h + lane_pad_y * 2.0

            curr_x = content_start_x + lane_nodes[0].layer_index * (220.0 * 0.25) if len(lanes_map) > 1 and all(n.layer_index > 0 for n in lane_nodes) and len(lane_nodes) == 1 else content_start_x
            for n in lane_nodes:
                n.x = curr_x
                n.y = curr_y + (lane_h - n.height) * 0.5
                curr_x += n.width + step_gap
            lane_right = curr_x - step_gap + lane_pad_x
            max_content_right = max(max_content_right, lane_right)
            raw_lanes.append((g_name, lane_left, curr_y, max_content_right - lane_left, lane_h))
            curr_y += lane_h + lane_gap

        uniform_w = max(560.0, max_content_right - lane_left)
        self._computed_lanes = [(name, lx, ly, uniform_w, lh) for name, lx, ly, _, lh in raw_lanes]

    def _solve_network(self):
        """Distribución en malla escalonada multifila sin colisiones ni colapso circular."""
        node_list = list(self.nodes.values())
        n_total = len(node_list)
        if n_total == 0:
            return

        # Priorizar nodos Hero hacia el centro visual de la malla
        hero_nodes = [n for n in node_list if n.is_hero]
        other_nodes = [n for n in node_list if not n.is_hero]
        ordered = list(other_nodes)
        if hero_nodes:
            mid_idx = len(ordered) // 2
            ordered[mid_idx:mid_idx] = hero_nodes

        cols = 2 if n_total <= 4 else (3 if n_total <= 9 else 4)
        max_w = max((n.width for n in ordered), default=240.0)
        max_h = max((n.height for n in ordered), default=110.0)
        col_step = max_w + self.spacing_x
        row_step = max_h + self.spacing_y

        for idx, node in enumerate(ordered):
            r = idx // cols
            c = idx % cols
            stagger_x = 0.35 * col_step if (r % 2 == 1 and n_total > cols) else 0.0
            node.x = self.origin_x + c * col_step + stagger_x
            node.y = self.origin_y + r * row_step

    def _solve_board(self):
        """Distribución en columnas verticales paralelas (Kanban / Board)."""
        node_list = list(self.nodes.values())
        if not node_list:
            return
        cols: Dict[int, List[LayoutNode]] = {}
        for i, n in enumerate(node_list):
            c_idx = n.layer_index if n.layer_index > 0 else (i % 4)
            if c_idx not in cols:
                cols[c_idx] = []
            cols[c_idx].append(n)

        sorted_cols = sorted(cols.keys())
        col_w = (self.canvas_width - self.origin_x * 2 - (len(sorted_cols) - 1) * self.spacing_x) / max(1, len(sorted_cols))

        for c_order, c_key in enumerate(sorted_cols):
            cx = self.origin_x + c_order * (col_w + self.spacing_x)
            cy = self.origin_y
            for n in cols[c_key]:
                n.width = min(n.width, col_w)
                n.x = cx
                n.y = cy
                cy += n.height + self.spacing_y * 0.4

    def _solve_dashboard(self):
        """Distribución en Dashboard (KPI chips en fila superior y paneles operativos abajo)."""
        node_list = list(self.nodes.values())
        if not node_list:
            return
        hero_nodes = [n for n in node_list if n.is_hero]
        other_nodes = [n for n in node_list if not n.is_hero]

        if hero_nodes:
            chip_w = (self.canvas_width - self.origin_x * 2 - (len(hero_nodes) - 1) * 20.0) / len(hero_nodes)
            for i, hn in enumerate(hero_nodes):
                hn.width = chip_w
                hn.x = self.origin_x + i * (chip_w + 20.0)
                hn.y = self.origin_y
            start_other_y = self.origin_y + 140.0
        else:
            start_other_y = self.origin_y

        cols = 2
        col_w = (self.canvas_width - self.origin_x * 2 - self.spacing_x) / cols
        for i, on in enumerate(other_nodes):
            c = i % cols
            r = i // cols
            on.width = min(on.width, col_w)
            on.x = self.origin_x + c * (col_w + self.spacing_x)
            on.y = start_other_y + r * (on.height + self.spacing_y)

    def _solve_storyboard(self):
        """Distribución en marcos secuenciales horizontales tipo Slide."""
        node_list = list(self.nodes.values())
        if not node_list:
            return
        n_cnt = len(node_list)
        slide_w = (self.canvas_width - self.origin_x * 2 - (n_cnt - 1) * 24.0) / max(1, n_cnt)
        for i, n in enumerate(node_list):
            n.width = slide_w
            n.x = self.origin_x + i * (slide_w + 24.0)
            n.y = self.origin_y

    @staticmethod
    def _resolve_palette(theme: Optional[Any]) -> Optional[Any]:
        """Normaliza VisualStyleType, StyleDefinition o SemanticColorRole a paleta semántica."""
        if theme is None:
            return None
        if hasattr(theme, "accent") and hasattr(theme, "surface") and hasattr(theme, "text_main"):
            return theme
        if hasattr(theme, "palette"):
            return theme.palette
        try:
            from design.theme_engine import ThemeEngine, VisualStyleType
            if isinstance(theme, VisualStyleType):
                return ThemeEngine.get_palette(theme)
            if isinstance(theme, str):
                return ThemeEngine.get_palette(VisualStyleType(theme))
        except Exception:
            pass
        return None

    def render_to_scene(self, scene: ExcalidrawScene, frame_id: Optional[str] = None, theme: Optional[Any] = None) -> List[RoutedPath]:
        """
        Ejecuta el layout solver, coloca los nodos en la escena y enruta todas las conexiones
        usando el ManhattanRouter sin colisiones. Respeta carriles Swimlane y paleta ThemeEngine.
        """
        self.solve()
        palette = self._resolve_palette(theme)

        def _is_gray(col: Optional[str]) -> bool:
            s = str(col or "").strip().lstrip("#")
            if len(s) == 3:
                s = "".join(c * 2 for c in s)
            return len(s) == 6 and s[0:2].lower() == s[2:4].lower() == s[4:6].lower()

        is_mono_palette = bool(
            palette
            and _is_gray(getattr(palette, "accent", ""))
            and _is_gray(getattr(palette, "border", ""))
            and _is_gray(getattr(palette, "surface", ""))
        )
        prev_mono = getattr(scene, "monochrome", False)
        if is_mono_palette:
            scene.monochrome = True

        try:
            # 0. Si hay carriles Swimlane calculados, dibujar sus contenedores ANTES de nodos y conectores
            if self._computed_lanes:
                for idx, (lane_name, lx, ly, lw, lh) in enumerate(self._computed_lanes):
                    track_bg = (palette.surface if idx % 2 == 1 else palette.background) if palette else ("#F8FAFC" if idx % 2 == 1 else "#FFFFFF")
                    track_stroke = palette.border if palette else "#CBD5E1"
                    hdr_bg = palette.surface_elevated if palette else "#F1F5F9"
                    hdr_text = palette.accent if palette else "#334155"
                    scene.add_rect(lx, ly, lw, lh, bg=track_bg, stroke=track_stroke, stroke_w=1.2, stroke_style="dashed", roundness_type=3, frame_id=frame_id)
                    scene.add_rect(lx, ly, 180.0, lh, bg=hdr_bg, stroke=track_stroke, stroke_w=1.2, roundness_type=3, frame_id=frame_id)
                    lbl = scene.add_text(lx + 14.0, ly + (lh * 0.5) - 9.0, lane_name.upper()[:24], font_size=11, font_family=3, color=hdr_text, align="center", frame_id=frame_id)
                    lbl["width"] = 152.0

            # 1. Configurar contexto de enrutamiento y registrar obstáculos
            router = ManhattanRouter()
            for node in self.nodes.values():
                router.add_obstacle(node.boundary)

            # 2. Renderizar nodos según su forma declarada y paleta
            for node in self.nodes.values():
                self._render_node_shape(scene, node, frame_id, palette=palette)

            # 3. Enrutar y renderizar conexiones ortogonales
            routed_paths: List[RoutedPath] = []
            default_stroke = palette.connector if palette else "#0F172A"
            hero_stroke = palette.accent if palette else "#B91C1C"
            pill_bg = palette.surface_elevated if palette else "#FFFFFF"
            pill_stroke = palette.border if palette else "#CCCCCC"
            pill_text = palette.text_muted if palette else "#475569"

            for edge in self.edges:
                if edge.source_id not in self.nodes or edge.target_id not in self.nodes:
                    continue

                src_node = self.nodes[edge.source_id]
                tgt_node = self.nodes[edge.target_id]

                path = router.route(
                    src_node.boundary,
                    tgt_node.boundary,
                    relation_type=edge.relation_type,
                    label=edge.label
                )
                routed_paths.append(path)

                # Dibujar la ruta en la escena como polilínea unificada multipunto
                pts = path.points
                stroke_color = hero_stroke if edge.relation_type == "critical" or src_node.is_hero else default_stroke
                stroke_w = 2.0 if edge.relation_type == "critical" else 1.5
                if len(pts) >= 2:
                    arrow_el = scene.add_arrow(pts[0][0], pts[0][1], pts[-1][0], pts[-1][1], stroke=stroke_color, stroke_w=stroke_w, frame_id=frame_id)
                    ox, oy = pts[0][0], pts[0][1]
                    rel_pts = [[p[0] - ox, p[1] - oy] for p in pts]
                    arrow_el["points"] = rel_pts
                    arrow_el["width"] = max(1.0, max(abs(rp[0]) for rp in rel_pts))
                    arrow_el["height"] = max(1.0, max(abs(rp[1]) for rp in rel_pts))

                # Dibujar pastilla de etiqueta si existe
                if path.label and path.label_point:
                    lx, ly = path.label_point
                    label_w = min(160.0, max(60.0, len(path.label) * 8.0 + 20.0))
                    scene.add_rect(lx - label_w * 0.5, ly - 12.0, label_w, 24.0, bg=pill_bg, stroke=pill_stroke, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
                    scene.add_text(lx - label_w * 0.5 + 8.0, ly - 7.0, path.label, font_size=9, font_family=3, color=pill_text, frame_id=frame_id)

            return routed_paths
        finally:
            scene.monochrome = prev_mono

    def _render_node_shape(self, scene: ExcalidrawScene, node: LayoutNode, frame_id: Optional[str], palette: Optional[Any] = None):
        """Renderiza la forma geométrica adecuada según el tipo de nodo y tema."""
        s = node.shape.lower()
        bg = (palette.surface_elevated if node.is_hero else palette.surface) if palette else None
        stroke = (palette.accent if node.is_hero else palette.border) if palette else None
        text_col = palette.text_main if palette else None
        props = node.properties or {}

        eff_icon = node.image or node.icon
        if not eff_icon:
            try:
                from visual_intelligence.brand_registry import BrandRegistry
                brand = BrandRegistry.match_brand(node.label) or BrandRegistry.match_brand(node.description)
                if brand:
                    eff_icon = BrandRegistry.resolve_brand_icon(brand)
            except Exception:
                eff_icon = None

        if s == "database" or "db" in s:
            scene.add_database_cylinder(
                node.x, node.y, node.width, node.height, node.label, node.description,
                is_hero=node.is_hero,
                bg=bg or "#EFF6FF",
                stroke=stroke or "#2563EB",
                text_color=text_col,
                icon=eff_icon or "database",
                frame_id=frame_id,
            )
        elif s == "queue" or s == "pipe" or "stream" in s:
            scene.add_streaming_pipe(
                node.x, node.y, node.width, node.height, node.label,
                [node.description] if node.description else [],
                is_hero=node.is_hero,
                bg=bg or "#EEF2FF",
                stroke=stroke or "#4F46E5",
                text_color=text_col,
                icon=eff_icon or "queue",
                frame_id=frame_id,
            )
        elif s == "actor" or s == "user":
            scene.add_actor_node(
                node.x, node.y, node.width, node.height, node.label, node.description,
                icon=eff_icon or "user",
                is_hero=node.is_hero,
                bg=bg or "#FFFFFF",
                stroke=stroke or "#94A3B8",
                text_color=text_col,
                frame_id=frame_id,
            )
        elif s == "security" or s == "waf" or s == "security_gate":
            scene.add_security_barrier(
                node.x, node.y, node.width, node.height, node.label,
                [node.description] if node.description else [],
                badge=node.badge or "SECURITY",
                bg=bg or "#F8FAFC",
                stroke=stroke or "#64748B",
                text_color=text_col,
                icon=eff_icon or "shield",
                frame_id=frame_id,
            )
        elif s in ("diamond", "decision"):
            d_bg = bg or ("#FFF5F2" if node.is_hero else "#FFFBEB")
            d_stroke = stroke or ("#D93829" if node.is_hero else "#D97706")
            d_text = text_col or ("#991B1B" if node.is_hero else "#92400E")
            scene.add_diamond(node.x, node.y, node.width, node.height, bg=d_bg, stroke=d_stroke, stroke_w=1.8, frame_id=frame_id)
            lbl_elem = scene.add_text(node.x + 12.0, node.y + node.height * 0.5 - 8.0, node.label, font_size=12, font_family=2, color=d_text, align="center", frame_id=frame_id)
            lbl_elem["width"] = max(40.0, node.width - 24.0)
        elif s in ("hexagon", "microservice"):
            scene.add_hexagon_node(
                node.x, node.y, node.width, node.height, node.label, node.description,
                badge=node.badge or "MICROSERVICE",
                icon=eff_icon,
                is_hero=node.is_hero,
                bg=bg or "#FFFFFF",
                stroke=stroke or "#2563EB",
                text_color=text_col,
                frame_id=frame_id,
            )
        elif s == "cloud":
            scene.add_cloud_node(
                node.x, node.y, node.width, node.height, node.label, node.description,
                badge=node.badge or "CLOUD",
                icon=eff_icon,
                is_hero=node.is_hero,
                bg=bg or "#F0F9FF",
                stroke=stroke or "#0284C7",
                text_color=text_col,
                frame_id=frame_id,
            )
        elif s in ("document", "doc"):
            scene.add_document_node(
                node.x, node.y, node.width, node.height, node.label, node.description,
                badge=node.badge or "DOCUMENT",
                icon=eff_icon,
                is_hero=node.is_hero,
                bg=bg or "#FFFBEB",
                stroke=stroke or "#D97706",
                text_color=text_col,
                frame_id=frame_id,
            )
        elif s in ("folder", "package"):
            scene.add_folder_node(
                node.x, node.y, node.width, node.height, node.label, node.description,
                badge=node.badge or "PACKAGE",
                icon=eff_icon,
                is_hero=node.is_hero,
                bg=bg or "#F8FAFC",
                stroke=stroke or "#475569",
                text_color=text_col,
                frame_id=frame_id,
            )
        elif s in ("browser", "mobile", "mockup"):
            dev_type = "mobile" if "mobile" in s else str(props.get("device", "browser"))
            scene.add_device_mockup(
                node.x, node.y, node.width, node.height, node.label, node.description,
                device=dev_type,
                screen_items=props.get("screen_items"),
                icon=eff_icon,
                is_hero=node.is_hero,
                bg=bg or "#FFFFFF",
                stroke=stroke or "#334155",
                text_color=text_col,
                frame_id=frame_id,
            )
        elif s in ("kpi", "sparkline"):
            scene.add_kpi_sparkline_card(
                node.x, node.y, node.width, node.height, node.label,
                value=str(props.get("value", node.description or "99.9%")),
                delta=str(props.get("delta", "+4.2%")),
                trend=props.get("trend"),
                badge=node.badge or "KPI",
                is_hero=node.is_hero,
                bg=bg or "#FFFFFF",
                stroke=stroke or "#059669",
                text_color=text_col,
                frame_id=frame_id,
            )
        elif s in ("uml", "uml_class"):
            scene.add_uml_class(
                node.x, node.y, node.width, node.height, node.label,
                stereotype=str(props.get("stereotype", node.badge or "")),
                attributes=props.get("attributes") or ([node.description] if node.description else None),
                methods=props.get("methods"),
                is_hero=node.is_hero,
                frame_id=frame_id,
            )
        elif s in ("code", "code_block"):
            scene.add_code_block(
                node.x, node.y, node.width, node.height, node.label,
                code_lines=props.get("code_lines") or ([node.description] if node.description else ["pass"]),
                lang=str(props.get("lang", node.badge or "PYTHON")),
                is_dark=bool(props.get("is_dark", True)),
                frame_id=frame_id,
            )
        elif s in ("k8s", "k8s_node"):
            scene.add_k8s_node(
                node.x, node.y, node.width, node.height, node.label,
                role=node.description or "Worker Node",
                pods=props.get("pods"),
                is_hero=node.is_hero,
                frame_id=frame_id,
            )
        elif s == "callout":
            scene.add_callout_pin(
                node.x, node.y,
                number=props.get("number", 1),
                text=node.label,
                bg=bg or "#FEF3C7",
                stroke=stroke or "#D97706",
                text_color=text_col,
                frame_id=frame_id,
            )
        else:
            # Card estándar o hero
            scene.add_quad_card(
                node.x, node.y, node.width, node.height,
                node.label, node.description,
                badge=node.badge or node.role.upper(),
                icon=eff_icon,
                bg=bg or "#FFFFFF",
                stroke=stroke or "#0C0C0C",
                text_color=text_col or "#0F172A",
                is_hero=node.is_hero,
                frame_id=frame_id
            )
