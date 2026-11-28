"""
Sketion Orthogonal Routing 3.0
Calculador de puntos de conexión ortogonal, carriles de retorno (Track Lanes)
y enrutamiento de flujo inter-zonas.
"""
from typing import List, Tuple, Dict, Any, Optional

def compute_orthogonal_arrow(x1: float, y1: float, x2: float, y2: float,
                             mode: str = "auto", track_y: Optional[float] = None) -> List[List[float]]:
    """
    Calcula la secuencia de puntos relativos [[0,0], [dx1, dy1], [dx2, dy2], ...]
    para trazar una flecha ortogonal (codos a 90 grados).
    Soporta carriles de retorno superiores (Track Lanes) para flujos inversos (x2 < x1).
    """
    dx = x2 - x1
    dy = y2 - y1

    # 1. Carril explícito (track_y: retorno superior o U-drop/bypass) o flujo de RETORNO (x2 < x1)
    if dx < -20 or (track_y is not None and abs(dx) >= 5 and (abs(track_y - y1) > 2.0 or abs(track_y - y2) > 2.0)):
        safe_track_y = track_y if track_y is not None else (min(y1, y2) - 40.0)
        up_dy = safe_track_y - y1
        total_dx = dx
        final_down_dy = dy
        return [
            [0.0, 0.0],
            [0.0, float(up_dy)],
            [float(total_dx), float(up_dy)],
            [float(total_dx), float(final_down_dy)]
        ]

    # 2. Si están prácticamente alineados horizontal o verticalmente, línea recta directa
    if abs(dx) < 5 or abs(dy) < 5:
        return [[0.0, 0.0], [float(dx), float(dy)]]

    # 3. Codo ortogonal estándar (punto medio horizontal)
    mid_dx = dx * 0.5
    points = [
        [0.0, 0.0],
        [float(mid_dx), 0.0],
        [float(mid_dx), float(dy)],
        [float(dx), float(dy)]
    ]
    return points

def compute_inter_zone_flow_points(from_rect: Dict[str, float], to_rect: Dict[str, float],
                                   flow_type: str = "forward") -> Tuple[float, float, float, float]:
    """
    Calcula los puntos óptimos de origen (x1, y1) y destino (x2, y2) para conectar
    dos zonas o tarjetas respetando la dirección física del flujo.
    """
    fx, fy, fw, fh = from_rect["x"], from_rect["y"], from_rect["w"], from_rect["h"]
    tx, ty, tw, th = to_rect["x"], to_rect["y"], to_rect["w"], to_rect["h"]
    
    if tx >= fx + fw:
        # Flujo hacia adelante (derecha)
        return fx + fw, fy + fh * 0.5, tx, ty + th * 0.5
    elif tx < fx:
        # Flujo hacia atrás (izquierda)
        return fx, fy + 20.0, tx + tw, ty + 20.0
    else:
        # Flujo vertical (abajo)
        return fx + fw * 0.5, fy + fh, tx + tw * 0.5, ty
