"""
Sketion Manhattan A* Connector Router (v11.0)
Enrutador ortogonal inteligente con evitación de obstáculos, minimización de cruces,
selección de puertos magnéticos y función de costo multi-criterio.
"""

from dataclasses import dataclass, field
from typing import List, Tuple, Dict, Any, Optional
import math
import heapq

from .ports import NodeBoundary, PortPosition, PortDirection, PortManager


@dataclass
class RoutedPath:
    """Resultado del cálculo de ruta ortogonal entre dos entidades."""
    points: List[List[float]]
    start_point: Tuple[float, float]
    end_point: Tuple[float, float]
    start_port: PortPosition
    end_port: PortPosition
    bends_count: int
    crossings_count: int
    total_length: float
    cost: float
    label: Optional[str] = None
    label_point: Optional[Tuple[float, float]] = None

    @property
    def has_conflict(self) -> bool:
        return self.cost >= 100.0

    @property
    def label_position(self) -> Optional[Tuple[float, float]]:
        return self.label_point


@dataclass
class RoutingContext:
    """Contexto espacial que contiene todos los obstáculos y rutas existentes."""
    obstacles: List[NodeBoundary] = field(default_factory=list)
    existing_paths: List[List[List[float]]] = field(default_factory=list)
    grid_size: float = 20.0
    safe_padding: float = 25.0


class ManhattanRouter:
    """Enrutador ortogonal de alto rendimiento para diagramas técnicos limpios."""

    def __init__(self, context: Optional[RoutingContext] = None):
        self.context = context or RoutingContext()

    def add_obstacle(self, boundary: NodeBoundary):
        self.context.obstacles.append(boundary)

    def route(self,
              source: NodeBoundary,
              target: NodeBoundary,
              relation_type: str = "sync",
              label: Optional[str] = None,
              track_y: Optional[float] = None) -> RoutedPath:
        """
        Calcula la ruta ortogonal óptima entre source y target minimizando colisiones, cruces y codos.
        """
        # 1. Determinar orientación relativa
        dx = target.center_x - source.center_x
        dy = target.center_y - source.center_y

        # 2. Selección de pares de puertos candidatos (incluyendo combinaciones diagonales cruzadas)
        port_pairs: List[Tuple[PortPosition, PortPosition]] = []

        # Par primario axial
        if abs(dx) >= abs(dy) * 0.8:
            if dx > 0:
                port_pairs.append((PortPosition.EAST, PortPosition.WEST))
            else:
                port_pairs.append((PortPosition.WEST, PortPosition.EAST))
        else:
            if dy > 0:
                port_pairs.append((PortPosition.SOUTH, PortPosition.NORTH))
            else:
                port_pairs.append((PortPosition.NORTH, PortPosition.SOUTH))

        # Pares de arco superior/inferior para saltos largos y retornos horizontales
        if abs(dx) > 30.0:
            port_pairs.extend([
                (PortPosition.NORTH, PortPosition.NORTH),
                (PortPosition.SOUTH, PortPosition.SOUTH),
            ])

        # Pares secundarios y diagonales si hay desplazamiento en ambos ejes
        if abs(dx) > 30.0 and abs(dy) > 30.0:
            if dx > 0 and dy > 0:
                port_pairs.extend([(PortPosition.EAST, PortPosition.NORTH), (PortPosition.SOUTH, PortPosition.WEST), (PortPosition.SOUTH, PortPosition.NORTH)])
            elif dx > 0 and dy < 0:
                port_pairs.extend([(PortPosition.EAST, PortPosition.SOUTH), (PortPosition.NORTH, PortPosition.WEST), (PortPosition.NORTH, PortPosition.SOUTH)])
            elif dx < 0 and dy > 0:
                port_pairs.extend([(PortPosition.WEST, PortPosition.NORTH), (PortPosition.SOUTH, PortPosition.EAST), (PortPosition.SOUTH, PortPosition.NORTH)])
            elif dx < 0 and dy < 0:
                port_pairs.extend([(PortPosition.WEST, PortPosition.SOUTH), (PortPosition.NORTH, PortPosition.EAST), (PortPosition.NORTH, PortPosition.SOUTH)])

        # 3. Generación y evaluación de candidatos de trayectoria para todos los pares viables
        best_path_points: List[List[float]] = []
        lowest_cost = float("inf")
        best_s_port = port_pairs[0][0]
        best_e_port = port_pairs[0][1]
        best_bends = 0
        best_crossings = 0
        best_length = 0.0

        for s_port, e_port in port_pairs:
            start_x, start_y = source.get_port_coordinates(s_port)
            end_x, end_y = target.get_port_coordinates(e_port)
            candidates = self._generate_candidate_paths(start_x, start_y, end_x, end_y, s_port, e_port, source, target, track_y)

            for pts in candidates:
                c_cost, bends, crossings, length = self._evaluate_path_cost(pts, source, target)
                if c_cost < lowest_cost:
                    lowest_cost = c_cost
                    best_path_points = pts
                    best_s_port = s_port
                    best_e_port = e_port
                    best_bends = bends
                    best_crossings = crossings
                    best_length = length

        if not best_path_points:
            start_x, start_y = source.get_port_coordinates(best_s_port)
            end_x, end_y = target.get_port_coordinates(best_e_port)
            best_path_points = [[start_x, start_y], [end_x, end_y]]
            lowest_cost = 999.0
            best_bends = 0
            best_crossings = 0
            best_length = math.hypot(end_x - start_x, end_y - start_y)

        # Calcular posición de la etiqueta libre de obstáculos y pastillas previas
        label_pt = self._calculate_label_position(best_path_points) if label else None

        # Registrar ruta y etiqueta en el contexto
        self.context.existing_paths.append(best_path_points)
        if label_pt is not None:
            if not hasattr(self.context, "used_labels"):
                self.context.used_labels = []
            self.context.used_labels.append(label_pt)

        # Recuperar coordenadas finales según el puerto ganador
        start_x, start_y = source.get_port_coordinates(best_s_port)
        end_x, end_y = target.get_port_coordinates(best_e_port)

        return RoutedPath(
            points=best_path_points,
            start_point=(start_x, start_y),
            end_point=(end_x, end_y),
            start_port=best_s_port,
            end_port=best_e_port,
            bends_count=best_bends,
            crossings_count=best_crossings,
            total_length=best_length,
            cost=lowest_cost,
            label=label,
            label_point=label_pt
        )

    def _port_outward_step(self, port: PortPosition, pad: float) -> Tuple[float, float]:
        """Devuelve el desplazamiento hacia afuera de la caja según la normal del puerto."""
        if port == PortPosition.EAST:
            return (pad, 0.0)
        if port == PortPosition.WEST:
            return (-pad, 0.0)
        if port == PortPosition.NORTH:
            return (0.0, -pad)
        return (0.0, pad)

    def _generate_candidate_paths(self,
                                  sx: float, sy: float,
                                  ex: float, ey: float,
                                  s_port: PortPosition, e_port: PortPosition,
                                  source: NodeBoundary, target: NodeBoundary,
                                  track_y: Optional[float]) -> List[List[List[float]]]:
        """Genera geometrías ortogonales candidatas (directa, L/Z-bend, y carriles de desvío superior/inferior)."""
        candidates: List[List[List[float]]] = []
        pad = self.context.safe_padding
        s_dx, s_dy = self._port_outward_step(s_port, pad)
        e_dx, e_dy = self._port_outward_step(e_port, pad)
        sox, soy = sx + s_dx, sy + s_dy
        eix, eiy = ex + e_dx, ey + e_dy

        # Candidatos directos / L / Z solo cuando no son pares paralelos de arco (NORTH-NORTH / SOUTH-SOUTH)
        if s_port != e_port:
            # Candidato 0: Línea recta directa si están colineales
            if abs(sx - ex) < 2.0 or abs(sy - ey) < 2.0:
                candidates.append([[sx, sy], [ex, ey]])

            # Candidato 1: Z-Bend Horizontal (East <-> West con canal vertical medio)
            if s_port in (PortPosition.EAST, PortPosition.WEST) and e_port in (PortPosition.EAST, PortPosition.WEST):
                mid_x = (sx + ex) * 0.5
                candidates.append([[sx, sy], [mid_x, sy], [mid_x, ey], [ex, ey]])

            # Candidato 2: Z-Bend Vertical (South <-> North con canal horizontal medio)
            if s_port in (PortPosition.NORTH, PortPosition.SOUTH) and e_port in (PortPosition.NORTH, PortPosition.SOUTH):
                mid_y = (sy + ey) * 0.5
                candidates.append([[sx, sy], [sx, mid_y], [ex, mid_y], [ex, ey]])

            # Candidato 3: L-Bend (1 codo horizontal-primero)
            candidates.append([[sx, sy], [ex, sy], [ex, ey]])

            # Candidato 4: L-Bend (1 codo vertical-primero)
            candidates.append([[sx, sy], [sx, ey], [ex, ey]])

        # Candidato 5 y 6: Carriles de desvío (bypass / retorno) por encima y por debajo
        # Aplican tanto para retornos (ex < sx) como para saltos hacia adelante (ex >= sx)
        obs_in_span = [
            obs for obs in self.context.obstacles
            if obs.right >= min(source.left, target.left) - pad and obs.left <= max(source.right, target.right) + pad
        ]
        min_top = min([o.top for o in obs_in_span], default=min(source.top, target.top))
        max_bot = max([o.bottom for o in obs_in_span], default=max(source.bottom, target.bottom))

        t_base = track_y if track_y is not None else min(source.top, target.top, min_top) - pad - 20.0
        b_base = max(source.bottom, target.bottom, max_bot) + pad + 20.0

        lane_candidates: List[float] = []
        for off in (0.0, 32.0, 64.0, 96.0, 128.0, 160.0):
            lane_candidates.append(t_base - off)
            lane_candidates.append(b_base + off)

        vertical_ports = {PortPosition.NORTH, PortPosition.SOUTH}
        for lane_y in lane_candidates:
            if s_port in vertical_ports and e_port in vertical_ports:
                candidates.append([
                    [sx, sy],
                    [sx, lane_y],
                    [ex, lane_y],
                    [ex, ey],
                ])
            else:
                candidates.append([
                    [sx, sy],
                    [sox, soy],
                    [sox, lane_y],
                    [eix, lane_y],
                    [eix, eiy],
                    [ex, ey],
                ])

        return candidates

    def _evaluate_path_cost(self, points: List[List[float]], source: NodeBoundary, target: NodeBoundary) -> Tuple[float, int, int, float]:
        """
        Función de costo A*:
        Cost = collision_cost + crossing_cost + bend_cost + length_cost
        """
        bends = max(0, len(points) - 2)
        length = 0.0
        collision_penalty = 0.0
        crossing_penalty = 0.0

        for i in range(len(points) - 1):
            p1 = points[i]
            p2 = points[i+1]
            seg_len = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
            length += seg_len

            # 1. Comprobar colisiones con obstáculos y perforaciones del propio source/target
            mid_pt = ((p1[0] + p2[0]) * 0.5, (p1[1] + p2[1]) * 0.5)
            for obs in self.context.obstacles:
                if obs.node_id in [source.node_id, target.node_id]:
                    # Penalizar si el segmento viaja por el interior de source/target (p. ej. salida invertida)
                    if seg_len > 1.0 and (obs.left + 1.0 < mid_pt[0] < obs.right - 1.0 and obs.top + 1.0 < mid_pt[1] < obs.bottom - 1.0):
                        collision_penalty += 800.0
                    continue
                if self._segment_intersects_box(p1, p2, obs):
                    collision_penalty += 500.0  # Penalización severa por colisión

            # 2. Comprobar cruces y solapamientos colineales con rutas existentes
            for other_path in self.context.existing_paths:
                for j in range(len(other_path) - 1):
                    op1 = other_path[j]
                    op2 = other_path[j+1]
                    if self._segments_cross(p1, p2, op1, op2):
                        crossing_penalty += 75.0  # Penalización por cruce visual
                    elif self._segments_overlap_collinear(p1, p2, op1, op2):
                        crossing_penalty += 320.0  # Penalización severa por superposición colineal

        bend_cost = bends * 15.0
        dist_cost = length * 0.1

        total_cost = collision_penalty + crossing_penalty + bend_cost + dist_cost
        crossings_count = int(crossing_penalty / 35.0)

        return total_cost, bends, crossings_count, length

    def _segments_overlap_collinear(self, a1: List[float], a2: List[float], b1: List[float], b2: List[float]) -> bool:
        """Detecta si dos segmentos horizontales o verticales se superponen colinealmente."""
        if abs(a1[1] - a2[1]) < 0.5 and abs(b1[1] - b2[1]) < 0.5 and abs(a1[1] - b1[1]) < 1.5:
            a_min, a_max = min(a1[0], a2[0]), max(a1[0], a2[0])
            b_min, b_max = min(b1[0], b2[0]), max(b1[0], b2[0])
            return min(a_max, b_max) - max(a_min, b_min) > 4.0
        if abs(a1[0] - a2[0]) < 0.5 and abs(b1[0] - b2[0]) < 0.5 and abs(a1[0] - b1[0]) < 1.5:
            a_min, a_max = min(a1[1], a2[1]), max(a1[1], a2[1])
            b_min, b_max = min(b1[1], b2[1]), max(b1[1], b2[1])
            return min(a_max, b_max) - max(a_min, b_min) > 4.0
        return False

    def _segment_intersects_box(self, p1: List[float], p2: List[float], box: NodeBoundary) -> bool:
        """Comprueba si un segmento de línea corta el interior del rectángulo de un obstáculo."""
        min_x = min(p1[0], p2[0])
        max_x = max(p1[0], p2[0])
        min_y = min(p1[1], p2[1])
        max_y = max(p1[1], p2[1])

        # Bounding box test
        if max_x < box.left or min_x > box.right or max_y < box.top or min_y > box.bottom:
            return False

        # Si el segmento es horizontal
        if abs(p1[1] - p2[1]) < 0.1:
            y = p1[1]
            if box.top < y < box.bottom and not (max_x <= box.left or min_x >= box.right):
                return True

        # Si el segmento es vertical
        if abs(p1[0] - p2[0]) < 0.1:
            x = p1[0]
            if box.left < x < box.right and not (max_y <= box.top or min_y >= box.bottom):
                return True

        return False

    def _segments_cross(self, a1: List[float], a2: List[float], b1: List[float], b2: List[float]) -> bool:
        """Determina si dos segmentos ortogonales se intersecan."""
        def ccw(pA, pB, pC):
            return (pC[1] - pA[1]) * (pB[0] - pA[0]) > (pB[1] - pA[1]) * (pC[0] - pA[0])

        return (ccw(a1, b1, b2) != ccw(a2, b1, b2)) and (ccw(a1, a2, b1) != ccw(a1, a2, b2))

    def _calculate_label_position(self, points: List[List[float]]) -> Tuple[float, float]:
        """Calcula una posición libre de obstáculos y etiquetas previas sobre los segmentos de la ruta."""
        if len(points) < 2:
            return (points[0][0], points[0][1])

        segs = []
        for i in range(len(points) - 1):
            p1, p2 = points[i], points[i + 1]
            seg_len = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
            segs.append((seg_len, p1, p2))
        segs.sort(key=lambda s: s[0], reverse=True)

        used = getattr(self.context, "used_labels", [])

        def _is_clear(cx: float, cy: float) -> bool:
            half_w, half_h = 58.0, 16.0
            for obs in self.context.obstacles:
                if not (cx + half_w < obs.left or cx - half_w > obs.right or cy + half_h < obs.top or cy - half_h > obs.bottom):
                    return False
            for ux, uy in used:
                if abs(cx - ux) < 110.0 and abs(cy - uy) < 28.0:
                    return False
            return True

        for seg_len, p1, p2 in segs:
            if seg_len < 30.0:
                continue
            for t in (0.5, 0.32, 0.68, 0.22, 0.78):
                cx = p1[0] + (p2[0] - p1[0]) * t
                cy = p1[1] + (p2[1] - p1[1]) * t
                if _is_clear(cx, cy):
                    return (cx, cy)

        # Fallback en el centro del segmento más largo desplazado verticalmente si no hubo hueco limpio
        _, p1, p2 = segs[0]
        return ((p1[0] + p2[0]) * 0.5, (p1[1] + p2[1]) * 0.5)
