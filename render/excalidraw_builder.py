"""
Sketion Excalidraw Builder Core (Render Layer) 2.8
Generador de escenas .excalidraw con:
- Dimensiones dinámicas de tarjeta (Cero desbordamiento de texto)
- Pastillas protectoras de fondo para etiquetas de flechas (Cero colisiones con líneas)
- Auto-Fit de Frames (Cero espacios blancos muertos)
- Vinculación estricta containerId <-> boundElements
"""

import base64
import hashlib
import json
import math
import os
import random
import re
import string
import struct
import textwrap
from typing import List, Dict, Any, Optional, Tuple, Union
from layout.routing import compute_orthogonal_arrow


def _is_dark_hex(color: Optional[str]) -> bool:
    """Retorna True si un color hexadecimal representa un fondo oscuro."""
    if not color or not isinstance(color, str):
        return False
    c = color.strip()
    if c.startswith("#") and len(c) == 7:
        try:
            r = int(c[1:3], 16)
            g = int(c[3:5], 16)
            b = int(c[5:7], 16)
            return (0.299 * r + 0.587 * g + 0.114 * b) < 120.0
        except ValueError:
            return False
    return False


def _is_gray_hex(color: Optional[str]) -> bool:
    """Retorna True si el color hex pertenece a escala de grises pura (R≈G≈B)."""
    if not color or not isinstance(color, str):
        return False
    c = color.strip()
    if c.startswith("#") and len(c) == 7:
        try:
            r, g, b = int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)
            return max(r, g, b) - min(r, g, b) <= 6
        except ValueError:
            return False
    return False


def _rel_luminance(color: str) -> float:
    c = color.strip().lstrip("#")
    if len(c) != 6:
        return 1.0
    rgb = []
    for ch in (c[0:2], c[2:4], c[4:6]):
        v = int(ch, 16) / 255.0
        rgb.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def _ensure_readable_fg(fg: str, bg: str, mono: bool = False) -> str:
    """Garantiza contraste WCAG AA (>= 4.5:1) y respeta escala de grises si mono=True."""
    if mono:
        return "#FFFFFF" if _is_dark_hex(bg) else "#111111"
    try:
        l1, l2 = _rel_luminance(fg), _rel_luminance(bg)
        ratio = (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)
        if ratio >= 4.5:
            return fg
    except Exception:
        pass
    return "#F8FAFC" if _is_dark_hex(bg) else "#0F172A"


def _wrap_text(text: str, max_width: float, font_size: int) -> str:
    """Envuelve texto largo al ancho útil de una caja sin romper palabras salvo extremo."""
    if not text:
        return ""
    char_w = max(4.6, float(font_size) * 0.58)
    max_chars = max(12, int(max_width / char_w))
    wrapped_lines: List[str] = []
    for paragraph in str(text).split("\n"):
        if not paragraph:
            wrapped_lines.append("")
            continue
        lines = textwrap.wrap(
            paragraph,
            width=max_chars,
            break_long_words=True,
            break_on_hyphens=False,
        )
        wrapped_lines.extend(lines or [paragraph])
    return "\n".join(wrapped_lines)

def rid(length: int = 16) -> str:
    """Genera un identificador único aleatorio para Excalidraw."""
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))

# --- CURSOR DE LAYOUT EN FLUJO ---
_CURSOR = {"x": 0, "y": 0, "row_h": 0, "max_row_w": 4700, "gap": 150}

def place_reset(max_row_w: int = 4700, gap: int = 150):
    """Reinicia el cursor de layout."""
    global _CURSOR
    _CURSOR = {"x": 0, "y": 0, "row_h": 0, "max_row_w": max_row_w, "gap": gap}

def place(w: float, h: float) -> Tuple[float, float]:
    """Calcula la posición (x, y) del siguiente bloque en el canvas."""
    global _CURSOR
    if _CURSOR["x"] + w > _CURSOR["max_row_w"] and _CURSOR["x"] > 0:
        _CURSOR["x"] = 0
        _CURSOR["y"] += _CURSOR["row_h"] + _CURSOR["gap"]
        _CURSOR["row_h"] = 0
    x, y = _CURSOR["x"], _CURSOR["y"]
    _CURSOR["x"] += w + _CURSOR["gap"]
    _CURSOR["row_h"] = max(_CURSOR["row_h"], h)
    return x, y


def compute_card_dimensions(title: str, sublabel: Optional[str] = None,
                            metadata: Optional[str] = None,
                            font_size: int = 14, min_w: float = 240.0) -> Tuple[float, float]:
    """
    Calcula matemáticamente el ancho y alto necesarios para albergar el texto
    sin desbordamiento ni cortes de palabras.
    """
    raw_lines = [title]
    if sublabel and metadata:
        raw_lines.append(f"{sublabel} {metadata}")
    elif sublabel:
        raw_lines.append(sublabel)
    elif metadata:
        raw_lines.append(metadata)

    # Considerar saltos de línea explícitos dentro de cada texto
    expanded_lines = []
    for l in raw_lines:
        expanded_lines.extend(str(l).split("\n"))

    max_chars = max((len(l) for l in expanded_lines), default=10)
    
    # 8.8px por caracter para Sans 14px + 45px de padding horizontal
    w = max(min_w, max_chars * 9.0 + 45.0)
    
    # 24px por línea + 40px de padding vertical
    h = max(85.0, 36.0 + len(expanded_lines) * 22.0)
    
    return w, h


class ExcalidrawScene:
    """Constructor de tableros Excalidraw nativos."""

    def __init__(self, roughness: int = 0, bg_color: str = "#ffffff", grid_size: int = 20):
        self.roughness = roughness
        self.bg_color = bg_color
        self.grid_size = grid_size
        self.monochrome: bool = False
        self.elements: List[Dict[str, Any]] = []
        self.files: Dict[str, Any] = {}

    def _base_element(self, elem_type: str, x: float, y: float, w: float, h: float,
                      stroke_color: str = "#0C0C0C", bg_color: str = "transparent",
                      stroke_width: float = 1.5, stroke_style: str = "solid",
                      frame_id: Optional[str] = None, angle: float = 0.0,
                      roundness: Optional[Dict[str, Any]] = None, opacity: int = 100,
                      stroke_w: Optional[float] = None) -> Dict[str, Any]:
        final_stroke_w = stroke_w if stroke_w is not None else stroke_width

        # Auto-conversión y protección de coordenadas relativas a frame
        if frame_id and elem_type != "frame":
            frame = next((e for e in self.elements if e.get("id") == frame_id and e.get("type") == "frame"), None)
            if frame:
                fx = float(frame.get("x", 0.0))
                fy = float(frame.get("y", 0.0))
                fw = float(frame.get("width", 1000.0))
                fh = float(frame.get("height", 800.0))

                # Si las coordenadas recibidas son relativas al marco (e.g. y < fy - 30 y dentro de fh), convertir a absolutas
                if y < fy - 30.0 and (0.0 <= y <= fh):
                    y = fy + y
                if x < fx - 30.0 and (0.0 <= x <= fw):
                    x = fx + x

        return {
            "type": elem_type,
            "version": 1,
            "versionNonce": random.randint(1, 2**31 - 1),
            "isDeleted": False,
            "id": rid(),
            "fillStyle": "solid",
            "strokeWidth": final_stroke_w,
            "strokeStyle": stroke_style,
            "roughness": self.roughness,
            "opacity": opacity,
            "angle": angle,
            "x": x,
            "y": y,
            "strokeColor": stroke_color,
            "backgroundColor": bg_color,
            "width": w,
            "height": h,
            "seed": random.randint(1, 2**31 - 1),
            "groupIds": [],
            "frameId": frame_id,
            "roundness": roundness,
            "boundElements": [],
            "updated": 1,
            "link": None,
            "locked": False
        }

    def add_frame(self, name: str, x: float, y: float, w: float, h: float, stroke: str = "#CCCCCC") -> str:
        """Crea un frame contenedor en el canvas."""
        elem = self._base_element("frame", x, y, w, h, stroke_color=stroke, bg_color="transparent")
        elem["name"] = name
        self.elements.append(elem)
        return elem["id"]

    def auto_fit_frame(self, frame_id: str, padding: float = 40.0):
        """Ajusta automáticamente el ancho y alto del frame según sus elementos contenidos de forma ceñida."""
        frame = next((e for e in self.elements if e.get("id") == frame_id and e.get("type") == "frame"), None)
        if not frame:
            return

        children = [e for e in self.elements if e.get("frameId") == frame_id and e.get("type") != "frame"]
        if not children:
            return

        fx = frame["x"]
        fy = frame["y"]

        max_x = max((c["x"] + float(c.get("width", 0.0)) for c in children), default=fx + 600.0)
        max_y = max((c["y"] + float(c.get("height", 0.0)) for c in children), default=fy + 400.0)

        frame["width"] = max(400.0, (max_x - fx) + padding)
        frame["height"] = max(250.0, (max_y - fy) + padding)

    def auto_fit_all_frames(self, padding: float = 40.0):
        """Ajusta dinámicamente todos los frames del canvas para erradicar espacios vacíos sobrantes."""
        for f in [e for e in self.elements if e.get("type") == "frame"]:
            self.auto_fit_frame(f["id"], padding=padding)

    def add_rect(self, x: float, y: float, w: float, h: float,
                 bg: str = "transparent", stroke: str = "#0C0C0C",
                 stroke_w: float = 1.5, stroke_style: str = "solid",
                 roundness_type: Optional[int] = 3, frame_id: Optional[str] = None,
                 angle_deg: float = 0.0) -> Dict[str, Any]:
        """Crea un rectángulo base."""
        roundness = {"type": roundness_type} if roundness_type is not None else None
        angle_rad = math.radians(angle_deg) if angle_deg != 0 else 0.0
        elem = self._base_element("rectangle", x, y, w, h, stroke, bg, stroke_w, stroke_style, frame_id, angle_rad, roundness)
        self.elements.append(elem)
        return elem

    def add_ellipse(self, x: float, y: float, w: float, h: float,
                    bg: str = "transparent", stroke: str = "#0C0C0C",
                    stroke_w: float = 1.5, frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea una elipse base."""
        elem = self._base_element("ellipse", x, y, w, h, stroke, bg, stroke_w, "solid", frame_id)
        self.elements.append(elem)
        return elem

    def add_text(self, x: float, y: float, text: str,
                 font_size: int = 14, font_family: int = 2,
                 color: str = "#0C0C0C", align: str = "left",
                 frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea un texto libre con ancho calculado generosamente para evitar cortes."""
        lines = text.split("\n")
        line_h = 1.25
        est_h = max(25.0, len(lines) * font_size * line_h)
        # Factor 0.80 + 35px para evitar truncamientos en la renderización de Excalidraw
        est_w = max((len(l) for l in lines), default=4) * (font_size * 0.80) + 35.0 if lines else 60.0

        elem = self._base_element("text", x, y, est_w, est_h, color, "transparent", frame_id=frame_id)
        elem.update({
            "fontSize": font_size,
            "fontFamily": font_family,
            "text": text,
            "textAlign": align,
            "verticalAlign": "top",
            "containerId": None,
            "originalText": text,
            "lineHeight": line_h,
            "baseline": font_size
        })
        self.elements.append(elem)
        return elem

    def add_bound_card(self, x: float, y: float, w: float, h: float, text: str,
                       bg: str = "#FFFFFF", stroke: str = "#0C0C0C",
                       text_color: str = "#0C0C0C", font_size: int = 14,
                       font_family: int = 2, align: str = "center",
                       stroke_w: float = 1.5, stroke_style: str = "solid",
                       roundness_type: Optional[int] = 3, frame_id: Optional[str] = None) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """Crea una tarjeta con texto envuelto, centrado y altura autoexpandida."""
        lines = _wrap_text(str(text), max(40.0, w - 20.0), font_size).split('\n')
        wrapped_str = "\n".join(lines)
        text_h = len(lines) * font_size * 1.35
        eff_h = max(h, text_h + 18.0)

        container = self.add_rect(x, y, w, eff_h, bg=bg, stroke=stroke, stroke_w=stroke_w,
                                  stroke_style=stroke_style, roundness_type=roundness_type,
                                  frame_id=frame_id)

        text_id = rid()
        container["boundElements"].append({"id": text_id, "type": "text"})

        text_y = y + max(0.0, (eff_h - text_h) * 0.5)
        final_txt_color = text_color
        if final_txt_color in ("#0C0C0C", "#0F172A") and self._is_bg_dark(bg):
            final_txt_color = "#F8FAFC"

        text_x = x + 10.0 if align == "left" else x
        text_w = max(40.0, w - 20.0) if align == "left" else w
        text_elem = self._base_element("text", text_x, text_y, text_w, text_h, final_txt_color, "transparent", frame_id=frame_id)
        text_elem["id"] = text_id
        text_elem.update({
            "fontSize": font_size,
            "fontFamily": font_family,
            "text": wrapped_str,
            "textAlign": align,
            "verticalAlign": "middle",
            "containerId": container["id"],
            "originalText": wrapped_str,
            "lineHeight": 1.25,
            "baseline": font_size,
            "autoResize": True
        })
        self.elements.append(text_elem)
        return container, text_elem

    def _is_bg_dark(self, bg: Optional[str]) -> bool:
        """Verifica si el color de fondo efectivo (o el canvas si es transparente) es oscuro."""
        if not bg or str(bg).lower() == "transparent":
            return _is_dark_hex(self.bg_color)
        return _is_dark_hex(bg)

    def add_stack_layer(self, x: float, y: float, w: float, h: float,
                        layer_num: str, title: str, doc_count: str,
                        documents: List[str],
                        bg: str = "#FFFFFF", stroke: str = "#CBD5E1",
                        header_bg: str = "#EFF6FF", header_stroke: str = "#93C5FD",
                        badge_bg: str = "#2563EB", badge_color: str = "#FFFFFF",
                        frame_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Crea una capa arquitectónica estructurada que llena el espacio de forma equilibrada:
        - Barra de cabecera con Badge de Capa + Título + Conteo de Documentos
        - Área de cuerpo con lista organizada de documentos/items
        """
        container = self.add_rect(x, y, w, h, bg=bg, stroke=stroke, stroke_w=1.5, roundness_type=3, frame_id=frame_id)

        # 1. Barra de cabecera
        head_h = 36.0
        self.add_rect(x, y, w, head_h, bg=header_bg, stroke=header_stroke, stroke_w=1.0, roundness_type=3, frame_id=frame_id)

        # Badge
        badge_w = max(55.0, len(layer_num) * 7.5 + 16.0)
        self.add_rect(x + 12.0, y + 7.0, badge_w, 22.0, bg=badge_bg, stroke=badge_bg, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 18.0, y + 10.0, layer_num, font_size=11, font_family=2, color=badge_color, frame_id=frame_id)

        # Título de Capa
        self.add_text(x + 18.0 + badge_w + 8.0, y + 9.0, title.upper(), font_size=13, font_family=2, color="#0F172A", frame_id=frame_id)

        # Conteo a la derecha
        doc_w = len(doc_count) * 7.2 + 10.0
        self.add_text(x + w - doc_w - 14.0, y + 10.0, doc_count, font_size=11, font_family=2, color="#64748B", frame_id=frame_id)

        # 2. Contenido del cuerpo (Lista formateada en 1 o 2 columnas o texto continuo balanceado)
        body_text = "  ·  ".join(documents) if isinstance(documents, list) else str(documents)
        self.add_text(x + 16.0, y + 46.0, body_text, font_size=12, font_family=2, color="#334155", frame_id=frame_id)

        return container

    def add_feature_card(self, x: float, y: float, w: float, h: float,
                         title: str, bullets: List[str],
                         badge: Optional[str] = None, icon: Optional[str] = None,
                         is_hero: bool = False, bg: str = "#FFFFFF",
                         stroke: str = "#CBD5E1", frame_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Crea una tarjeta de contenido densa con wrapping automático y expansión vertical real.
        """
        final_stroke = "#D93829" if is_hero else stroke
        final_bg = "#FFF5F2" if is_hero else bg
        stroke_w = 2.0 if is_hero else 1.5
        is_dark = self._is_bg_dark(final_bg)
        is_mono = (not is_dark) and _is_gray_hex(final_bg) and _is_gray_hex(final_stroke)

        usable_w = max(80.0, w - 32.0)
        tit_avail_w = max(60.0, w - 58.0) if icon else usable_w
        wrapped_title = _wrap_text(str(title), tit_avail_w, 15)
        wrapped_bullets = [_wrap_text(f"• {b}", usable_w, 12) for b in bullets]

        tit_lines = len(wrapped_title.split("\n"))
        bullet_line_cnt = sum(len(wb.split("\n")) for wb in wrapped_bullets)
        tit_offset = 40.0 if badge else 16.0
        bullets_offset = tit_offset + tit_lines * 20.0 + 8.0
        eff_h = max(h, bullets_offset + bullet_line_cnt * 17.5 + 14.0)

        container = self.add_rect(x, y, w, eff_h, bg=final_bg, stroke=final_stroke, stroke_w=stroke_w, roundness_type=3, frame_id=frame_id)

        if badge:
            if is_dark:
                b_bg, b_str, b_col = "#1E293B", final_stroke, "#F8FAFC"
            elif is_mono:
                b_bg, b_str, b_col = "#E5E5E5", "#A3A3A3", "#111111"
            else:
                b_bg = "#FEE2E2" if is_hero else "#F1F5F9"
                b_str = "#FCA5A5" if is_hero else "#CBD5E1"
                b_col = "#B91C1C" if is_hero else "#334155"
            bw = max(60.0, len(badge) * 7.2 + 16.0)
            self.add_rect(x + 14.0, y + 12.0, bw, 20.0, bg=b_bg, stroke=b_str, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            self.add_text(x + 18.0, y + 14.0, badge, font_size=10, font_family=2, color=b_col, frame_id=frame_id)

        if icon:
            ico_col = "#E2E8F0" if is_dark else ("#333333" if is_mono else final_stroke)
            self.add_icon(icon, x + w - 38.0, y + 12.0, size=22.0, color=ico_col, frame_id=frame_id)

        tit_col = "#F8FAFC" if is_dark else ("#111111" if is_mono else "#0F172A")
        bul_col = "#CBD5E1" if is_dark else ("#333333" if is_mono else "#334155")
        self.add_text(x + 16.0, y + tit_offset, wrapped_title, font_size=15, font_family=2, color=tit_col, frame_id=frame_id)
        if wrapped_bullets:
            self.add_text(x + 16.0, y + bullets_offset, "\n".join(wrapped_bullets), font_size=12, font_family=2, color=bul_col, frame_id=frame_id)

        return container

    def add_dual_card(self, x: float, y: float, w: float, h: float,
                      title: str, sublabel: Optional[str] = None,
                      metadata: Optional[str] = None, bg: str = "#FFFFFF",
                      stroke: str = "#0C0C0C", text_color: str = "#0C0C0C",
                      stroke_w: float = 1.5, stroke_style: str = "solid",
                      roundness_type: Optional[int] = 3, frame_id: Optional[str] = None) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Crea una tarjeta de Doble Jerarquía con texto centrado:
        - Ajuste dinámico para impedir cualquier desbordamiento de texto.
        """
        # Calcular dimensiones seguras
        calc_w, calc_h = compute_card_dimensions(title, sublabel, metadata, font_size=13, min_w=w)
        final_w = max(w, calc_w)
        final_h = max(h, calc_h)

        container = self.add_rect(x, y, final_w, final_h, bg=bg, stroke=stroke, stroke_w=stroke_w,
                                  stroke_style=stroke_style, roundness_type=roundness_type,
                                  frame_id=frame_id)
        
        text_id = rid()
        container["boundElements"].append({"id": text_id, "type": "text"})

        if sublabel and metadata:
            full_text = f"{title}\n{sublabel} {metadata}"
        elif sublabel:
            full_text = f"{title}\n{sublabel}"
        elif metadata:
            full_text = f"{title}\n{metadata}"
        else:
            full_text = title

        lines = full_text.split('\n')
        text_h = len(lines) * 13 * 1.35
        text_y = y + max(0.0, (final_h - text_h) * 0.5)

        text_elem = self._base_element("text", x, text_y, final_w, text_h, text_color, "transparent", frame_id=frame_id)
        text_elem["id"] = text_id
        text_elem.update({
            "fontSize": 13,
            "fontFamily": 2,
            "text": full_text,
            "textAlign": "center",
            "verticalAlign": "middle",
            "containerId": container["id"],
            "originalText": full_text,
            "lineHeight": 1.25,
            "baseline": 13,
            "autoResize": True
        })
        self.elements.append(text_elem)
        return container, text_elem

    def add_arrow(self, x1: float, y1: float, x2: float, y2: float,
                  stroke: str = "#64748B", stroke_w: float = 1.5,
                  dashed: bool = False, arrowhead: str = "triangle",
                  label: Optional[str] = None, orthogonal: bool = False,
                  track_y: Optional[float] = None,
                  label_pos: Optional[Tuple[float, float]] = None,
                  frame_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Crea una flecha con soporte ortogonal, carriles de retorno (Track Lanes)
        y Pastilla Protectora (Pill Label) libre de colisiones.
        """
        dx = x2 - x1
        dy = y2 - y1
        stroke_style = "dashed" if dashed else "solid"

        points = compute_orthogonal_arrow(x1, y1, x2, y2, track_y=track_y) if orthogonal else [[0.0, 0.0], [dx, dy]]

        elem = self._base_element("arrow", x1, y1, dx, dy, stroke, "transparent",
                                  stroke_w=stroke_w, stroke_style=stroke_style, frame_id=frame_id)
        elem.update({
            "points": points,
            "lastCommittedPoint": None,
            "startBinding": None,
            "endBinding": None,
            "startArrowhead": None,
            "endArrowhead": arrowhead
        })
        self.elements.append(elem)

        if label:
            label_len = len(str(label))
            pill_w = max(65.0, label_len * 7.5 + 16.0)
            pill_h = 24.0

            if label_pos:
                mid_x = label_pos[0] - (pill_w * 0.5)
                mid_y = label_pos[1] - (pill_h * 0.5)
            elif dx < -20 and track_y is not None:
                # Flujo de retorno por carril superior
                mid_x = x1 + dx * 0.5 - (pill_w * 0.5)
                mid_y = track_y - (pill_h * 0.5)
            elif abs(dx) < 25 and abs(dy) > 100:
                # Flecha vertical larga: colocar cerca del inicio para evitar tapar nodo intermedio
                mid_x = x1 - (pill_w * 0.5)
                mid_y = y1 + 35.0 - (pill_h * 0.5)
            elif dx > 350:
                # Flecha larga que salta scopes: colocar cerca del origen para no ensuciar el scope intermedio
                mid_x = x1 + 55.0 - (pill_w * 0.5)
                mid_y = y1 - 14.0 - (pill_h * 0.5)
            else:
                mid_x = x1 + dx * 0.5 - (pill_w * 0.5)
                mid_y = y1 + dy * 0.5 - (pill_h * 0.5)

            # Fondo protector adaptado a tema claro u oscuro y texto WCAG >= 4.5:1
            dark_canvas = _is_dark_hex(self.bg_color)
            mono_arrow = (not dark_canvas) and _is_gray_hex(stroke) and _is_gray_hex(self.bg_color)
            pill_bg_col = "#1E293B" if dark_canvas else "#FFFFFF"
            pill_stroke_col = stroke if dark_canvas else ("#CCCCCC" if mono_arrow else "#CBD5E1")
            pill_txt_col = _ensure_readable_fg(stroke, pill_bg_col, mono=mono_arrow)
            pill_bg = self.add_rect(mid_x, mid_y, pill_w, pill_h, bg=pill_bg_col,
                                    stroke=pill_stroke_col, stroke_w=1.0, roundness_type=3, frame_id=frame_id)

            pill_text = self._base_element("text", mid_x, mid_y, pill_w, pill_h, pill_txt_col, "transparent", frame_id=frame_id)
            pill_text_id = rid()
            pill_bg["boundElements"].append({"id": pill_text_id, "type": "text"})
            pill_text["id"] = pill_text_id
            pill_text.update({
                "fontSize": 11,
                "fontFamily": 3,  # Cascadia Mono
                "text": str(label),
                "textAlign": "center",
                "verticalAlign": "middle",
                "containerId": pill_bg["id"],
                "originalText": str(label),
                "lineHeight": 1.2,
                "baseline": 11
            })
            self.elements.append(pill_text)

        return elem

    def add_line(self, x1: float, y1: float, x2: float, y2: float,
                 stroke: str = "#E2E8F0", stroke_w: float = 1.5,
                 dashed: bool = False, frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea una línea divisoria o eje continuo."""
        dx = x2 - x1
        dy = y2 - y1
        stroke_style = "dashed" if dashed else "solid"

        elem = self._base_element("line", x1, y1, dx, dy, stroke, "transparent",
                                  stroke_w=stroke_w, stroke_style=stroke_style, frame_id=frame_id)
        elem.update({
            "points": [[0.0, 0.0], [dx, dy]],
            "lastCommittedPoint": None,
            "startBinding": None,
            "endBinding": None,
            "startArrowhead": None,
            "endArrowhead": None
        })
        self.elements.append(elem)
        return elem

    def add_scope_container(self, x: float, y: float, w: float, h: float,
                            label: str, stroke: str = "#CBD5E1",
                            bg: str = "#F8FAFC", frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea un contenedor de ámbito (Scope Boundary) con etiqueta superior izquierda amplia."""
        container = self.add_rect(x, y, w, h, bg=bg, stroke=stroke, stroke_w=1.0,
                                  stroke_style="solid", roundness_type=3, frame_id=frame_id)
        # Etiqueta mono en la esquina superior izquierda sin recortes
        self.add_text(x + 16, y + 12, label.upper(), font_size=11, font_family=3,
                      color="#64748B", align="left", frame_id=frame_id)
        return container

    def add_sticky_note(self, x: float, y: float, w: float, h: float,
                        text: str, bg: str = "#FFE95C", stroke: str = "#0C0C0C",
                        text_color: str = "#0C0C0C", font_size: int = 14,
                        angle_deg: float = 1.5, frame_id: Optional[str] = None) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """Crea un post-it / sticky con micro-rotación orgánica."""
        angle_rad = angle_deg * (3.14159265 / 180.0)
        container = self.add_rect(x, y, w, h, bg=bg, stroke=stroke, stroke_w=1.0, roundness_type=None, frame_id=frame_id)
        container["angle"] = angle_rad
        container["customData"] = {"is_sticky": True}
        
        text_id = rid()
        container["boundElements"].append({"id": text_id, "type": "text"})

        lines = str(text).split('\n')
        text_h = len(lines) * font_size * 1.35
        text_y = y + max(0.0, (h - text_h) * 0.5)

        text_elem = self._base_element("text", x, text_y, w, text_h, text_color, "transparent", frame_id=frame_id)
        text_elem["id"] = text_id
        text_elem["angle"] = angle_rad
        text_elem.update({
            "fontSize": font_size,
            "fontFamily": 2,
            "text": str(text),
            "textAlign": "center",
            "verticalAlign": "middle",
            "containerId": container["id"],
            "originalText": str(text),
            "lineHeight": 1.25,
            "baseline": font_size,
            "autoResize": True
        })
        self.elements.append(text_elem)
        return container, text_elem

    def add_capture_slot(self, x: float, y: float, w: float, h: float,
                         label: str = "Captura de Pantalla / Evidencia",
                         bg: str = "#EDEDED", stroke: str = "#F05A5A",
                         frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea un slot de captura con marco discontinuo sobrio (0 emojis)."""
        box = self.add_rect(x, y, w, h, bg=bg, stroke=stroke, stroke_w=1.5, stroke_style="dashed", roundness_type=3, frame_id=frame_id)
        self.add_text(x + 20, y + h * 0.5 - 10, f"[ CAPTURE ] {label}", font_size=13, font_family=2, color="#666666", frame_id=frame_id)
        return box

    def add_banner(self, x: float, y: float, w: float, h: float, text: str,
                   bg: str = "#F5BEC0", text_color: str = "#0C0C0C", font_size: int = 16,
                   frame_id: Optional[str] = None) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """Crea un banner horizontal de cierre / punchline."""
        box = self.add_rect(x, y, w, h, bg=bg, stroke=bg, roundness_type=3, frame_id=frame_id)
        text_id = rid()
        box["boundElements"].append({"id": text_id, "type": "text"})
        
        lines = str(text).split('\n')
        text_h = len(lines) * font_size * 1.35
        text_y = y + max(0.0, (h - text_h) * 0.5)
        
        text_elem = self._base_element("text", x, text_y, w, text_h, text_color, "transparent", frame_id=frame_id)
        text_elem["id"] = text_id
        text_elem.update({
            "fontSize": font_size,
            "fontFamily": 2,
            "text": str(text),
            "textAlign": "center",
            "verticalAlign": "middle",
            "containerId": box["id"],
            "originalText": str(text),
            "lineHeight": 1.25,
            "baseline": font_size,
            "autoResize": True
        })
        self.elements.append(text_elem)
        return box, text_elem

    def add_metric_pill(self, x: float, y: float, label: str, value: str,
                        bg: str = "#0C0C0C", text_color: str = "#FFFFFF",
                        frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea una pastilla de métrica compacta para cabeceras."""
        w = max(110.0, (len(label) + len(value)) * 7.5 + 30.0)
        h = 36.0
        pill = self.add_rect(x, y, w, h, bg=bg, stroke=bg, roundness_type=3, frame_id=frame_id)
        full_txt = f"{label}: {value}"
        self.add_text(x + 10, y + 9, full_txt, font_size=12, font_family=2, color=text_color, frame_id=frame_id)
        return pill

    def add_badge(self, x: float, y: float, text: str,
                  text_color: str = "#2563EB", bg: str = "#EFF6FF",
                  frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea un badge o etiqueta compacta."""
        w = max(80.0, len(text) * 7.5 + 24.0)
        h = 32.0
        pill = self.add_rect(x, y, w, h, bg=bg, stroke=bg, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 12, y + 8, text, font_size=12, font_family=2, color=text_color, frame_id=frame_id)
        return pill

    def add_icon(self, icon_name: str, x: float, y: float, size: float = 24.0,
                 color: str = "#0C0C0C", frame_id: Optional[str] = None,
                 monochrome: Optional[bool] = None) -> Dict[str, Any]:
        """Incrusta un icono vectorial (local, remoto SVGL/Iconify/Iconoir o imagen local del usuario)."""
        from .icons import get_icon_data_url
        is_dark = self._is_bg_dark(None)
        is_mono = getattr(self, "monochrome", False) if monochrome is None else bool(monochrome)
        eff_col = color
        if is_dark and _is_dark_hex(color):
            eff_col = "#E2E8F0"

        raw_src = str(icon_name or "").strip()
        is_inline = raw_src.startswith("data:") or raw_src.lstrip().startswith("<svg")
        resolved_path: Optional[str] = raw_src if is_inline else None
        if not is_inline:
            try:
                from .remote_assets import RemoteAssetResolver
                resolved_path = RemoteAssetResolver.resolve_user_asset(raw_src)
            except Exception:
                resolved_path = None

        if resolved_path:
            if resolved_path.lower().endswith(".svg") and os.path.isfile(resolved_path):
                try:
                    from .remote_assets import sanitize_svg
                    with open(resolved_path, "r", encoding="utf-8") as sf:
                        svg_txt = sanitize_svg(sf.read(), color_override=eff_col, monochrome_color=(eff_col if is_mono else None))
                    if svg_txt:
                        return self.add_image(svg_txt, x, y, w=size, h=size, mime_type="image/svg+xml", frame_id=frame_id)
                except Exception:
                    pass
            elif is_inline and raw_src.lstrip().startswith("<svg"):
                try:
                    from .remote_assets import sanitize_svg
                    svg_txt = sanitize_svg(raw_src, color_override=eff_col, monochrome_color=(eff_col if is_mono else None))
                    if svg_txt:
                        return self.add_image(svg_txt, x, y, w=size, h=size, mime_type="image/svg+xml", frame_id=frame_id)
                except Exception:
                    pass
            return self.add_image(resolved_path, x, y, w=size, h=size, frame_id=frame_id)

        file_id, data_url = get_icon_data_url(
            icon_name,
            color=eff_col,
            dark_mode=is_dark,
            monochrome=is_mono,
        )
        
        # Registrar archivo en el diccionario global files de la escena
        if file_id not in self.files:
            self.files[file_id] = {
                "mimeType": "image/svg+xml",
                "id": file_id,
                "dataURL": data_url,
                "created": 1723766400000
            }
            
        elem = self._base_element("image", x, y, size, size, stroke_color="transparent",
                                  bg_color="transparent", frame_id=frame_id)
        elem.update({
            "fileId": file_id,
            "status": "saved",
            "scale": [1.0, 1.0]
        })
        self.elements.append(elem)
        return elem

    def add_image(self, source: str, x: float, y: float,
                  w: Optional[float] = None, h: Optional[float] = None,
                  mime_type: Optional[str] = None,
                  frame_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Incrusta una imagen externa (PNG, JPG, WebP, SVG) desde ruta de archivo,
        string SVG inline o dataURL en la escena y en `self.files`.
        """
        src = str(source).strip()
        raw_bytes = b""
        detected_mime = mime_type

        if src.startswith("data:"):
            data_url = src
            m_mime = re.match(r"data:([^;]+);base64,(.*)", src, flags=re.DOTALL)
            if not detected_mime and m_mime:
                detected_mime = m_mime.group(1)
            if m_mime:
                try:
                    raw_bytes = base64.b64decode(m_mime.group(2))
                except Exception:
                    raw_bytes = b""
        elif src.lstrip().startswith("<svg") or (src.lstrip().startswith("<?xml") and "<svg" in src.lower()):
            detected_mime = detected_mime or "image/svg+xml"
            raw_bytes = src.encode("utf-8")
            b64 = base64.b64encode(raw_bytes).decode("utf-8")
            data_url = f"data:{detected_mime};base64,{b64}"
        else:
            if not os.path.exists(src):
                raise FileNotFoundError(f"Imagen no encontrada: {src}")
            ext = os.path.splitext(src)[1].lower()
            ext_map = {
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".webp": "image/webp",
                ".svg": "image/svg+xml",
            }
            detected_mime = detected_mime or ext_map.get(ext, "image/png")
            with open(src, "rb") as f:
                raw_bytes = f.read()
            b64 = base64.b64encode(raw_bytes).decode("utf-8")
            data_url = f"data:{detected_mime};base64,{b64}"

        nat_w, nat_h = 120.0, 120.0
        if detected_mime == "image/png" and len(raw_bytes) >= 24 and raw_bytes[:8] == b"\x89PNG\r\n\x1a\n":
            pw, ph = struct.unpack(">II", raw_bytes[16:24])
            if pw > 0 and ph > 0:
                nat_w, nat_h = float(pw), float(ph)
        elif detected_mime == "image/svg+xml" and raw_bytes:
            svg_txt = raw_bytes.decode("utf-8", errors="replace")
            vb = re.search(r'viewBox\s*=\s*["\']\s*[\d.\-]+\s+[\d.\-]+\s+([\d.]+)\s+([\d.]+)', svg_txt)
            if vb:
                nat_w, nat_h = max(1.0, float(vb.group(1))), max(1.0, float(vb.group(2)))
            else:
                wm = re.search(r'\bwidth\s*=\s*["\']([\d.]+)', svg_txt, flags=re.IGNORECASE)
                hm = re.search(r'\bheight\s*=\s*["\']([\d.]+)', svg_txt, flags=re.IGNORECASE)
                if wm and hm:
                    nat_w, nat_h = max(1.0, float(wm.group(1))), max(1.0, float(hm.group(1)))

        if w is None and h is None:
            final_w, final_h = min(320.0, nat_w), min(320.0, nat_h)
            if nat_w > 320.0:
                final_h = final_w * (nat_h / nat_w)
        elif w is not None and h is None:
            final_w = float(w)
            final_h = final_w * (nat_h / max(1.0, nat_w))
        elif h is not None and w is None:
            final_h = float(h)
            final_w = final_h * (nat_w / max(1.0, nat_h))
        else:
            final_w, final_h = float(w), float(h)

        digest = hashlib.md5(data_url.encode("utf-8")).hexdigest()[:12]
        file_id = f"img_{digest}"
        if file_id not in self.files:
            self.files[file_id] = {
                "mimeType": detected_mime or "image/png",
                "id": file_id,
                "dataURL": data_url,
                "created": 1723766400000,
            }

        elem = self._base_element("image", x, y, final_w, final_h, stroke_color="transparent",
                                  bg_color="transparent", frame_id=frame_id)
        elem.update({
            "fileId": file_id,
            "status": "saved",
            "scale": [1.0, 1.0],
        })
        self.elements.append(elem)
        return elem

    def add_diamond(self, x: float, y: float, w: float, h: float,
                    bg: str = "#FFFFFF", stroke: str = "#0F172A",
                    stroke_w: float = 1.5, frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea un nodo con forma de rombo para decisiones y bifurcaciones condicionales."""
        elem = self._base_element("diamond", x, y, w, h, stroke, bg, stroke_w=stroke_w, frame_id=frame_id)
        self.elements.append(elem)
        return elem

    def add_card_with_icon(self, x: float, y: float, w: float, h: float,
                           title: str, sublabel: Optional[str] = None,
                           icon: str = "server", bg: str = "#FFFFFF",
                           stroke: str = "#0C0C0C", text_color: str = "#0C0C0C",
                           frame_id: Optional[str] = None) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """Crea una tarjeta con icono en la esquina superior izquierda o junto al título."""
        container, text_elem = self.add_dual_card(x, y, w, h, title, sublabel=sublabel,
                                                  bg=bg, stroke=stroke, text_color=text_color,
                                                  frame_id=frame_id)
        # Añadir icono en x + 16, y + 16
        self.add_icon(icon, x + 16.0, y + 16.0, size=24.0, color=stroke, frame_id=frame_id)
        return container, text_elem

    def add_quad_card(self, x: float, y: float, w: float, h: float,
                      title: str, sublabel: Optional[str] = None,
                      badge: Optional[str] = "EXT",
                      icon: Optional[str] = None,
                      pills: Optional[List[str]] = None,
                      bg: str = "#FFFFFF", stroke: str = "#0C0C0C",
                      text_color: str = "#0F172A", font_size: Optional[int] = None,
                      is_hero: bool = False,
                      frame_id: Optional[str] = None) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Crea la Tarjeta Editorial con Zonas de Disposición Vertical Estrictas,
        wrapping automático y contraste adaptativo para temas claros y oscuros.
        """
        if is_hero and bg == "#FFFFFF" and stroke == "#0C0C0C":
            card_bg = "#FFF5F2"
            card_stroke = "#D93829"
        else:
            card_bg = bg
            card_stroke = "#D93829" if (is_hero and stroke == "#0C0C0C") else stroke
        card_stroke_w = 2.0 if is_hero else 1.5
        is_dark = self._is_bg_dark(card_bg)
        is_mono = (not is_dark) and _is_gray_hex(card_bg) and _is_gray_hex(card_stroke) and _is_gray_hex(text_color)

        eff_text_col = "#F8FAFC" if (is_dark and text_color in ("#0F172A", "#0C0C0C")) else text_color
        eff_sub_col = "#CBD5E1" if is_dark else ("#555555" if is_mono else "#475569")

        tit_fs = font_size if font_size is not None else (14 if w < 320.0 else 15)
        usable_text_w = max(60.0, w - 28.0)
        wrapped_title = _wrap_text(title, usable_text_w, tit_fs)
        tit_lines = wrapped_title.split("\n")
        tit_h = len(tit_lines) * tit_fs * 1.35

        body_y = y + 38.0 if (badge or icon) else y + 16.0
        wrapped_sub = _wrap_text(sublabel, usable_text_w, 12) if sublabel else ""
        sub_y = body_y + tit_h + 4.0
        sub_h = (len(wrapped_sub.split("\n")) * 12 * 1.3) if wrapped_sub else 0.0
        pills_pad = 32.0 if pills else 12.0
        eff_h = max(h, (sub_y - y) + sub_h + pills_pad)

        container = self.add_rect(x, y, w, eff_h, bg=card_bg, stroke=card_stroke,
                                  stroke_w=card_stroke_w, roundness_type=3, frame_id=frame_id)

        # 1. Top-Left Badge
        if badge:
            badge_font = 10
            bw = max(45.0, len(badge) * 7.2 + 16.0)
            if is_dark:
                badge_bg = "#1E293B"
                badge_stroke = card_stroke
                badge_text_col = _ensure_readable_fg(card_stroke if is_hero else "#E2E8F0", badge_bg)
            elif is_mono:
                badge_bg = "#E5E5E5"
                badge_stroke = "#A3A3A3"
                badge_text_col = "#111111"
            else:
                badge_bg = "#FEE2E2" if is_hero else "#F1F5F9"
                badge_stroke = "#FCA5A5" if is_hero else "#CBD5E1"
                badge_text_col = "#B91C1C" if is_hero else "#334155"
            self.add_rect(x + 12.0, y + 10.0, bw, 20.0, bg=badge_bg, stroke=badge_stroke,
                          stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            self.add_text(x + 16.0, y + 12.0, badge,
                          font_size=badge_font, font_family=2, color=badge_text_col, frame_id=frame_id)

        # 2. Top-Right Icon
        if icon:
            icon_size = 22.0
            if is_dark:
                icon_col = "#E2E8F0" if _is_dark_hex(card_stroke) else card_stroke
            elif is_mono:
                icon_col = "#333333"
            else:
                icon_col = "#B91C1C" if is_hero else card_stroke
            self.add_icon(icon, x + w - icon_size - 14.0, y + 10.0, size=icon_size, color=icon_col, frame_id=frame_id)

        # 3. Título y Subtítulo wrapped
        title_elem = self.add_text(x + 14.0, body_y, wrapped_title, font_size=tit_fs, font_family=2, color=eff_text_col, frame_id=frame_id)
        if wrapped_sub:
            self.add_text(x + 14.0, sub_y, wrapped_sub, font_size=12, font_family=2, color=eff_sub_col, frame_id=frame_id)

        # 4. Bottom Data Pills (sin solapamiento en tarjetas estrechas)
        if pills:
            p_bg = "#1E293B" if is_dark else ("#E5E5E5" if is_mono else "#E2E8F0")
            p_str = "#475569" if is_dark else ("#A3A3A3" if is_mono else "#94A3B8")
            p_col = "#E2E8F0" if is_dark else ("#111111" if is_mono else "#1E293B")
            if len(pills) == 1:
                p1 = str(pills[0])
                pw1 = min(max(30.0, len(p1) * 7.5 + 12.0), max(40.0, w - 28.0))
                self.add_rect(x + 14.0, y + eff_h - 24.0, pw1, 16.0, bg=p_bg, stroke=p_str, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
                self.add_text(x + 18.0, y + eff_h - 23.0, p1, font_size=10, font_family=2, color=p_col, frame_id=frame_id)
            else:
                p1, p2 = str(pills[0]), str(pills[1])
                slot_max = max(36.0, (w - 36.0) * 0.48)
                pw1 = min(max(30.0, len(p1) * 7.5 + 12.0), slot_max)
                pw2 = min(max(30.0, len(p2) * 7.5 + 12.0), slot_max)
                max_c1 = max(4, int((pw1 - 8.0) / 6.2))
                max_c2 = max(4, int((pw2 - 8.0) / 6.2))
                p1_disp = p1 if len(p1) <= max_c1 else p1[:max(3, max_c1 - 1)] + "…"
                p2_disp = p2 if len(p2) <= max_c2 else p2[:max(3, max_c2 - 1)] + "…"
                self.add_rect(x + 14.0, y + eff_h - 24.0, pw1, 16.0, bg=p_bg, stroke=p_str, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
                self.add_text(x + 18.0, y + eff_h - 23.0, p1_disp, font_size=10, font_family=2, color=p_col, frame_id=frame_id)
                self.add_rect(x + w - pw2 - 14.0, y + eff_h - 24.0, pw2, 16.0, bg=p_bg, stroke=p_str, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
                self.add_text(x + w - pw2 - 10.0, y + eff_h - 23.0, p2_disp, font_size=10, font_family=2, color=p_col, frame_id=frame_id)

        return container, title_elem

    def add_chevron_ribbon(self, x: float, y: float, w: float, h: float = 38.0,
                           stages: Optional[List[str]] = None,
                           bg: str = "#1E293B", text_color: str = "#FFFFFF",
                           frame_id: Optional[str] = None):
        """Crea la cinta superior de chevrons concatenados de macro-pipeline."""
        if not stages:
            stages = ["DATA SOURCES", "INGESTION", "STORAGE", "TRANSFORM", "VISUALIZATION"]
            
        stage_count = len(stages)
        stage_w = (w - (stage_count - 1) * 8.0) / stage_count
        
        for i, sname in enumerate(stages):
            sx = x + i * (stage_w + 8.0)
            self.add_rect(sx, y, stage_w, h, bg=bg, stroke=bg, roundness_type=3, frame_id=frame_id)
            self.add_text(sx + (stage_w - len(sname) * 7.5) * 0.5, y + 10.0, sname.upper(),
                          font_size=11, font_family=2, color=text_color, frame_id=frame_id)

    def add_vertical_rails(self, x: float, y: float, w: float, h: float,
                           rails: Optional[List[Dict[str, Any]]] = None,
                           frame_id: Optional[str] = None):
        """Crea los rieles laterales verticales para aspectos transversales (Orquestación, Seguridad, Observabilidad)."""
        if not rails:
            rails = [
                {"title": "ORCHESTRATION", "bg": "#1E293B", "text_color": "#FFFFFF"},
                {"title": "SECURITY", "bg": "#E03A2F", "text_color": "#FFFFFF"},
                {"title": "OBSERVABILITY", "bg": "#1E293B", "text_color": "#FFFFFF"}
            ]
            
        rail_count = len(rails)
        rail_h = (h - (rail_count - 1) * 10.0) / rail_count
        
        for i, r in enumerate(rails):
            ry = y + i * (rail_h + 10.0)
            rbg = r.get("bg", "#1E293B")
            rtxt = r.get("title", "")
            rcol = r.get("text_color", "#FFFFFF")
            
            self.add_rect(x, ry, w, rail_h, bg=rbg, stroke=rbg, roundness_type=3, frame_id=frame_id)
            
            # Texto apilado verticalmente o compacto
            stacked = "\n".join(list(rtxt))
            self.add_text(x + (w - 14.0) * 0.5, ry + 15.0, stacked,
                          font_size=10, font_family=2, color=rcol, frame_id=frame_id)

    def add_step_badge_axis(self, x: float, y: float, total_w: float,
                            steps: List[str], hero_idx: int = -1,
                            frame_id: Optional[str] = None):
        """Crea el eje superior de pasos con insignias circulares numeradas."""
        step_count = len(steps)
        spacing = total_w / max(1, step_count - 1)
        
        for i, stxt in enumerate(steps):
            cx = x + i * spacing
            is_hero = (i == hero_idx)
            
            bg = "#E03A2F" if is_hero else "#FFFFFF"
            stroke = "#E03A2F" if is_hero else "#94A3B8"
            tcol = "#FFFFFF" if is_hero else "#475569"
            
            # Círculo numerado
            self.add_ellipse(cx - 12.0, y, 24.0, 24.0, bg=bg, stroke=stroke, stroke_w=1.5, frame_id=frame_id)
            num_str = str(i + 1)
            num_offset_x = 4.0 if len(num_str) == 1 else 7.0
            self.add_text(cx - num_offset_x, y + 4.0, num_str,
                          font_size=12, font_family=2, color=tcol, frame_id=frame_id)
            
            # Texto del paso debajo del círculo
            lbl_w = len(stxt) * 7.0
            self.add_text(cx - (lbl_w * 0.5), y + 28.0, stxt,
                          font_size=11, font_family=2, color="#334155" if not is_hero else "#E03A2F", frame_id=frame_id)

    def add_chip(self, x: float, y: float, w: float, h: float,
                 number: str, label: str, bg: str = "#0F172A",
                 text_color: str = "#FFFFFF", frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea un chip de KPI/Dashboard con número gigante arriba y etiqueta chica abajo."""
        card = self.add_rect(x, y, w, h, bg=bg, stroke=bg, roundness_type=3, frame_id=frame_id)
        # Número gigante
        self.add_text(x + 20.0, y + 15.0, number, font_size=42, font_family=2, color=text_color, frame_id=frame_id)
        # Etiqueta abajo
        self.add_text(x + 22.0, y + h - 35.0, label, font_size=13, font_family=2, color=text_color, frame_id=frame_id)
        return card

    def add_sticky_label(self, x: float, y: float, text: str,
                         bg: str = "#FEF08A", stroke: str = "#0C0C0C",
                         font_size: int = 16, angle_deg: float = -2.0,
                         frame_id: Optional[str] = None) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """Crea una etiqueta tipo Post-It rotada sutilmente (-2 a 2 grados)."""
        w = max(220.0, len(text) * font_size * 0.6)
        h = 55.0
        angle_rad = math.radians(angle_deg)
        container = self._base_element("rectangle", x, y, w, h, stroke, bg, 1.5, "solid",
                                       frame_id, angle_rad, {"type": 1})
        self.elements.append(container)
        text_id = rid()
        container["boundElements"].append({"id": text_id, "type": "text"})
        text_elem = self._base_element("text", x, y, w, h, stroke, "transparent", frame_id=frame_id, angle=angle_rad)
        text_elem["id"] = text_id
        text_elem.update({
            "fontSize": font_size,
            "fontFamily": 2,
            "text": text,
            "textAlign": "center",
            "verticalAlign": "middle",
            "containerId": container["id"],
            "originalText": text,
            "lineHeight": 1.25,
            "baseline": font_size
        })
        self.elements.append(text_elem)
        return container, text_elem

    def add_database_cylinder(self, x: float, y: float, w: float, h: float,
                              title: str, sublabel: Optional[str] = None,
                              badge: str = "DATABASE", is_hero: bool = False,
                              bg: str = "#EFF6FF", stroke: str = "#2563EB",
                              text_color: Optional[str] = None,
                              icon: str = "database",
                              frame_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Crea una primitiva morfológica de Cilindro / Base de Datos con tapa elíptica proporcionada,
        wrapping de texto y contraste adaptativo.
        """
        if is_hero and bg == "#EFF6FF" and stroke == "#2563EB":
            final_stroke, final_bg = "#D93829", "#FFF5F2"
        else:
            final_stroke, final_bg = stroke, bg
        stroke_w = 2.0 if is_hero else 1.5
        is_dark = self._is_bg_dark(final_bg)
        is_mono = (not is_dark) and _is_gray_hex(final_bg) and _is_gray_hex(final_stroke) and (text_color in (None, "#111111", "#333333", "#0C0C0C"))

        eff_text = text_color or ("#F8FAFC" if is_dark else ("#111111" if is_mono else "#0F172A"))
        eff_sub = "#CBD5E1" if is_dark else ("#555555" if is_mono else "#475569")

        usable_w = max(80.0, w - 28.0)
        wrapped_title = _wrap_text(title, usable_w, 13)
        wrapped_sub = _wrap_text(sublabel, usable_w, 10) if sublabel else ""
        tit_lines = len(wrapped_title.split("\n"))
        sub_lines = len(wrapped_sub.split("\n")) if wrapped_sub else 0

        cap_h = 16.0
        min_needed_h = cap_h + 36.0 + tit_lines * 17.5 + sub_lines * 14.0 + 14.0
        effective_h = max(h, 105.0, min_needed_h)
        cap_h = min(20.0, max(12.0, effective_h * 0.14))

        # 1. Cuerpo del cilindro
        container = self.add_rect(x, y + cap_h * 0.5, w, effective_h - cap_h * 0.5, bg=final_bg, stroke=final_stroke, stroke_w=stroke_w, roundness_type=3, frame_id=frame_id)

        # 2. Tapa elíptica superior
        self.add_ellipse(x, y, w, cap_h, bg=final_bg, stroke=final_stroke, stroke_w=stroke_w, frame_id=frame_id)

        # 3. Badge & Icono en cabecera
        bw = max(55.0, len(badge) * 7.0 + 14.0)
        if is_dark:
            b_bg, b_str = "#1E293B", final_stroke
            b_col = _ensure_readable_fg(final_stroke, b_bg)
            ico_col = "#E2E8F0" if _is_dark_hex(final_stroke) else final_stroke
        elif is_mono:
            b_bg, b_str, b_col, ico_col = "#E5E5E5", "#A3A3A3", "#111111", "#333333"
        else:
            b_bg = "#FEE2E2" if is_hero else "#DBEAFE"
            b_str = "#FCA5A5" if is_hero else "#93C5FD"
            b_col = "#B91C1C" if is_hero else "#1E40AF"
            ico_col = "#B91C1C" if is_hero else final_stroke
        self.add_rect(x + 14.0, y + cap_h + 8.0, bw, 18.0, bg=b_bg, stroke=b_str, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 18.0, y + cap_h + 10.0, badge, font_size=9, font_family=2, color=b_col, frame_id=frame_id)
        self.add_icon(icon or "database", x + w - 30.0, y + cap_h + 8.0, size=18.0, color=ico_col, frame_id=frame_id)

        # 4. Título y Subtítulo en zona central despejada
        tit_y = y + cap_h + 32.0
        self.add_text(x + 14.0, tit_y, wrapped_title, font_size=13, font_family=2, color=eff_text, frame_id=frame_id)
        if wrapped_sub:
            sub_y = tit_y + tit_lines * 17.5 + 3.0
            self.add_text(x + 14.0, sub_y, wrapped_sub, font_size=10, font_family=2, color=eff_sub, frame_id=frame_id)

        return container

    def add_streaming_pipe(self, x: float, y: float, w: float, h: float,
                           title: str, topics: List[str],
                           badge: str = "STREAMING", is_hero: bool = False,
                           bg: str = "#EEF2FF", stroke: str = "#4F46E5",
                           text_color: Optional[str] = None,
                           icon: str = "queue",
                           frame_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Crea una primitiva morfológica de Tubería / Cola / Bus de Eventos segmentado.
        """
        if is_hero and bg == "#EEF2FF" and stroke == "#4F46E5":
            final_stroke, final_bg = "#D93829", "#FFF5F2"
        else:
            final_stroke, final_bg = stroke, bg
        is_dark = self._is_bg_dark(final_bg)
        is_mono = (not is_dark) and _is_gray_hex(final_bg) and _is_gray_hex(final_stroke) and (text_color in (None, "#111111", "#333333", "#0C0C0C"))
        eff_text = text_color or ("#F8FAFC" if is_dark else ("#111111" if is_mono else "#0F172A"))

        bw = max(70.0, len(badge) * 7.2 + 16.0)
        head_avail = max(80.0, w - (bw + 66.0))
        wrapped_title = _wrap_text(title.upper(), head_avail, 11)
        head_lines = len(wrapped_title.split("\n"))
        topics_y = y + 38.0 + max(0, head_lines - 1) * 14.0
        eff_h = max(h, (topics_y - y) + 46.0)

        container = self.add_rect(x, y, w, eff_h, bg=final_bg, stroke=final_stroke, stroke_w=1.8, roundness_type=3, frame_id=frame_id)

        # Cabecera de Stream
        if is_dark:
            b_bg, b_str = "#1E293B", final_stroke
            b_col = _ensure_readable_fg(final_stroke, b_bg)
            ico_col = "#E2E8F0" if _is_dark_hex(final_stroke) else final_stroke
        elif is_mono:
            b_bg, b_str, b_col, ico_col = "#E5E5E5", "#A3A3A3", "#111111", "#333333"
        else:
            b_bg = "#E0E7FF"
            b_str = "#C7D2FE"
            b_col = "#3730A3"
            ico_col = final_stroke
        self.add_rect(x + 12.0, y + 10.0, bw, 20.0, bg=b_bg, stroke=b_str, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 16.0, y + 12.0, badge, font_size=10, font_family=2, color=b_col, frame_id=frame_id)
        self.add_text(x + 16.0 + bw + 8.0, y + 12.0, wrapped_title, font_size=11, font_family=2, color=eff_text, frame_id=frame_id)
        self.add_icon(icon or "queue", x + w - 34.0, y + 10.0, size=18.0, color=ico_col, frame_id=frame_id)

        # Slots de partición horizontal
        slot_cnt = len(topics)
        slot_w = (w - 30.0 - (slot_cnt - 1) * 8.0) / max(1, slot_cnt)
        slot_bg = "#0F172A" if is_dark else "#FFFFFF"
        slot_txt = "#E2E8F0" if is_dark else ("#222222" if is_mono else "#1E293B")
        for i, top in enumerate(topics):
            sx = x + 15.0 + i * (slot_w + 8.0)
            sh = max(32.0, eff_h - (topics_y - y) - 10.0)
            self.add_rect(sx, topics_y, slot_w, sh, bg=slot_bg, stroke=final_stroke, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            top_wrapped = _wrap_text(f"▸ {top}", max(40.0, slot_w - 14.0), 10)
            self.add_text(sx + 8.0, topics_y + max(6.0, (sh - len(top_wrapped.split("\n")) * 13.0) * 0.5), top_wrapped, font_size=10, font_family=3, color=slot_txt, frame_id=frame_id)

        return container

    def add_security_barrier(self, x: float, y: float, w: float, h: float,
                             title: str, rules: List[str],
                             badge: str = "WAF / FIREWALL",
                             bg: str = "#F8FAFC", stroke: str = "#64748B",
                             text_color: Optional[str] = None,
                             icon: str = "shield",
                             frame_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Crea una barrera perimetral de seguridad Zero-Trust con altura automática para sus reglas.
        """
        is_dark = self._is_bg_dark(bg)
        is_mono = (not is_dark) and _is_gray_hex(bg) and _is_gray_hex(stroke) and (text_color in (None, "#111111", "#333333", "#0C0C0C"))
        eff_text = text_color or ("#F8FAFC" if is_dark else ("#111111" if is_mono else "#0F172A"))
        eff_rule_col = "#CBD5E1" if is_dark else ("#333333" if is_mono else "#334155")
        head_bg = "#1E293B" if is_dark else ("#EEEEEE" if is_mono else "#F1F5F9")
        head_stroke = stroke if is_dark else ("#CCCCCC" if is_mono else "#CBD5E1")

        wrapped_rules = [_wrap_text(f"• {r}", max(80.0, w - 32.0), 11) for r in rules]
        total_rule_lines = sum(len(wr.split("\n")) for wr in wrapped_rules)
        effective_h = max(h, 46.0 + max(1, total_rule_lines) * 20.0 + 12.0)

        container = self.add_rect(x, y, w, effective_h, bg=bg, stroke=stroke, stroke_w=1.5, stroke_style="dashed", roundness_type=3, frame_id=frame_id)

        # Barra superior con escudo
        self.add_rect(x, y, w, 32.0, bg=head_bg, stroke=head_stroke, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        self.add_icon(icon or "shield", x + 12.0, y + 6.0, size=20.0, color=eff_text, frame_id=frame_id)
        hdr_txt = _wrap_text(f"{title.upper()} ({badge})", max(80.0, w - 50.0), 11).split("\n")[0]
        self.add_text(x + 38.0, y + 8.0, hdr_txt, font_size=11, font_family=2, color=eff_text, frame_id=frame_id)

        # Reglas sin desbordamiento ni colisión con el borde inferior
        cur_ry = y + 42.0
        for wr in wrapped_rules:
            self.add_text(x + 16.0, cur_ry, wr, font_size=11, font_family=2, color=eff_rule_col, frame_id=frame_id)
            cur_ry += len(wr.split("\n")) * 19.0 + 3.0

        return container

    def add_actor_node(self, x: float, y: float, w: float, h: float,
                       name: str, role: str, icon: str = "user",
                       is_hero: bool = False,
                       bg: str = "#FFFFFF", stroke: str = "#94A3B8",
                       text_color: Optional[str] = None,
                       frame_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Crea un nodo de Actor / Usuario en pastilla compacta con avatar integrado.
        """
        if is_hero and bg == "#FFFFFF" and stroke == "#94A3B8":
            final_bg, final_stroke = "#FFF5F2", "#D93829"
        else:
            final_bg, final_stroke = bg, stroke
        is_dark = self._is_bg_dark(final_bg)
        is_mono = (not is_dark) and _is_gray_hex(final_bg) and _is_gray_hex(final_stroke) and (text_color in (None, "#111111", "#333333", "#0C0C0C"))
        eff_text = text_color or ("#F8FAFC" if is_dark else ("#111111" if is_mono else "#0F172A"))
        eff_sub = "#CBD5E1" if is_dark else ("#555555" if is_mono else "#475569")
        avatar_bg = "#1E293B" if is_dark else ("#EEEEEE" if is_mono else "#F1F5F9")
        icon_col = ("#E2E8F0" if _is_dark_hex(final_stroke) else final_stroke) if is_dark else ("#333333" if is_mono else ("#334155" if _is_gray_hex(final_stroke) else final_stroke))

        usable_w = max(60.0, w - 70.0)
        wrapped_name = _wrap_text(name, usable_w, 13)
        wrapped_role = _wrap_text(role.upper(), usable_w, 9)
        n_lines = len(wrapped_name.split("\n"))
        r_lines = len(wrapped_role.split("\n"))
        eff_h = max(h, 24.0 + n_lines * 18.0 + r_lines * 13.0)

        container = self.add_rect(x, y, w, eff_h, bg=final_bg, stroke=final_stroke, stroke_w=1.5, roundness_type=3, frame_id=frame_id)

        # Avatar circular
        self.add_ellipse(x + 12.0, y + 10.0, 36.0, 36.0, bg=avatar_bg, stroke=final_stroke, stroke_w=1.2, frame_id=frame_id)
        self.add_icon(icon, x + 20.0, y + 18.0, size=20.0, color=icon_col, frame_id=frame_id)

        # Texto
        self.add_text(x + 58.0, y + 12.0, wrapped_name, font_size=13, font_family=2, color=eff_text, frame_id=frame_id)
        self.add_text(x + 58.0, y + 14.0 + n_lines * 17.0, wrapped_role, font_size=9, font_family=3, color=eff_sub, frame_id=frame_id)

        return container

    def add_radial_cluster(self, cx: float, cy: float, radius: float,
                           hub_title: str, satellites: List[Dict[str, Any]],
                           badge: str = "CORE HUB", is_hero: bool = True,
                           frame_id: Optional[str] = None):
        """
        Genera una topología radial real (Arquetipo A / El Cerebro) con Hub central y satélites orbitando.
        """
        # 1. Hub Central
        hw, hh = 240.0, 110.0
        hx = cx - (hw * 0.5)
        hy = cy - (hh * 0.5)
        hub_elem = self.add_quad_card(hx, hy, hw, hh, hub_title, sublabel="Núcleo Central", badge=badge, is_hero=is_hero, font_size=15, frame_id=frame_id)

        # 2. Satélites orbitando
        sat_count = len(satellites)
        if sat_count == 0:
            return

        angle_step = (2 * math.pi) / sat_count
        for i, sat in enumerate(satellites):
            angle = i * angle_step - (math.pi / 2.0)
            sx = cx + radius * math.cos(angle)
            sy = cy + radius * math.sin(angle)
            sw, sh = 200.0, 85.0
            spx = sx - (sw * 0.5)
            spy = sy - (sh * 0.5)

            # Tarjeta de satélite
            s_tit = sat.get("title", f"Satellite {i+1}")
            s_sub = sat.get("sublabel", "")
            s_badge = sat.get("badge", f"SAT {i+1}")
            s_icon = sat.get("icon", "server")
            self.add_quad_card(spx, spy, sw, sh, s_tit, sublabel=s_sub, badge=s_badge, icon=s_icon, font_size=13, frame_id=frame_id)

            # Flecha radial bidireccional / ortogonal
            self.add_arrow(cx + (hw * 0.5 * math.cos(angle)),
                           cy + (hh * 0.5 * math.sin(angle)),
                           spx + (sw * 0.5) - (sw * 0.5 * math.cos(angle)),
                           spy + (sh * 0.5) - (sh * 0.5 * math.sin(angle)),
                           stroke="#94A3B8", stroke_w=1.2, dashed=True, frame_id=frame_id)

    def add_split_duel(self, x: float, y: float, w: float, h: float,
                       left_title: str, left_items: List[str],
                       right_title: str, right_items: List[str],
                       left_label: str = "ANTES (LEGACY)", right_label: str = "DESPUÉS (TARGET)",
                       frame_id: Optional[str] = None):
        """
        Genera un Duelo Comparativo (Arquetipo D / El Duelo VS) con paneles contrastados.
        """
        col_w = (w - 40.0) * 0.5

        # Columna Izquierda (Legacy / Fricción)
        self.add_rect(x, y, col_w, h, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.5, roundness_type=3, frame_id=frame_id)
        self.add_rect(x, y, col_w, 36.0, bg="#F1F5F9", stroke="#CBD5E1", stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 16.0, y + 10.0, f"[LEGACY] {left_label.upper()} — {left_title}", font_size=13, font_family=2, color="#991B1B", frame_id=frame_id)
        for i, item in enumerate(left_items):
            self.add_text(x + 16.0, y + 52.0 + i * 26.0, f"[-] {item}", font_size=12, font_family=2, color="#475569", frame_id=frame_id)

        # Columna Derecha (Target / Solución Hero)
        rx = x + col_w + 40.0
        self.add_rect(rx, y, col_w, h, bg="#F0FDF4", stroke="#86EFAC", stroke_w=2.0, roundness_type=3, frame_id=frame_id)
        self.add_rect(rx, y, col_w, 36.0, bg="#DCFCE7", stroke="#86EFAC", stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        self.add_text(rx + 16.0, y + 10.0, f"[TARGET] {right_label.upper()} — {right_title}", font_size=13, font_family=2, color="#166534", frame_id=frame_id)
        for j, ritem in enumerate(right_items):
            self.add_text(rx + 16.0, y + 52.0 + j * 26.0, f"[+] {ritem}", font_size=12, font_family=2, color="#15803D", frame_id=frame_id)

        # Conector central VS
        self.add_rect(x + col_w + 3.0, y + (h * 0.5) - 14.0, 34.0, 28.0, bg="#0F172A", stroke="#0F172A", stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        self.add_text(x + col_w + 11.0, y + (h * 0.5) - 7.0, "VS", font_size=10, font_family=3, color="#FFFFFF", frame_id=frame_id)

    def add_code_block(self, x: float, y: float, w: float, h: float,
                       title: str, code_lines: Union[List[str], str],
                       lang: str = "PYTHON", is_dark: bool = True,
                       frame_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Crea un bloque de código / terminal interactivo con barra de título, controles de ventana y sintaxis legible.
        """
        bg_color = "#0F172A" if is_dark else "#F8FAFC"
        stroke_color = "#334155" if is_dark else "#CBD5E1"
        header_bg = "#1E293B" if is_dark else "#F1F5F9"
        text_color = "#38BDF8" if is_dark else "#0F172A"
        code_color = "#E2E8F0" if is_dark else "#1E293B"

        container = self.add_rect(x, y, w, h, bg=bg_color, stroke=stroke_color, stroke_w=1.2, roundness_type=3, frame_id=frame_id)
        
        # Barra superior de terminal
        head_h = 28.0
        self.add_rect(x, y, w, head_h, bg=header_bg, stroke=stroke_color, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        
        # 3 botones de ventana (macOS dots)
        dots = [("#EF4444", 12.0), ("#F59E0B", 24.0), ("#10B981", 36.0)]
        for dot_col, dot_x in dots:
            self.add_ellipse(x + dot_x, y + 9.0, 8.0, 8.0, bg=dot_col, stroke=dot_col, stroke_w=1.0, frame_id=frame_id)
            
        # Título y Lenguaje
        self.add_text(x + 54.0, y + 7.0, title, font_size=10, font_family=3, color=text_color, frame_id=frame_id)
        self.add_text(x + w - len(lang) * 7.0 - 16.0, y + 7.0, lang.upper(), font_size=9, font_family=3, color="#64748B", frame_id=frame_id)
        
        # Código interno con formato
        code_text = "\n".join(code_lines) if isinstance(code_lines, list) else str(code_lines)
        self.add_text(x + 14.0, y + 36.0, code_text, font_size=9, font_family=3, color=code_color, frame_id=frame_id)
        return container

    def add_uml_class(self, x: float, y: float, w: float, h: float,
                      class_name: str, stereotype: str = "",
                      attributes: Optional[List[str]] = None,
                      methods: Optional[List[str]] = None,
                      is_hero: bool = False,
                      frame_id: Optional[str] = None):
        """Crea una clase UML completa con 3 compartimentos y altura autoajustada."""
        final_bg = "#FFF5F2" if is_hero else "#FFFFFF"
        final_stroke = "#D93829" if is_hero else "#0F172A"
        header_h = 38.0 if stereotype else 28.0
        attr_cnt = len(attributes) if attributes else 0
        meth_cnt = len(methods) if methods else 0
        needed_h = header_h + 10.0 + attr_cnt * 18.0 + 16.0 + meth_cnt * 18.0 + 12.0
        eff_h = max(h, needed_h)

        # Contenedor principal
        self.add_rect(x, y, w, eff_h, bg=final_bg, stroke=final_stroke, stroke_w=1.8 if is_hero else 1.5, roundness_type=3, frame_id=frame_id)

        # Cabecera
        self.add_rect(x, y, w, header_h, bg="#F1F5F9" if not is_hero else "#FFE4E1", stroke=final_stroke, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        if stereotype:
            self.add_text(x + 10.0, y + 4.0, f"<<{stereotype}>>", font_size=9, font_family=3, color="#475569", frame_id=frame_id)
            self.add_text(x + 10.0, y + 18.0, class_name, font_size=12, font_family=3, color="#0F172A", frame_id=frame_id)
        else:
            self.add_text(x + 10.0, y + 6.0, class_name, font_size=12, font_family=3, color="#0F172A", frame_id=frame_id)

        cur_y = y + header_h + 8.0
        if attributes:
            for attr in attributes:
                self.add_text(x + 12.0, cur_y, f"+ {attr}", font_size=10, font_family=3, color="#334155", frame_id=frame_id)
                cur_y += 18.0

        self.add_line(x, cur_y + 4.0, x + w, cur_y + 4.0, stroke="#CBD5E1", stroke_w=1.0, frame_id=frame_id)
        cur_y += 12.0

        if methods:
            for meth in methods:
                self.add_text(x + 12.0, cur_y, f"+ {meth}()", font_size=10, font_family=3, color="#0F172A", frame_id=frame_id)
                cur_y += 18.0

    def add_k8s_node(self, x: float, y: float, w: float, h: float,
                     node_name: str, role: str = "Worker Node",
                     pods: Optional[List[Dict[str, str]]] = None,
                     is_hero: bool = False, frame_id: Optional[str] = None):
        """Crea un nodo de Kubernetes con Kubelet, Kube-Proxy y cápsulas Pod simétricas."""
        final_bg = "#F8FAFC" if not is_hero else "#FFF5F2"
        final_stroke = "#0369A1" if not is_hero else "#B91C1C"

        self.add_rect(x, y, w, h, bg=final_bg, stroke=final_stroke, stroke_w=1.8, stroke_style="dashed", roundness_type=3, frame_id=frame_id)
        self.add_rect(x, y, w, 32.0, bg="#E0F2FE" if not is_hero else "#FFE4E1", stroke=final_stroke, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 12.0, y + 8.0, f"NODE: {node_name.upper()} ({role.upper()})", font_size=11, font_family=3, color="#0369A1" if not is_hero else "#B91C1C", frame_id=frame_id)

        # Kubelet & Proxy simétricos
        kp_w = (w - 32.0) * 0.5
        self.add_rect(x + 12.0, y + 42.0, kp_w, 26.0, bg="#FFFFFF", stroke="#94A3B8", stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 18.0, y + 48.0, "kubelet (Agent)", font_size=9, font_family=3, color="#334155", frame_id=frame_id)

        self.add_rect(x + 20.0 + kp_w, y + 42.0, kp_w, 26.0, bg="#FFFFFF", stroke="#94A3B8", stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 26.0 + kp_w, y + 48.0, "kube-proxy (IPVS)", font_size=9, font_family=3, color="#334155", frame_id=frame_id)

        # Pods simétricos (12px margen izq/der)
        if pods:
            n_pods = len(pods)
            pod_w = max(50.0, (w - 24.0 - (n_pods - 1) * 8.0) / n_pods)
            for p_idx, pod in enumerate(pods):
                px = x + 12.0 + p_idx * (pod_w + 8.0)
                py = y + 78.0
                ph = h - 90.0
                p_name = pod if isinstance(pod, str) else pod.get('name', 'app')
                p_img = "v1.28" if isinstance(pod, str) else pod.get('image', 'v1')
                p_status = "Running" if isinstance(pod, str) else pod.get('status', 'Running')
                self.add_rect(px, py, pod_w, ph, bg="#FFFFFF", stroke="#0369A1", stroke_w=1.2, roundness_type=3, frame_id=frame_id)
                self.add_text(px + 8.0, py + 8.0, f"POD: {p_name}", font_size=10, font_family=3, color="#0369A1", frame_id=frame_id)
                self.add_text(px + 8.0, py + 26.0, f"Image: {p_img}\nStatus: {p_status}", font_size=9, font_family=3, color="#475569", frame_id=frame_id)

    def add_cornell_notes(self, x: float, y: float, w: float, h: float,
                          topic: str, cues: List[str], notes: List[str], summary: str,
                          frame_id: Optional[str] = None):
        """Crea una estructura de apuntes Cornell profesional (Cues 30%, Notes 70%, Summary inferior)."""
        self.add_rect(x, y, w, h, bg="#FFFFFF", stroke="#CBD5E1", stroke_w=1.8, roundness_type=3, frame_id=frame_id)
        
        # Header
        self.add_rect(x, y, w, 40.0, bg="#FFF5F2", stroke="#D93829", stroke_w=1.2, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 16.0, y + 12.0, f"APUNTES CORNELL: {topic.upper()}", font_size=12, font_family=3, color="#D93829", frame_id=frame_id)
        
        body_h = h - 130.0
        cue_w = w * 0.28
        note_w = w - cue_w - 20.0
        
        # Cue Column (Preguntas / Ideas Clave)
        self.add_rect(x + 10.0, y + 50.0, cue_w, body_h, bg="#F8FAFC", stroke="#E2E8F0", stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 18.0, y + 58.0, "IDEAS CLAVE & CUES", font_size=10, font_family=3, color="#64748B", frame_id=frame_id)
        for i, cue in enumerate(cues):
            self.add_text(x + 18.0, y + 84.0 + i * 26.0, f"* {cue}", font_size=10, font_family=3, color="#0F172A", frame_id=frame_id)
            
        # Notes Column (Notas de Clase)
        self.add_rect(x + cue_w + 16.0, y + 50.0, note_w, body_h, bg="#FFFFFF", stroke="#E2E8F0", stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        self.add_text(x + cue_w + 24.0, y + 58.0, "NOTAS DETALLADAS & EJEMPLOS", font_size=10, font_family=3, color="#64748B", frame_id=frame_id)
        for j, note in enumerate(notes):
            self.add_text(x + cue_w + 24.0, y + 84.0 + j * 24.0, f"- {note}", font_size=10, font_family=3, color="#334155", frame_id=frame_id)
            
    def add_a3_report(self, x: float, y: float, w: float, h: float,
                      title: str, sections: Optional[List[Dict[str, Any]]] = None, frame_id: Optional[str] = None):
        """Crea una estructura de reporte ejecutivo Toyota A3 de 7 bloques asimétricos."""
        self.add_rect(x, y, w, h, bg="#FFFFFF", stroke="#0F172A", stroke_w=2.0, roundness_type=3, frame_id=frame_id)
        
        # Título
        self.add_rect(x, y, w, 36.0, bg="#FFF5F2", stroke="#D93829", stroke_w=1.2, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 16.0, y + 10.0, f"TOYOTA A3 PROBLEM SOLVING REPORT: {title.upper()}", font_size=12, font_family=3, color="#D93829", frame_id=frame_id)
        
        col_w = (w - 30.0) * 0.5
        top_h = (h - 60.0) * 0.48
        bot_h = (h - 60.0) * 0.48
        
        # Columna Izquierda: 1. Background / 2. Current State / 3. Target State
        self.add_rect(x + 10.0, y + 46.0, col_w, top_h, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.2, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 18.0, y + 54.0, "1. CONTEXTO & ESTADO ACTUAL", font_size=11, font_family=3, color="#0F172A", frame_id=frame_id)
        self.add_text(x + 18.0, y + 78.0, "• Identificación de pérdidas de tiempo y fricción.\n• Diagrama de flujo actual del proceso.\n• Cuantificación del problema en horas/semana.", font_size=10, font_family=3, color="#475569", frame_id=frame_id)
        
        self.add_rect(x + 10.0, y + 56.0 + top_h, col_w, bot_h, bg="#FFF5F2", stroke="#D93829", stroke_w=1.5, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 18.0, y + 64.0 + top_h, "2. ANÁLISIS DE CAUSA RAÍZ (5 PORQUÉS)", font_size=11, font_family=3, color="#D93829", frame_id=frame_id)
        self.add_text(x + 18.0, y + 88.0 + top_h, "1. ¿Por qué se retrasa? -> Alineación manual lenta.\n2. ¿Por qué manual? -> Sin arquetipos automáticos.\n3. ¿Por qué? -> Causa raíz: Falta de generadores modulares.", font_size=10, font_family=3, color="#334155", frame_id=frame_id)
        
        # Columna Derecha: 4. Contramedidas / 5. Plan de Acción / 6. Seguimiento
        rx = x + 20.0 + col_w
        self.add_rect(rx, y + 46.0, col_w, top_h, bg="#F0FDF4", stroke="#86EFAC", stroke_w=1.5, roundness_type=3, frame_id=frame_id)
        self.add_text(rx + 18.0, y + 54.0, "3. CONTRAMEDIDAS PROPUESTAS", font_size=11, font_family=3, color="#166534", frame_id=frame_id)
        self.add_text(rx + 18.0, y + 78.0, "[+] Constructor de 150 plantillas ricas especializadas.\n[+] Eliminación del 100% de placeholders genéricos.\n[+] Auditoría continua de consistencia visual VCS >= 99.", font_size=10, font_family=3, color="#15803D", frame_id=frame_id)
        
        self.add_rect(rx, y + 56.0 + top_h, col_w, bot_h, bg="#FFFFFF", stroke="#CBD5E1", stroke_w=1.2, roundness_type=3, frame_id=frame_id)
        self.add_text(rx + 18.0, y + 64.0 + top_h, "4. PLAN DE EJECUCIÓN & SEGUIMIENTO (PDCA)", font_size=11, font_family=3, color="#0F172A", frame_id=frame_id)
        self.add_text(rx + 18.0, y + 88.0 + top_h, "• Semana 1: Regenerar las 150 plantillas con datos reales.\n• Semana 2: Validación cruzada de SVG y Excalidraw.\n• Métricas: VCS > 99.0 | 0 Emojis | 100% Diversidad.", font_size=10, font_family=3, color="#475569", frame_id=frame_id)

    def add_kanban_board(self, x: float, y: float, w: float, h: float,
                         board_title: str, columns: List[Dict[str, Any]], frame_id: Optional[str] = None):
        """Crea un tablero Kanban ágil multicolumna con tarjetas estructuradas."""
        col_count = max(1, len(columns))
        col_w = (w - (col_count - 1) * 15.0) / col_count
        
        for i, col in enumerate(columns):
            cx = x + i * (col_w + 15.0)
            is_hero_col = col.get("is_hero", False)
            col_bg = "#FFF5F2" if is_hero_col else "#F8FAFC"
            col_stroke = "#D93829" if is_hero_col else "#CBD5E1"
            
            # Contenedor columna
            self.add_rect(cx, y, col_w, h, bg=col_bg, stroke=col_stroke, stroke_w=1.5, roundness_type=3, frame_id=frame_id)
            
            # Cabecera columna
            self.add_rect(cx, y, col_w, 36.0, bg="#FFFFFF", stroke=col_stroke, stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            self.add_text(cx + 12.0, y + 10.0, f"{col.get('title', 'Column').upper()} ({len(col.get('cards', []))})", font_size=11, font_family=3, color="#D93829" if is_hero_col else "#0F172A", frame_id=frame_id)
            
            # Tarjetas
            card_y = y + 46.0
            for card in col.get("cards", []):
                self.add_rect(cx + 8.0, card_y, col_w - 16.0, 75.0, bg="#FFFFFF", stroke="#CBD5E1", stroke_w=1.2, roundness_type=3, frame_id=frame_id)
                self.add_text(cx + 16.0, card_y + 8.0, card.get("title", "Task"), font_size=11, font_family=3, color="#0F172A", frame_id=frame_id)
                self.add_text(cx + 16.0, card_y + 26.0, card.get("desc", ""), font_size=9, font_family=3, color="#64748B", frame_id=frame_id)
                
                tag = card.get("tag", "P1")
                self.add_rect(cx + col_w - 65.0, card_y + 48.0, 48.0, 18.0, bg="#FFF5F2" if tag in ["P0", "P1", "BUG"] else "#F1F5F9", stroke="#D93829" if tag in ["P0", "P1", "BUG"] else "#CBD5E1", stroke_w=1.0, roundness_type=3, frame_id=frame_id)
                self.add_text(cx + col_w - 55.0, card_y + 52.0, tag, font_size=8, font_family=3, color="#D93829" if tag in ["P0", "P1", "BUG"] else "#475569", frame_id=frame_id)
                
                card_y += 85.0

    def add_legend_footer(self, x: float, y: float, w: float,
                          swatches: Optional[List[Dict[str, Any]]] = None,
                          note: Optional[str] = None,
                          mono: Optional[bool] = None,
                          frame_id: Optional[str] = None):
        """Crea el bloque inferior de leyenda estructurada y filosofía editorial con adaptación a tema oscuro y monocromo."""
        dark_canvas = _is_dark_hex(self.bg_color)
        is_mono = bool(mono) if mono is not None else (
            (not dark_canvas)
            and _is_gray_hex(self.bg_color)
            and bool(swatches)
            and all(_is_gray_hex(str(sw.get("bg", "#FFFFFF"))) and _is_gray_hex(str(sw.get("stroke", "#111111"))) for sw in swatches)
        )
        muted_col = "#94A3B8" if dark_canvas else ("#555555" if is_mono else "#475569")
        txt_col = "#E2E8F0" if dark_canvas else ("#222222" if is_mono else "#334155")
        self.add_text(x, y, "LEGEND", font_size=11, font_family=2, color=muted_col, frame_id=frame_id)
        
        cur_x = x + 70.0
        if swatches:
            for sw in swatches:
                label = sw.get("label", "")
                bg = sw.get("bg", "#1E293B" if dark_canvas else "#FFFFFF")
                stroke = sw.get("stroke", "#38BDF8" if dark_canvas else "#0C0C0C")
                is_dashed = sw.get("dashed", False)
                is_arrow = sw.get("is_arrow", False)
                
                if is_arrow:
                    self.add_line(cur_x, y + 8.0, cur_x + 30.0, y + 8.0, stroke=stroke, stroke_w=1.5, dashed=is_dashed, frame_id=frame_id)
                    cur_x += 38.0
                else:
                    self.add_rect(cur_x, y, 24.0, 14.0, bg=bg, stroke=stroke, stroke_w=1.5, roundness_type=3, frame_id=frame_id)
                    cur_x += 30.0
                    
                self.add_text(cur_x, y + 1.0, label, font_size=11, font_family=2, color=txt_col, frame_id=frame_id)
                cur_x += len(label) * 7.5 + 25.0
                
        if note:
            note_lines = note.split("\n")
            note_w = max((len(l) for l in note_lines), default=4) * (11 * 0.80) + 35.0
            # Si no cabe a la derecha de los swatches, ubicarlo en la siguiente línea
            if cur_x + note_w > x + w - 20.0:
                self.add_text(x, y + 24.0, note, font_size=11, font_family=2, color=muted_col, frame_id=frame_id)
            else:
                self.add_text(x + w - note_w, y + 1.0, note, font_size=11, font_family=2, color=muted_col, frame_id=frame_id)

    def add_radar_chart(self, cx: float, cy: float, rad: float,
                        axes: List[str], scores: List[float],
                        title: str = "RADAR EVALUATION",
                        frame_id: Optional[str] = None):
        """Crea un gráfico de radar polar profesional con círculos concéntricos y polígono de datos."""
        import math
        n = len(axes)
        if n < 3:
            return
            
        # Concéntricos
        for r_fac in [0.33, 0.66, 1.0]:
            p_rad = rad * r_fac
            for i in range(n):
                a1 = (i * 2 * math.pi / n) - (math.pi / 2)
                a2 = ((i + 1) * 2 * math.pi / n) - (math.pi / 2)
                x1, y1 = cx + p_rad * math.cos(a1), cy + p_rad * math.sin(a1)
                x2, y2 = cx + p_rad * math.cos(a2), cy + p_rad * math.sin(a2)
                self.add_line(x1, y1, x2, y2, stroke="#CBD5E1", stroke_w=1.0, dashed=True, frame_id=frame_id)
                
        # Ejes radiales
        for i, ax_name in enumerate(axes):
            angle = (i * 2 * math.pi / n) - (math.pi / 2)
            sx = cx + rad * math.cos(angle)
            sy = cy + rad * math.sin(angle)
            self.add_line(cx, cy, sx, sy, stroke="#94A3B8", stroke_w=1.2, frame_id=frame_id)
            lx = cx + (rad + 30.0) * math.cos(angle) - 30.0
            ly = cy + (rad + 18.0) * math.sin(angle) - 8.0
            self.add_text(lx, ly, ax_name, font_size=10, font_family=3, color="#0F172A", frame_id=frame_id)
            
        # Polígono de datos
        pts = []
        for i, sc in enumerate(scores):
            sc_val = min(1.0, max(0.0, sc))
            angle = (i * 2 * math.pi / n) - (math.pi / 2)
            pts.append((cx + (rad * sc_val) * math.cos(angle), cy + (rad * sc_val) * math.sin(angle)))
            
        for i in range(len(pts)):
            p1 = pts[i]
            p2 = pts[(i + 1) % len(pts)]
            self.add_line(p1[0], p1[1], p2[0], p2[1], stroke="#D93829", stroke_w=2.2, frame_id=frame_id)
            self.add_ellipse(p1[0] - 4.0, p1[1] - 4.0, 8.0, 8.0, bg="#D93829", stroke="#FFFFFF", stroke_w=1.5, frame_id=frame_id)

    # ═════════════════════════════════════════════════════════════════════════
    # VARIANTES DE RENDERIZADO DE COMPONENTES (ANTI-DASHBOARD GRAMMARS)
    # ═════════════════════════════════════════════════════════════════════════

    def add_technical_node(self, x: float, y: float, w: float, h: float,
                           title: str, sublabel: str = "",
                           node_type: str = "SERVICE",
                           is_hero: bool = False,
                           stroke: str = "#0F172A",
                           bg: str = "#FFFFFF",
                           title_color: Optional[str] = None,
                           sublabel_color: Optional[str] = None,
                           badge_color: Optional[str] = None,
                           icon: Optional[str] = None,
                           frame_id: Optional[str] = None) -> str:
        """
        Renderiza un nodo técnico de ingeniería de sistemas puro con wrapping,
        desplazamiento vertical dinámico anti-colisión y contraste adaptativo.
        """
        if is_hero and bg == "#FFFFFF" and stroke == "#0F172A":
            final_stroke, final_bg = "#2563EB", "#F8FAFC"
        else:
            final_stroke = "#2563EB" if (is_hero and stroke == "#0F172A") else stroke
            final_bg = bg
        final_stroke_w = 2.0 if is_hero else 1.2
        is_dark = self._is_bg_dark(final_bg)

        eff_badge_col = badge_color or (final_stroke if (is_hero or is_dark) else "#64748B")
        eff_title_col = title_color or ("#F8FAFC" if is_dark else "#0F172A")
        eff_sub_col = sublabel_color or ("#94A3B8" if is_dark else "#475569")

        has_corner_icon = bool(icon)
        usable_w = max(60.0, w - (42.0 if has_corner_icon else 24.0))
        wrapped_title = _wrap_text(title, usable_w, 11)
        wrapped_sub = _wrap_text(sublabel, usable_w, 8) if sublabel else ""

        title_y = y + 26.0 if (node_type or has_corner_icon) else y + 12.0
        tit_lines = len(wrapped_title.split("\n"))
        sub_y = title_y + tit_lines * (11 * 1.35) + 4.0
        sub_lines = len(wrapped_sub.split("\n")) if wrapped_sub else 0
        eff_h = max(h, (sub_y - y) + (sub_lines * (8 * 1.35) if sub_lines else 0.0) + 12.0)

        container = self.add_rect(x, y, w, eff_h, bg=final_bg, stroke=final_stroke, stroke_w=final_stroke_w, roundness_type=None, frame_id=frame_id)

        if node_type:
            self.add_text(x + 12.0, y + 10.0, f"[ {node_type.upper()} ]", font_size=8, font_family=3, color=eff_badge_col, frame_id=frame_id)

        if has_corner_icon:
            ico_col = "#E2E8F0" if (is_dark and _is_dark_hex(final_stroke)) else (final_stroke if not is_dark else "#38BDF8")
            self.add_icon(icon, x + w - 26.0, y + 8.0, size=18.0, color=ico_col, frame_id=frame_id)

        self.add_text(x + 12.0, title_y, wrapped_title, font_size=11, font_family=2, color=eff_title_col, frame_id=frame_id)

        if wrapped_sub:
            self.add_text(x + 12.0, sub_y, wrapped_sub, font_size=8, font_family=2, color=eff_sub_col, frame_id=frame_id)

        return container

    def add_compact_node(self, x: float, y: float, w: float, h: float,
                         title: str, sublabel: str = "",
                         stroke: str = "#334155",
                         bg: str = "#FFFFFF",
                         frame_id: Optional[str] = None) -> str:
        """Renderiza una caja compacta sobria con wrapping seguro."""
        is_dark = self._is_bg_dark(bg)
        eff_title = "#F8FAFC" if is_dark else "#0F172A"
        eff_sub = "#94A3B8" if is_dark else "#64748B"
        usable_w = max(50.0, w - 20.0)
        w_tit = _wrap_text(title, usable_w, 10)
        w_sub = _wrap_text(sublabel, usable_w, 8) if sublabel else ""
        tit_lines = len(w_tit.split("\n"))
        sub_y = y + 10.0 + tit_lines * 13.5 + 3.0
        eff_h = max(h, (sub_y - y) + (len(w_sub.split("\n")) * 11.0 if w_sub else 0.0) + 10.0)

        container = self.add_rect(x, y, w, eff_h, bg=bg, stroke=stroke, stroke_w=1.0, roundness_type=None, frame_id=frame_id)
        self.add_text(x + 10.0, y + 10.0, w_tit, font_size=10, font_family=2, color=eff_title, frame_id=frame_id)
        if w_sub:
            self.add_text(x + 10.0, sub_y, w_sub, font_size=8, font_family=2, color=eff_sub, frame_id=frame_id)
        return container

    def add_minimal_wire_node(self, x: float, y: float, w: float, h: float,
                              title: str,
                              stroke: str = "#0F172A",
                              frame_id: Optional[str] = None) -> str:
        """Renderiza un nodo alámbrico ultra-limpio sin relleno."""
        container = self.add_rect(x, y, w, h, bg="transparent", stroke=stroke, stroke_w=1.0, roundness_type=None, frame_id=frame_id)
        self.add_text(x + 12.0, y + (h / 2.0) - 6.0, title, font_size=10, font_family=3, color=stroke, frame_id=frame_id)
        return container

    def add_system_boundary(self, x: float, y: float, w: float, h: float,
                            label: str,
                            stroke: str = "#94A3B8",
                            dashed: bool = True,
                            label_bg: Optional[str] = None,
                            frame_id: Optional[str] = None) -> str:
        """Renderiza un límite de sistema o VPC con línea discontinua sobria."""
        dark_canvas = _is_dark_hex(self.bg_color)
        pill_bg = label_bg or (self.bg_color if dark_canvas else "#FFFFFF")
        txt_col = "#CBD5E1" if _is_dark_hex(pill_bg) else "#475569"
        container = self.add_rect(x, y, w, h, bg="transparent", stroke=stroke, stroke_w=1.0, stroke_style="dashed" if dashed else "solid", roundness_type=None, frame_id=frame_id)
        self.add_rect(x + 10.0, y - 9.0, len(label) * 6.5 + 16.0, 18.0, bg=pill_bg, stroke=stroke, stroke_w=1.0, roundness_type=None, frame_id=frame_id)
        self.add_text(x + 16.0, y - 6.0, label.upper(), font_size=8, font_family=3, color=txt_col, frame_id=frame_id)
        return container

    def _resolve_shape_theme(self, bg: Optional[str], stroke: Optional[str], text_color: Optional[str],
                             is_hero: bool, default_bg: str, default_stroke: str) -> Dict[str, Any]:
        """Resuelve paleta coherente para tema claro, oscuro (BLUEPRINT) y monocromo estricto (MONO)."""
        eff_bg = bg or ("#FFF5F2" if is_hero and default_bg == "#FFFFFF" else default_bg)
        eff_stroke = stroke or ("#D93829" if is_hero and default_stroke == "#2563EB" else default_stroke)
        is_dark = self._is_bg_dark(eff_bg)
        is_mono = getattr(self, "monochrome", False) or (
            (not is_dark)
            and _is_gray_hex(eff_bg)
            and _is_gray_hex(eff_stroke)
            and (text_color in (None, "#111111", "#333333", "#0C0C0C", "#222222"))
        )
        eff_text = text_color or ("#F8FAFC" if is_dark else ("#111111" if is_mono else "#0F172A"))
        eff_sub = "#CBD5E1" if is_dark else ("#555555" if is_mono else "#475569")
        if is_dark:
            b_bg = "#1E293B"
            b_stroke = eff_stroke
            b_col = _ensure_readable_fg(eff_stroke if is_hero else "#E2E8F0", b_bg)
            ico_col = "#E2E8F0" if _is_dark_hex(eff_stroke) else eff_stroke
        elif is_mono:
            b_bg, b_stroke, b_col, ico_col = "#E5E5E5", "#A3A3A3", "#111111", "#333333"
        else:
            b_bg = "#FEE2E2" if is_hero else "#F1F5F9"
            b_stroke = "#FCA5A5" if is_hero else "#CBD5E1"
            b_col = "#B91C1C" if is_hero else "#334155"
            ico_col = "#B91C1C" if is_hero else eff_stroke
        return {
            "bg": eff_bg,
            "stroke": eff_stroke,
            "text": eff_text,
            "sub": eff_sub,
            "badge_bg": b_bg,
            "badge_stroke": b_stroke,
            "badge_col": b_col,
            "icon": ico_col,
            "is_dark": is_dark,
            "is_mono": is_mono,
        }

    def add_polygon(self, x: float, y: float, points: List[List[float]],
                    bg: str = "#FFFFFF", stroke: str = "#0C0C0C",
                    stroke_w: float = 1.5, stroke_style: str = "solid",
                    frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea un polígono cerrado nativo con relleno sólido en SVG y Excalidraw."""
        rel = [[float(px), float(py)] for px, py in points]
        if len(rel) >= 3 and (abs(rel[0][0] - rel[-1][0]) > 0.1 or abs(rel[0][1] - rel[-1][1]) > 0.1):
            rel.append([rel[0][0], rel[0][1]])
        xs = [p[0] for p in rel] or [0.0]
        ys = [p[1] for p in rel] or [0.0]
        w = max(1.0, max(xs) - min(xs))
        h = max(1.0, max(ys) - min(ys))
        elem = self._base_element("line", x, y, w, h, stroke, bg,
                                  stroke_w=stroke_w, stroke_style=stroke_style,
                                  roundness=None, frame_id=frame_id)
        elem.update({
            "points": rel,
            "lastCommittedPoint": None,
            "startBinding": None,
            "endBinding": None,
            "startArrowhead": None,
            "endArrowhead": None,
        })
        self.elements.append(elem)
        return elem

    def add_hexagon_node(self, x: float, y: float, w: float, h: float,
                         title: str, sublabel: str = "", badge: str = "SERVICE",
                         icon: Optional[str] = None, is_hero: bool = False,
                         bg: Optional[str] = "#FFFFFF", stroke: Optional[str] = "#2563EB",
                         text_color: Optional[str] = None,
                         frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea un nodo hexagonal para microservicios, workers serverless o agentes."""
        t = self._resolve_shape_theme(bg, stroke, text_color, is_hero, "#FFFFFF", "#2563EB")
        inset = min(30.0, max(18.0, w * 0.13))
        usable_w = max(72.0, w - inset * 2.0 - 16.0)
        w_tit = _wrap_text(title, usable_w, 13)
        w_sub = _wrap_text(sublabel, usable_w, 11) if sublabel else ""
        tit_lines = len(w_tit.split("\n"))
        sub_lines = len(w_sub.split("\n")) if w_sub else 0
        eff_h = max(h, 46.0 + tit_lines * 18.0 + sub_lines * 15.0 + 16.0)

        verts = [
            [inset, 0.0],
            [w - inset, 0.0],
            [w, eff_h * 0.5],
            [w - inset, eff_h],
            [inset, eff_h],
            [0.0, eff_h * 0.5],
            [inset, 0.0],
        ]
        poly = self.add_polygon(x, y, verts, bg=t["bg"], stroke=t["stroke"],
                                stroke_w=2.0 if is_hero else 1.5, frame_id=frame_id)

        if badge:
            bw = min(usable_w - (24.0 if icon else 0.0), max(46.0, len(badge) * 6.8 + 14.0))
            self.add_rect(x + inset + 6.0, y + 10.0, bw, 18.0, bg=t["badge_bg"], stroke=t["badge_stroke"],
                          stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            self.add_text(x + inset + 10.0, y + 12.0, badge[:16], font_size=9, font_family=2,
                          color=t["badge_col"], frame_id=frame_id)
        if icon:
            self.add_icon(icon, x + w - inset - 24.0, y + 9.0, size=20.0, color=t["icon"], frame_id=frame_id)

        tit_el = self.add_text(x + inset + 8.0, y + 36.0, w_tit, font_size=13, font_family=2,
                               color=t["text"], align="center", frame_id=frame_id)
        tit_el["width"] = usable_w
        if w_sub:
            sub_y = y + 38.0 + tit_lines * 18.0
            sub_el = self.add_text(x + inset + 8.0, sub_y, w_sub, font_size=11, font_family=2,
                                   color=t["sub"], align="center", frame_id=frame_id)
            sub_el["width"] = usable_w
        return poly

    def add_cloud_node(self, x: float, y: float, w: float, h: float,
                       title: str, sublabel: str = "", badge: str = "CLOUD",
                       icon: Optional[str] = None, is_hero: bool = False,
                       bg: Optional[str] = "#F0F9FF", stroke: Optional[str] = "#0284C7",
                       text_color: Optional[str] = None,
                       frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea un contorno único de nube cerrada mediante polígono suave para SaaS / Cloud Edge."""
        t = self._resolve_shape_theme(bg, stroke, text_color, is_hero, "#F0F9FF", "#0284C7")
        usable_w = max(84.0, w * 0.62)
        w_tit = _wrap_text(title, usable_w, 12)
        w_sub = _wrap_text(sublabel, usable_w, 10) if sublabel else ""
        tit_lines = len(w_tit.split("\n"))
        sub_lines = len(w_sub.split("\n")) if w_sub else 0
        eff_h = max(h, 138.0, 74.0 + tit_lines * 16.5 + sub_lines * 14.0)

        norm_pts = [
            (0.14, 0.88), (0.86, 0.88), (0.94, 0.82), (0.98, 0.70), (0.95, 0.56),
            (0.86, 0.46), (0.82, 0.32), (0.71, 0.22), (0.59, 0.24), (0.52, 0.11),
            (0.40, 0.06), (0.28, 0.12), (0.21, 0.27), (0.11, 0.31), (0.04, 0.43),
            (0.02, 0.59), (0.06, 0.75), (0.14, 0.88),
        ]
        verts = [[px * w, py * eff_h] for px, py in norm_pts]
        poly = self.add_polygon(x, y, verts, bg=t["bg"], stroke=t["stroke"],
                                stroke_w=2.0 if is_hero else 1.5, frame_id=frame_id)

        belly_x = x + (w - usable_w) * 0.5
        top_y = y + eff_h * 0.36
        if icon:
            self.add_icon(icon, belly_x + usable_w - 22.0, top_y, size=20.0, color=t["icon"], frame_id=frame_id)
        if badge:
            bw = min(usable_w - (28.0 if icon else 0.0), max(46.0, len(badge) * 6.8 + 12.0))
            self.add_rect(belly_x, top_y + 1.0, bw, 17.0, bg=t["badge_bg"], stroke=t["badge_stroke"],
                          stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            self.add_text(belly_x + 5.0, top_y + 3.0, badge[:14], font_size=9, font_family=2,
                          color=t["badge_col"], frame_id=frame_id)

        tit_y = top_y + 23.0
        tit_el = self.add_text(belly_x, tit_y, w_tit, font_size=12, font_family=2,
                               color=t["text"], align="center", frame_id=frame_id)
        tit_el["width"] = usable_w
        if w_sub:
            sub_el = self.add_text(belly_x, tit_y + tit_lines * 16.5 + 3.0, w_sub, font_size=10,
                                   font_family=2, color=t["sub"], align="center", frame_id=frame_id)
            sub_el["width"] = usable_w
        return poly

    def add_document_node(self, x: float, y: float, w: float, h: float,
                          title: str, sublabel: str = "", badge: str = "DOCUMENT",
                          icon: Optional[str] = None, is_hero: bool = False,
                          bg: Optional[str] = "#FFFBEB", stroke: Optional[str] = "#D97706",
                          text_color: Optional[str] = None,
                          frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea un nodo tipo documento con esquina superior derecha doblada."""
        t = self._resolve_shape_theme(bg, stroke, text_color, is_hero, "#FFFBEB", "#D97706")
        fold = 22.0
        usable_w = max(72.0, w - 28.0)
        w_tit = _wrap_text(title, usable_w, 13)
        w_sub = _wrap_text(sublabel, usable_w, 11) if sublabel else ""
        tit_lines = len(w_tit.split("\n"))
        sub_lines = len(w_sub.split("\n")) if w_sub else 0
        eff_h = max(h, 48.0 + tit_lines * 18.0 + sub_lines * 15.0 + 16.0)

        page_verts = [[0.0, 0.0], [w - fold, 0.0], [w, fold], [w, eff_h], [0.0, eff_h], [0.0, 0.0]]
        poly = self.add_polygon(x, y, page_verts, bg=t["bg"], stroke=t["stroke"],
                                stroke_w=2.0 if is_hero else 1.5, frame_id=frame_id)
        flap_verts = [[0.0, 0.0], [0.0, fold], [fold, fold], [0.0, 0.0]]
        self.add_polygon(x + w - fold, y, flap_verts, bg=t["badge_bg"], stroke=t["stroke"],
                         stroke_w=1.2, frame_id=frame_id)

        if badge:
            bw = min(w - fold - 44.0, max(48.0, len(badge) * 7.0 + 14.0))
            self.add_rect(x + 14.0, y + 11.0, bw, 18.0, bg=t["badge_bg"], stroke=t["badge_stroke"],
                          stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            self.add_text(x + 18.0, y + 13.0, badge[:14], font_size=9, font_family=2,
                          color=t["badge_col"], frame_id=frame_id)
        if icon:
            self.add_icon(icon, x + w - fold - 26.0, y + 10.0, size=20.0, color=t["icon"], frame_id=frame_id)

        tit_y = y + 40.0
        self.add_text(x + 14.0, tit_y, w_tit, font_size=13, font_family=2, color=t["text"], frame_id=frame_id)
        if w_sub:
            self.add_text(x + 14.0, tit_y + tit_lines * 18.0 + 4.0, w_sub, font_size=11, font_family=2,
                          color=t["sub"], frame_id=frame_id)
        return poly

    def add_folder_node(self, x: float, y: float, w: float, h: float,
                        title: str, sublabel: str = "", badge: str = "MODULE",
                        icon: Optional[str] = None, is_hero: bool = False,
                        bg: Optional[str] = "#F8FAFC", stroke: Optional[str] = "#475569",
                        text_color: Optional[str] = None,
                        frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea un contenedor con silueta de carpeta/paquete con pestaña superior."""
        t = self._resolve_shape_theme(bg, stroke, text_color, is_hero, "#F8FAFC", "#475569")
        tab_h = 18.0
        tab_w = min(104.0, max(64.0, w * 0.42))
        usable_w = max(72.0, w - (48.0 if icon else 28.0))
        w_tit = _wrap_text(title, usable_w, 13)
        w_sub = _wrap_text(sublabel, usable_w, 11) if sublabel else ""
        tit_lines = len(w_tit.split("\n"))
        sub_lines = len(w_sub.split("\n")) if w_sub else 0
        eff_h = max(h, tab_h + 24.0 + tit_lines * 18.0 + sub_lines * 15.0 + 16.0)

        verts = [[0.0, 0.0], [tab_w, 0.0], [tab_w + 12.0, tab_h], [w, tab_h], [w, eff_h], [0.0, eff_h], [0.0, 0.0]]
        poly = self.add_polygon(x, y, verts, bg=t["bg"], stroke=t["stroke"],
                                stroke_w=2.0 if is_hero else 1.5, frame_id=frame_id)
        self.add_line(x, y + tab_h, x + w, y + tab_h, stroke=t["stroke"], stroke_w=1.0, frame_id=frame_id)

        self.add_text(x + 10.0, y + 3.0, (badge or "PACKAGE")[:12].upper(), font_size=9, font_family=3,
                      color=t["badge_col"], frame_id=frame_id)
        if icon:
            self.add_icon(icon, x + w - 30.0, y + tab_h + 10.0, size=20.0, color=t["icon"], frame_id=frame_id)

        tit_y = y + tab_h + 14.0
        self.add_text(x + 14.0, tit_y, w_tit, font_size=13, font_family=2, color=t["text"], frame_id=frame_id)
        if w_sub:
            self.add_text(x + 14.0, tit_y + tit_lines * 18.0 + 4.0, w_sub, font_size=11, font_family=2,
                          color=t["sub"], frame_id=frame_id)
        return poly

    def add_device_mockup(self, x: float, y: float, w: float, h: float,
                          title: str, sublabel: str = "", device: str = "browser",
                          screen_items: Optional[List[str]] = None,
                          icon: Optional[str] = None, is_hero: bool = False,
                          bg: Optional[str] = "#FFFFFF", stroke: Optional[str] = "#334155",
                          text_color: Optional[str] = None,
                          frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea un wireframe mockup de Navegador Web o Teléfono Móvil."""
        t = self._resolve_shape_theme(bg, stroke, text_color, is_hero, "#FFFFFF", "#334155")
        is_mobile = str(device).lower().strip() == "mobile"
        items = [str(it) for it in (screen_items or [])][:2]

        if is_mobile:
            usable_w = max(68.0, w - 36.0)
            w_tit = _wrap_text(title, usable_w - (24.0 if icon else 0.0), 12)
            w_sub = _wrap_text(sublabel, usable_w, 10) if sublabel else ""
            tit_lines = len(w_tit.split("\n"))
            sub_lines = len(w_sub.split("\n")) if w_sub else 0
            eff_h = max(h, 138.0, 56.0 + tit_lines * 16.5 + sub_lines * 14.0 + len(items) * 18.0 + 22.0)

            bezel = self.add_rect(x, y, w, eff_h, bg=t["badge_bg"], stroke=t["stroke"],
                                  stroke_w=2.0 if is_hero else 1.5, roundness_type=3, frame_id=frame_id)
            self.add_rect(x + (w - 38.0) * 0.5, y + 7.0, 38.0, 4.0, bg=t["stroke"], stroke=t["stroke"],
                          stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            scr_bg = "#0F172A" if t["is_dark"] else t["bg"]
            self.add_rect(x + 10.0, y + 18.0, w - 20.0, eff_h - 36.0, bg=scr_bg, stroke=t["badge_stroke"],
                          stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            if icon:
                self.add_icon(icon, x + w - 34.0, y + 26.0, size=20.0, color=t["icon"], frame_id=frame_id)
            cur_y = y + 28.0
            self.add_text(x + 18.0, cur_y, w_tit, font_size=12, font_family=2, color=t["text"], frame_id=frame_id)
            cur_y += tit_lines * 16.5 + 3.0
            if w_sub:
                self.add_text(x + 18.0, cur_y, w_sub, font_size=10, font_family=2, color=t["sub"], frame_id=frame_id)
                cur_y += sub_lines * 14.0 + 4.0
            for it in items:
                self.add_text(x + 18.0, cur_y, f"▸ {it[:22]}", font_size=9, font_family=3, color=t["sub"], frame_id=frame_id)
                cur_y += 16.0
            self.add_rect(x + (w - 46.0) * 0.5, y + eff_h - 11.0, 46.0, 4.0, bg=t["stroke"], stroke=t["stroke"],
                          stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            return bezel

        usable_w = max(80.0, w - 32.0)
        w_tit = _wrap_text(title, usable_w - (26.0 if icon else 0.0), 13)
        w_sub = _wrap_text(sublabel, usable_w, 11) if sublabel else ""
        tit_lines = len(w_tit.split("\n"))
        sub_lines = len(w_sub.split("\n")) if w_sub else 0
        eff_h = max(h, 126.0, 48.0 + tit_lines * 18.0 + sub_lines * 15.0 + len(items) * 18.0 + 16.0)

        frame_el = self.add_rect(x, y, w, eff_h, bg=t["bg"], stroke=t["stroke"],
                                 stroke_w=2.0 if is_hero else 1.5, roundness_type=3, frame_id=frame_id)
        self.add_rect(x, y, w, 26.0, bg=t["badge_bg"], stroke=t["stroke"], stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        dots = (["#525252", "#888888", "#BBBBBB"] if t["is_mono"] else ["#EF4444", "#F59E0B", "#10B981"])
        for di, dcol in enumerate(dots):
            self.add_ellipse(x + 10.0 + di * 12.0, y + 9.0, 7.0, 7.0, bg=dcol, stroke=dcol, stroke_w=1.0, frame_id=frame_id)
        addr_bg = "#0F172A" if t["is_dark"] else "#FFFFFF"
        self.add_rect(x + 50.0, y + 5.0, max(40.0, w - 62.0), 16.0, bg=addr_bg, stroke=t["badge_stroke"],
                      stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        if icon:
            self.add_icon(icon, x + w - 32.0, y + 34.0, size=22.0, color=t["icon"], frame_id=frame_id)
        cur_y = y + 36.0
        self.add_text(x + 14.0, cur_y, w_tit, font_size=13, font_family=2, color=t["text"], frame_id=frame_id)
        cur_y += tit_lines * 18.0 + 4.0
        if w_sub:
            self.add_text(x + 14.0, cur_y, w_sub, font_size=11, font_family=2, color=t["sub"], frame_id=frame_id)
            cur_y += sub_lines * 15.0 + 4.0
        for it in items:
            self.add_text(x + 14.0, cur_y, f"▸ {it[:28]}", font_size=9, font_family=3, color=t["sub"], frame_id=frame_id)
            cur_y += 16.0
        return frame_el

    def add_kpi_sparkline_card(self, x: float, y: float, w: float, h: float,
                               title: str, value: str, delta: str = "+12.4%",
                               trend: Optional[List[float]] = None, badge: str = "KPI",
                               is_hero: bool = False, bg: Optional[str] = "#FFFFFF",
                               stroke: Optional[str] = "#059669",
                               text_color: Optional[str] = None,
                               frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea una tarjeta de métrica KPI con valor destacado, delta y mini gráfica sparkline."""
        t = self._resolve_shape_theme(bg, stroke, text_color, is_hero, "#FFFFFF", "#059669")
        eff_h = max(h, 122.0)
        card = self.add_rect(x, y, w, eff_h, bg=t["bg"], stroke=t["stroke"],
                             stroke_w=2.0 if is_hero else 1.5, roundness_type=3, frame_id=frame_id)

        bw = max(44.0, len(badge) * 7.0 + 14.0)
        self.add_rect(x + 12.0, y + 10.0, bw, 18.0, bg=t["badge_bg"], stroke=t["badge_stroke"],
                      stroke_w=1.0, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 16.0, y + 12.0, badge[:14], font_size=9, font_family=2, color=t["badge_col"], frame_id=frame_id)

        if delta:
            dw = min(92.0, max(44.0, len(delta) * 7.0 + 14.0))
            d_bg = "#E5E5E5" if t["is_mono"] else ("#1E293B" if t["is_dark"] else "#ECFDF5")
            d_str = "#A3A3A3" if t["is_mono"] else t["stroke"]
            d_col = "#111111" if t["is_mono"] else (_ensure_readable_fg(t["stroke"], d_bg) if t["is_dark"] else "#065F46")
            self.add_rect(x + w - dw - 12.0, y + 10.0, dw, 18.0, bg=d_bg, stroke=d_str,
                          stroke_w=1.0, roundness_type=3, frame_id=frame_id)
            self.add_text(x + w - dw - 7.0, y + 12.0, delta[:10], font_size=9, font_family=3, color=d_col, frame_id=frame_id)

        w_tit = _wrap_text(title, max(80.0, w - 28.0), 11).split("\n")[0]
        self.add_text(x + 14.0, y + 36.0, w_tit, font_size=11, font_family=2, color=t["sub"], frame_id=frame_id)
        self.add_text(x + 14.0, y + 54.0, str(value)[:14], font_size=20, font_family=2, color=t["text"], frame_id=frame_id)

        # Mini sparkline en banda inferior libre de colisiones
        vals = [float(v) for v in (trend if trend and len(trend) >= 2 else [18.0, 24.0, 21.0, 31.0, 36.0, 44.0])]
        vmin, vmax = min(vals), max(vals)
        span = max(1e-6, vmax - vmin)
        sx0, sx_w = x + 16.0, max(60.0, w - 34.0)
        sy_bot, sy_h = y + eff_h - 14.0, 24.0
        pts: List[List[float]] = []
        for idx_v, v in enumerate(vals):
            px = (idx_v / (len(vals) - 1)) * sx_w
            py = -((v - vmin) / span) * sy_h
            pts.append([px, py])
        spark_stroke = "#222222" if t["is_mono"] else t["stroke"]
        line_el = self._base_element("line", sx0, sy_bot, sx_w, sy_h, spark_stroke, "transparent",
                                     stroke_w=2.0, roundness=None, frame_id=frame_id)
        line_el.update({"points": pts, "lastCommittedPoint": None, "startBinding": None, "endBinding": None,
                        "startArrowhead": None, "endArrowhead": None})
        self.elements.append(line_el)
        self.add_ellipse(sx0 + pts[-1][0] - 3.5, sy_bot + pts[-1][1] - 3.5, 7.0, 7.0,
                         bg=spark_stroke, stroke=spark_stroke, stroke_w=1.0, frame_id=frame_id)
        return card

    def add_callout_pin(self, x: float, y: float, number: Any, text: str,
                        bg: Optional[str] = "#FEF3C7", stroke: Optional[str] = "#D97706",
                        text_color: Optional[str] = None,
                        frame_id: Optional[str] = None) -> Dict[str, Any]:
        """Crea un marcador numerado con pastilla de anotación adyacente."""
        t = self._resolve_shape_theme(bg, stroke, text_color, False, "#FEF3C7", "#D97706")
        pin_bg = "#222222" if t["is_mono"] else t["stroke"]
        pin_fg = _ensure_readable_fg("#FFFFFF", pin_bg, mono=t["is_mono"])
        pin = self.add_ellipse(x, y, 26.0, 26.0, bg=pin_bg, stroke=pin_bg, stroke_w=1.5, frame_id=frame_id)
        num_el = self.add_text(x + 2.0, y + 6.0, str(number)[:3], font_size=11, font_family=3,
                               color=pin_fg, align="center", frame_id=frame_id)
        num_el["width"] = 22.0

        label_txt = str(text or "").strip()[:56]
        pill_w = max(84.0, len(label_txt) * 6.4 + 22.0)
        self.add_rect(x + 32.0, y + 1.0, pill_w, 24.0, bg=t["bg"], stroke=t["stroke"],
                      stroke_w=1.2, roundness_type=3, frame_id=frame_id)
        self.add_text(x + 40.0, y + 6.0, label_txt, font_size=10, font_family=2, color=t["text"], frame_id=frame_id)
        return pin

    def to_dict(self) -> Dict[str, Any]:
        """Genera el diccionario del archivo .excalidraw completo."""
        return {
            "type": "excalidraw",
            "version": 2,
            "source": "https://excalidraw.com",
            "elements": self.elements,
            "appState": {
                "gridSize": self.grid_size,
                "viewBackgroundColor": self.bg_color
            },
            "files": self.files
        }

    def save(self, filepath: str):
        """Guarda el archivo .excalidraw en formato JSON minificado estricto."""
        data = self.to_dict()
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, separators=(',', ':'))

    def export_svg(self, filepath: str) -> str:
        """Exporta la escena directamente a formato SVG."""
        from export import export_scene
        return export_scene(self, filepath, format="svg")

    def export_excalidraw(self, filepath: str) -> str:
        """Exporta la escena directamente a formato Excalidraw JSON."""
        from export import export_scene
        return export_scene(self, filepath, format="excalidraw")
