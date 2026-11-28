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
    port_usage: Dict[Tuple[str, PortPosition], int] = field(default_factory=dict)
    used_labels: List[Tuple[float, float, float, float]] = field(default_factory=list)
    grid_size: float = 20.0
    safe_padding: float = 25.0


class ManhattanRouter:
    """Enrutador ortogonal de alto rendimiento para diagramas técnicos limpios."""

    def __init__(self, context: Optional[RoutingContext] = None):
        self.context = context or RoutingContext()

    def add_obstacle(self, boundary: NodeBoundary):
        self.context.obstacles.append(boundary)

    def _get_staggered_port(self, node: NodeBoundary, port: PortPosition, slot_idx: int) -> Tuple[float, float]:
        """Desplaza el anclaje sobre el borde del puerto cuando concurren múltiples aristas."""
        bx, by = node.get_port_coordinates(port)
        if slot_idx == 0:
            return (bx, by)
        offsets = (0.0, -22.0, 22.0, -44.0, 44.0, -66.0, 66.0, -88.0, 88.0)
        delta = offsets[slot_idx % len(offsets)]
        if port in (PortPosition.NORTH, PortPosition.SOUTH):
            nx = max(node.left + 16.0, min(node.right - 16.0, bx + delta))
            return (nx, by)
        ny = max(node.top + 16.0, min(node.bottom - 16.0, by + delta))
        return (bx, ny)

    def route(self,
              source: NodeBoundary,
              target: NodeBoundary,
              relation_type: str = "sync",
              label: Optional[str] = None,
              track_y: Optional[float] = None) -> RoutedPath:
        """
        Calcula la ruta ortogonal óptima entre source y target minimizando colisiones, cruces y codos.
        """
        dx = target.center_x - source.center_x
        dy = target.center_y - source.center_y

        port_pairs: List[Tuple[PortPosition, PortPosition]] = []
        if abs(dx) >= abs(dy) * 0.8:
            port_pairs.append((PortPosition.EAST, PortPosition.WEST) if dx > 0 else (PortPosition.WEST, PortPosition.EAST))
        else:
            port_pairs.append((PortPosition.SOUTH, PortPosition.NORTH) if dy > 0 else (PortPosition.NORTH, PortPosition.SOUTH))

        # Pares de arco y retorno en ambos ejes
        if abs(dx) > 20.0:
            port_pairs.extend([
                (PortPosition.NORTH, PortPosition.NORTH),
                (PortPosition.SOUTH, PortPosition.SOUTH),
            ])
        if abs(dy) > 20.0:
            port_pairs.extend([
                (PortPosition.EAST, PortPosition.EAST),
                (PortPosition.WEST, PortPosition.WEST),
            ])

        if abs(dx) > 20.0 and abs(dy) > 20.0:
            if dx > 0 and dy > 0:
                port_pairs.extend([(PortPosition.EAST, PortPosition.NORTH), (PortPosition.SOUTH, PortPosition.WEST), (PortPosition.SOUTH, PortPosition.NORTH)])
            elif dx > 0 and dy < 0:
                port_pairs.extend([(PortPosition.EAST, PortPosition.SOUTH), (PortPosition.NORTH, PortPosition.WEST), (PortPosition.NORTH, PortPosition.SOUTH)])
            elif dx < 0 and dy > 0:
                port_pairs.extend([(PortPosition.WEST, PortPosition.NORTH), (PortPosition.SOUTH, PortPosition.EAST), (PortPosition.SOUTH, PortPosition.NORTH)])
            elif dx < 0 and dy < 0:
                port_pairs.extend([(PortPosition.WEST, PortPosition.SOUTH), (PortPosition.NORTH, PortPosition.EAST), (PortPosition.NORTH, PortPosition.SOUTH)])

        # Deduplicar manteniendo prioridad
        seen_pairs = set()
        unique_pairs: List[Tuple[PortPosition, PortPosition]] = []
        for sp, ep in port_pairs:
            if (sp, ep) not in seen_pairs:
                seen_pairs.add((sp, ep))
                unique_pairs.append((sp, ep))

        best_path_points: List[List[float]] = []
        lowest_cost = float("inf")
        best_s_port = unique_pairs[0][0]
        best_e_port = unique_pairs[0][1]
        best_bends = 0
        best_crossings = 0
        best_length = 0.0

        for s_port, e_port in unique_pairs:
            s_slot = self.context.port_usage.get((source.node_id, s_port), 0)
            e_slot = self.context.port_usage.get((target.node_id, e_port), 0)
            s_slots = [s_slot] if s_slot == 0 else [s_slot, s_slot + 1]
            e_slots = [e_slot] if e_slot == 0 else [e_slot, e_slot + 1]
            for ss in s_slots:
                start_x, start_y = self._get_staggered_port(source, s_port, ss)
                for es in e_slots:
                    end_x, end_y = self._get_staggered_port(target, e_port, es)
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

        # Registrar ocupación de puertos antes de etiquetar
        self.context.port_usage[(source.node_id, best_s_port)] = self.context.port_usage.get((source.node_id, best_s_port), 0) + 1
        self.context.port_usage[(target.node_id, best_e_port)] = self.context.port_usage.get((target.node_id, best_e_port), 0) + 1

        label_pt = None
        if label:
            label_pt, lbl_box = self._calculate_label_position(best_path_points, label=label)
            self.context.used_labels.append(lbl_box)

        self.context.existing_paths.append(best_path_points)
        start_x, start_y = best_path_points[0][0], best_path_points[0][1]
        end_x, end_y = best_path_points[-1][0], best_path_points[-1][1]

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

        # Candidato 5 y 6: Carriles de desvío horizontales (lane_y) y corredores verticales (lane_x)
        obs_in_span = [
            obs for obs in self.context.obstacles
            if obs.right >= min(source.left, target.left) - pad and obs.left <= max(source.right, target.right) + pad
        ]
        min_top = min([o.top for o in obs_in_span], default=min(source.top, target.top))
        max_bot = max([o.bottom for o in obs_in_span], default=max(source.bottom, target.bottom))
        all_obs = self.context.obstacles or [source, target]
        min_left = min([o.left for o in all_obs], default=min(source.left, target.left))
        max_right = max([o.right for o in all_obs], default=max(source.right, target.right))

        t_base = track_y if track_y is not None else min(source.top, target.top, min_top) - pad - 18.0
        b_base = max(source.bottom, target.bottom, max_bot) + pad + 18.0

        lane_y_top = [t_base - off for off in (0.0, 26.0, 52.0, 78.0, 104.0, 130.0, 156.0, 182.0, 208.0, 234.0, 260.0, 286.0)]
        lane_y_bot = [b_base + off for off in (0.0, 26.0, 52.0, 78.0, 104.0, 130.0, 156.0, 182.0, 208.0, 234.0, 260.0, 286.0)]

        # Huecos claros entre filas horizontales de obstáculos
        y_edges = sorted({o.top for o in all_obs} | {o.bottom for o in all_obs})
        mid_gap_y: List[float] = []
        for idx_y in range(len(y_edges) - 1):
            gy_mid = (y_edges[idx_y] + y_edges[idx_y + 1]) * 0.5
            if y_edges[idx_y + 1] - y_edges[idx_y] >= 28.0:
                if not any(o.top < gy_mid < o.bottom for o in all_obs):
                    mid_gap_y.append(gy_mid)

        # Corredores verticales despejados (flancos y huecos entre columnas)
        lane_x_list: List[float] = []
        for off in (0.0, 28.0, 56.0, 84.0):
            lane_x_list.append(min_left - pad - off)
            lane_x_list.append(max_right + pad + off)
        x_edges = sorted({o.left for o in all_obs} | {o.right for o in all_obs})
        for idx_x in range(len(x_edges) - 1):
            gap_w = x_edges[idx_x + 1] - x_edges[idx_x]
            if gap_w >= 34.0:
                for frac in (0.5, 0.35, 0.65):
                    gx = x_edges[idx_x] + gap_w * frac
                    if not any(o.left < gx < o.right for o in all_obs):
                        lane_x_list.append(gx)

        vertical_ports = {PortPosition.NORTH, PortPosition.SOUTH}
        horizontal_ports = {PortPosition.EAST, PortPosition.WEST}

        for lane_y in lane_y_top + lane_y_bot + mid_gap_y:
            if s_port in vertical_ports and e_port in vertical_ports:
                s_ok = (s_port == PortPosition.NORTH and lane_y <= source.top) or (s_port == PortPosition.SOUTH and lane_y >= source.bottom)
                e_ok = (e_port == PortPosition.NORTH and lane_y <= target.top) or (e_port == PortPosition.SOUTH and lane_y >= target.bottom)
                if s_ok and e_ok:
                    candidates.append([[sx, sy], [sx, lane_y], [ex, lane_y], [ex, ey]])
            else:
                candidates.append([[sx, sy], [sox, soy], [sox, lane_y], [eix, lane_y], [eix, eiy], [ex, ey]])

        for lx in lane_x_list:
            if s_port in horizontal_ports and e_port in horizontal_ports:
                s_ok = (s_port == PortPosition.WEST and lx <= source.left) or (s_port == PortPosition.EAST and lx >= source.right)
                e_ok = (e_port == PortPosition.WEST and lx <= target.left) or (e_port == PortPosition.EAST and lx >= target.right)
                if s_ok and e_ok:
                    candidates.append([[sx, sy], [lx, sy], [lx, ey], [ex, ey]])
            elif s_port in vertical_ports and e_port in vertical_ports:
                candidates.append([[sx, sy], [sx, soy], [lx, soy], [lx, eiy], [ex, eiy], [ex, ey]])
            else:
                candidates.append([[sx, sy], [sox, soy], [lx, soy], [lx, eiy], [eix, eiy], [ex, ey]])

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

            # 1. Comprobar colisiones con obstáculos y perforaciones del interior de source/target
            for obs in self.context.obstacles:
                if obs.node_id in (source.node_id, target.node_id):
                    inner = NodeBoundary(
                        obs.x + 1.5,
                        obs.y + 1.5,
                        max(1.0, obs.width - 3.0),
                        max(1.0, obs.height - 3.0),
                        obs.node_id,
                    )
                    if seg_len > 1.0 and self._segment_intersects_box(p1, p2, inner):
                        collision_penalty += 1200.0
                    continue
                if self._segment_intersects_box(p1, p2, obs):
                    collision_penalty += 500.0

            # 2. Comprobar cruces y solapamientos colineales con rutas existentes
            for other_path in self.context.existing_paths:
                for j in range(len(other_path) - 1):
                    op1 = other_path[j]
                    op2 = other_path[j+1]
                    if self._segments_cross(p1, p2, op1, op2):
                        crossing_penalty += 75.0
                    elif self._segments_overlap_collinear(p1, p2, op1, op2):
                        crossing_penalty += 450.0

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

        if max_x < box.left or min_x > box.right or max_y < box.top or min_y > box.bottom:
            return False

        if abs(p1[1] - p2[1]) < 0.1:
            y = p1[1]
            if box.top < y < box.bottom and not (max_x <= box.left or min_x >= box.right):
                return True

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

    def _calculate_label_position(self, points: List[List[float]], label: str = "") -> Tuple[Tuple[float, float], Tuple[float, float, float, float]]:
        """Calcula una posición para la pastilla evitando obstáculos, otras pastillas y flechas cruzadas."""
        pill_w = min(160.0, max(60.0, len(label) * 8.0 + 20.0))
        hw = pill_w * 0.5 + 4.0
        hh = 13.0

        if len(points) < 2:
            c = (points[0][0], points[0][1])
            return c, (c[0], c[1], hw, hh)

        segs = []
        for i in range(len(points) - 1):
            p1, p2 = points[i], points[i + 1]
            seg_len = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
            segs.append((seg_len, p1, p2))
        segs.sort(key=lambda s: s[0], reverse=True)

        used = self.context.used_labels

        def _score_candidate(cx: float, cy: float, t_val: float, nudge: float) -> float:
            pen = abs(t_val - 0.5) * 12.0 + abs(nudge) * 0.8
            for obs in self.context.obstacles:
                if not (cx + hw <= obs.left or cx - hw >= obs.right or cy + hh <= obs.top or cy - hh >= obs.bottom):
                    pen += 20000.0
            for ux, uy, uhw, uhh in used:
                if not (cx + hw <= ux - uhw or cx - hw >= ux + uhw or cy + hh <= uy - uhh or cy - hh >= uy + uhh):
                    pen += 10000.0
            pill_box = NodeBoundary(cx - hw, cy - hh, hw * 2.0, hh * 2.0, "_pill")
            for opath in self.context.existing_paths:
                for k in range(len(opath) - 1):
                    if self._segment_intersects_box(opath[k], opath[k + 1], pill_box):
                        pen += 400.0
                        break
            return pen

        best_pt = ((segs[0][1][0] + segs[0][2][0]) * 0.5, (segs[0][1][1] + segs[0][2][1]) * 0.5)
        best_score = float("inf")

        for seg_len, p1, p2 in segs:
            if seg_len < 22.0:
                continue
            is_horiz = abs(p1[1] - p2[1]) < 0.5
            for t in (0.5, 0.35, 0.65, 0.22, 0.78, 0.14, 0.86):
                bx = p1[0] + (p2[0] - p1[0]) * t
                by = p1[1] + (p2[1] - p1[1]) * t
                nudges = (0.0, -20.0, 20.0, -36.0, 36.0) if is_horiz else (0.0, 32.0, -32.0)
                for n_off in nudges:
                    cx = bx if is_horiz else bx + n_off
                    cy = by + n_off if is_horiz else by
                    sc = _score_candidate(cx, cy, t, n_off)
                    if sc < best_score:
                        best_score = sc
                        best_pt = (cx, cy)
                        if best_score < 20.0:
                            return best_pt, (best_pt[0], best_pt[1], hw, hh)

        return best_pt, (best_pt[0], best_pt[1], hw, hh)
