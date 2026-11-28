"""
Sketion Export Intelligence — SVG Exporter (v11.0 GA)
Convierte una escena de Sketion / Excalidraw en un archivo SVG vectorial puro y estándar
con soporte completo para:
- Polilíneas y flechas ortogonales Manhattan multipunto (sin truncamiento)
- Marcadores de flecha (arrowhead) con color idéntico al trazo de la flecha
- Textos multilínea estructurados con <tspan>, textAlign (left/center/right) y alturas consistentes
- Familias tipográficas reales según fontFamily (1=Virgil, 2=Inter/Sans, 3=JetBrains Mono)
- Renderizado de imágenes e íconos vectoriales embebidos (type == "image" desde files)
- Opacidad y estilos de trazo (solid, dashed, dotted)
"""

from typing import Dict, Any, List, Set, Tuple
import base64
import hashlib
import html
import os
import re


_FONT_FAMILY_CSS = {
    1: '"Virgil", "Segoe Print", "Bradley Hand", cursive',
    2: '"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif',
    3: '"JetBrains Mono", "Fira Code", Menlo, Consolas, monospace',
}


def _element_bounds(el: Dict[str, Any]) -> Tuple[float, float, float, float]:
    """Calcula el bounding box real (min_x, min_y, max_x, max_y) de cualquier elemento."""
    x = float(el.get("x", 0.0))
    y = float(el.get("y", 0.0))
    w = float(el.get("width", 0.0))
    h = float(el.get("height", 0.0))
    t = el.get("type")

    if t in ("line", "arrow", "freedraw") and el.get("points"):
        pts = el["points"]
        xs = [x + float(p[0]) for p in pts]
        ys = [y + float(p[1]) for p in pts]
        return min(xs), min(ys), max(xs), max(ys)

    min_x = min(x, x + w)
    max_x = max(x, x + w)
    min_y = min(y, y + h)
    max_y = max(y, y + h)
    return min_x, min_y, max_x, max_y


def _is_dark_canvas(hex_color: str) -> bool:
    s = str(hex_color or "").strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return False
    try:
        r, g, b = int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0
        return (0.2126 * r + 0.7152 * g + 0.0722 * b) < 0.35
    except ValueError:
        return False


def _render_embedded_svg(data_url: str, x: float, y: float, w: float, h: float, opacity_attr: str) -> str:
    """Decodifica un SVG base64, aísla IDs internos (<defs>) y genera un <svg> anidado escalado."""
    prefix = "data:image/svg+xml;base64,"
    b64_data = data_url[len(prefix):]
    raw_svg = base64.b64decode(b64_data).decode("utf-8", errors="replace").strip()
    raw_svg = re.sub(r"<\?xml[^>]*\?>\s*", "", raw_svg, flags=re.IGNORECASE)
    raw_svg = re.sub(r"<!DOCTYPE[^>]*>\s*", "", raw_svg, flags=re.IGNORECASE)
    raw_svg = re.sub(r"<!--.*?-->", "", raw_svg, flags=re.DOTALL)
    m = re.match(r"<svg\b([^>]*)>(.*)</svg>", raw_svg, flags=re.DOTALL | re.IGNORECASE)
    if not m:
        escaped_url = html.escape(data_url, quote=True)
        return (
            f'  <image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'href="{escaped_url}" xlink:href="{escaped_url}" preserveAspectRatio="xMidYMid meet"{opacity_attr} />'
        )

    attrs_str, inner = m.group(1), m.group(2)

    # Aislar IDs internos (<defs>, gradientes, clipPaths) para evitar colisiones entre logos múltiples
    defined_ids = set(re.findall(r'\bid\s*=\s*["\']([A-Za-z_][\w.-]*)["\']', inner))
    if defined_ids:
        pfx = "emb_" + hashlib.md5(f"{b64_data}:{x:.1f}:{y:.1f}".encode("ascii")).hexdigest()[:8] + "_"
        inner = re.sub(
            r'\bid\s*=\s*(["\'])([A-Za-z_][\w.-]*)\1',
            lambda mt: f'id={mt.group(1)}{pfx}{mt.group(2)}{mt.group(1)}' if mt.group(2) in defined_ids else mt.group(0),
            inner,
        )
        inner = re.sub(
            r'url\(\s*#([A-Za-z_][\w.-]*)\s*\)',
            lambda mt: f'url(#{pfx}{mt.group(1)})' if mt.group(1) in defined_ids else mt.group(0),
            inner,
        )
        inner = re.sub(
            r'(\b(?:xlink:)?href\s*=\s*)(["\'])#([A-Za-z_][\w.-]*)\2',
            lambda mt: f'{mt.group(1)}{mt.group(2)}#{pfx}{mt.group(3)}{mt.group(2)}' if mt.group(3) in defined_ids else mt.group(0),
            inner,
        )

    vb_match = re.search(r'viewBox\s*=\s*["\']([^"\']+)["\']', attrs_str, flags=re.IGNORECASE)
    if vb_match:
        view_box = vb_match.group(1)
    else:
        wm = re.search(r'\bwidth\s*=\s*["\']([\d.]+)', attrs_str, flags=re.IGNORECASE)
        hm = re.search(r'\bheight\s*=\s*["\']([\d.]+)', attrs_str, flags=re.IGNORECASE)
        nat_w = float(wm.group(1)) if wm else max(1.0, w)
        nat_h = float(hm.group(1)) if hm else max(1.0, h)
        view_box = f"0 0 {nat_w:g} {nat_h:g}"

    extra_attrs = []
    for attr in ("fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin"):
        am = re.search(rf'\b{attr}\s*=\s*["\']([^"\']+)["\']', attrs_str, flags=re.IGNORECASE)
        if am:
            extra_attrs.append(f'{attr}="{html.escape(am.group(1), quote=True)}"')
    extra_str = (" " + " ".join(extra_attrs)) if extra_attrs else ""
    return (
        f'  <svg x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'viewBox="{html.escape(view_box, quote=True)}" preserveAspectRatio="xMidYMid meet"{extra_str}{opacity_attr}>{inner}</svg>'
    )


class SVGExporter:
    """Exportador de alta fidelidad de escenas Excalidraw a gráficos vectoriales SVG estándar."""

    @classmethod
    def export(cls, scene_dict: Dict[str, Any], output_path: str, padding: float = 40.0) -> str:
        elements = scene_dict.get("elements", [])
        files = scene_dict.get("files", {}) or {}
        if not elements:
            svg_empty = '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"></svg>'
            os.makedirs(os.path.dirname(os.path.abspath(output_path)) or ".", exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(svg_empty)
            return output_path

        # 1. Calcular Bounding Box global considerando polilíneas y puntos negativos
        bounds = [_element_bounds(e) for e in elements]
        min_x = min(b[0] for b in bounds)
        min_y = min(b[1] for b in bounds)
        max_x = max(b[2] for b in bounds)
        max_y = max(b[3] for b in bounds)

        view_x = min_x - padding
        view_y = min_y - padding
        view_w = max((max_x - min_x) + (padding * 2.0), 100.0)
        view_h = max((max_y - min_y) + (padding * 2.0), 100.0)

        # 2. Recolectar colores de flechas para generar marcadores SVG coincidentes
        arrow_colors: Set[str] = set()
        for el in elements:
            if el.get("type") == "arrow":
                stroke = el.get("strokeColor", "#555555")
                arrow_colors.add(stroke)

        svg_parts: List[str] = [
            (
                f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'viewBox="{view_x:.1f} {view_y:.1f} {view_w:.1f} {view_h:.1f}" '
                f'width="100%" height="100%" preserveAspectRatio="xMidYMid meet">'
            ),
            '  <defs>',
            '    <style>',
            '      text:not([font-family]) { font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
            '    </style>',
        ]

        # Generar marcadores dinámicos para cada color de flecha
        for c in sorted(arrow_colors):
            c_id = "arrowhead-" + c.replace("#", "").lower()
            svg_parts.append(f'    <marker id="{c_id}" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">')
            svg_parts.append(f'      <polygon points="0 0, 10 3.5, 0 7" fill="{html.escape(c, quote=True)}" />')
            svg_parts.append('    </marker>')

        # Marcador por defecto (acromático para compatibilidad MONO y claridad WCAG)
        svg_parts.append('    <marker id="arrowhead-default" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">')
        svg_parts.append('      <polygon points="0 0, 10 3.5, 0 7" fill="#555555" />')
        svg_parts.append('    </marker>')
        svg_parts.append('  </defs>')

        bg_canvas = scene_dict.get("appState", {}).get("viewBackgroundColor", "#F8FAFC")
        canvas_is_dark = _is_dark_canvas(str(bg_canvas))
        svg_parts.append(
            f'  <rect x="{view_x:.1f}" y="{view_y:.1f}" width="{view_w:.1f}" height="{view_h:.1f}" '
            f'fill="{html.escape(str(bg_canvas), quote=True)}" />'
        )

        # 3. Renderizar Elementos
        for el in elements:
            t = el.get("type")
            x = float(el.get("x", 0.0))
            y = float(el.get("y", 0.0))
            w = float(el.get("width", 0.0))
            h = float(el.get("height", 0.0))
            angle_rad = float(el.get("angle", 0.0) or 0.0)
            rot_deg = angle_rad * (180.0 / 3.141592653589793)
            has_rot = abs(rot_deg) > 0.05
            cx_rot, cy_rot = x + w * 0.5, y + h * 0.5

            def _wrap_rot(snippet: str) -> str:
                if has_rot:
                    return f'  <g transform="rotate({rot_deg:.2f} {cx_rot:.1f} {cy_rot:.1f})">\n  {snippet.strip()}\n  </g>'
                return snippet

            stroke = el.get("strokeColor", "#0F172A")
            bg = el.get("backgroundColor", "transparent")
            stroke_w = float(el.get("strokeWidth", 1.0))
            stroke_style = el.get("strokeStyle", "solid")
            if stroke_style == "dashed":
                dash = ' stroke-dasharray="6,6"'
            elif stroke_style == "dotted":
                dash = ' stroke-dasharray="2,4"'
            else:
                dash = ""

            opacity_val = el.get("opacity", 100)
            opacity_attr = f' opacity="{float(opacity_val) / 100.0:.2f}"' if opacity_val is not None and float(opacity_val) < 100.0 else ""

            if t == "frame":
                rx = min(6.0, max(0.0, min(w, h) * 0.25)) if el.get("roundness") else 0.0
                f_stroke = "#555555" if (canvas_is_dark and str(stroke).upper() in ("#CBD5E1", "#0F172A", "#E2E8F0", "#CCCCCC")) else stroke
                f_label_col = "#D4D4D4" if canvas_is_dark else "#555555"
                svg_parts.append(
                    f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" '
                    f'fill="{html.escape(str(bg), quote=True)}" stroke="{html.escape(str(f_stroke), quote=True)}" '
                    f'stroke-width="{stroke_w:.1f}"{dash}{opacity_attr} />'
                )
                frame_name = str(el.get("name", "")).strip()
                if frame_name:
                    svg_parts.append(
                        f'  <text x="{x + 6.0:.1f}" y="{y - 8.0:.1f}" fill="{f_label_col}" font-size="11.0px" '
                        f'font-weight="600" font-family="{html.escape(_FONT_FAMILY_CSS[2], quote=True)}">'
                        f'{html.escape(frame_name)}</text>'
                    )

            elif t == "rectangle":
                rx = min(6.0, max(0.0, min(w, h) * 0.35)) if el.get("roundness") else 0.0
                svg_parts.append(_wrap_rot(
                    f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" '
                    f'fill="{html.escape(str(bg), quote=True)}" stroke="{html.escape(str(stroke), quote=True)}" '
                    f'stroke-width="{stroke_w:.1f}"{dash}{opacity_attr} />'
                ))

            elif t == "ellipse":
                cx = x + (w * 0.5)
                cy = y + (h * 0.5)
                svg_parts.append(_wrap_rot(
                    f'  <ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{w*0.5:.1f}" ry="{h*0.5:.1f}" '
                    f'fill="{html.escape(str(bg), quote=True)}" stroke="{html.escape(str(stroke), quote=True)}" '
                    f'stroke-width="{stroke_w:.1f}"{dash}{opacity_attr} />'
                ))

            elif t == "diamond":
                p1 = f"{x + w*0.5:.1f},{y:.1f}"
                p2 = f"{x + w:.1f},{y + h*0.5:.1f}"
                p3 = f"{x + w*0.5:.1f},{y + h:.1f}"
                p4 = f"{x:.1f},{y + h*0.5:.1f}"
                svg_parts.append(_wrap_rot(
                    f'  <polygon points="{p1} {p2} {p3} {p4}" fill="{html.escape(str(bg), quote=True)}" '
                    f'stroke="{html.escape(str(stroke), quote=True)}" stroke-width="{stroke_w:.1f}"{dash}{opacity_attr} />'
                ))

            elif t == "line":
                points = el.get("points", [[0, 0], [w, h]])
                if len(points) == 2:
                    x1 = x + points[0][0]
                    y1 = y + points[0][1]
                    x2 = x + points[1][0]
                    y2 = y + points[1][1]
                    svg_parts.append(
                        f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                        f'stroke="{html.escape(str(stroke), quote=True)}" stroke-width="{stroke_w:.1f}"{dash}{opacity_attr} />'
                    )
                elif len(points) > 2:
                    pts_str = " ".join(f"{x + p[0]:.1f},{y + p[1]:.1f}" for p in points)
                    is_closed = (
                        len(points) >= 4
                        and abs(float(points[0][0]) - float(points[-1][0])) < 1.0
                        and abs(float(points[0][1]) - float(points[-1][1])) < 1.0
                    )
                    has_fill = str(bg or "").strip().lower() not in ("", "none", "transparent")
                    if is_closed and has_fill:
                        svg_parts.append(_wrap_rot(
                            f'  <polygon points="{pts_str}" fill="{html.escape(str(bg), quote=True)}" '
                            f'stroke="{html.escape(str(stroke), quote=True)}" stroke-width="{stroke_w:.1f}"{dash}{opacity_attr} />'
                        ))
                    else:
                        svg_parts.append(_wrap_rot(
                            f'  <polyline points="{pts_str}" fill="none" stroke="{html.escape(str(stroke), quote=True)}" '
                            f'stroke-width="{stroke_w:.1f}"{dash}{opacity_attr} />'
                        ))

            elif t == "arrow":
                points = el.get("points", [[0, 0], [w, h]])
                c_id = "arrowhead-" + stroke.replace("#", "").lower()
                if len(points) == 2:
                    x1 = x + points[0][0]
                    y1 = y + points[0][1]
                    x2 = x + points[1][0]
                    y2 = y + points[1][1]
                    svg_parts.append(
                        f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                        f'stroke="{html.escape(str(stroke), quote=True)}" stroke-width="{stroke_w:.1f}"{dash}{opacity_attr} '
                        f'marker-end="url(#{c_id})" />'
                    )
                elif len(points) > 2:
                    pts_str = " ".join(f"{x + p[0]:.1f},{y + p[1]:.1f}" for p in points)
                    svg_parts.append(
                        f'  <polyline points="{pts_str}" fill="none" stroke="{html.escape(str(stroke), quote=True)}" '
                        f'stroke-width="{stroke_w:.1f}"{dash}{opacity_attr} marker-end="url(#{c_id})" />'
                    )

            elif t == "text":
                raw_text = el.get("text", "")
                font_size = float(el.get("fontSize", 14))
                font_family_id = int(el.get("fontFamily", 2) or 2)
                font_css = _FONT_FAMILY_CSS.get(font_family_id, _FONT_FAMILY_CSS[2])
                font_weight = "600" if font_size >= 14 else "400"
                lines = raw_text.split("\n")
                line_height = font_size * float(el.get("lineHeight", 1.25))

                align = str(el.get("textAlign", "left")).lower()
                if align == "center":
                    anchor_x = x + (w * 0.5)
                    text_anchor = "middle"
                elif align == "right":
                    anchor_x = x + w
                    text_anchor = "end"
                else:
                    anchor_x = x
                    text_anchor = "start"

                v_align = str(el.get("verticalAlign", "top")).lower()
                total_block_h = font_size + max(0, len(lines) - 1) * line_height
                if v_align == "middle" and h > total_block_h:
                    first_y = y + (h - total_block_h) * 0.5 + font_size * 0.85
                elif v_align == "bottom" and h > total_block_h:
                    first_y = y + h - max(0.0, total_block_h - font_size)
                else:
                    first_y = y + font_size
                common_attrs = (
                    f'x="{anchor_x:.1f}" y="{first_y:.1f}" fill="{html.escape(str(stroke), quote=True)}" '
                    f'font-size="{font_size:.1f}px" font-weight="{font_weight}" '
                    f'font-family="{html.escape(font_css, quote=True)}" text-anchor="{text_anchor}"{opacity_attr}'
                )

                if len(lines) == 1:
                    escaped = html.escape(lines[0])
                    svg_parts.append(_wrap_rot(f'  <text {common_attrs}>{escaped}</text>'))
                else:
                    t_lines = [f'  <text {common_attrs}>']
                    for i, line in enumerate(lines):
                        escaped_line = html.escape(line)
                        dy = 0.0 if i == 0 else line_height
                        t_lines.append(f'    <tspan x="{anchor_x:.1f}" dy="{dy:.1f}">{escaped_line}</tspan>')
                    t_lines.append('  </text>')
                    svg_parts.append(_wrap_rot("\n".join(t_lines)))

            elif t == "freedraw":
                pts = el.get("points", [])
                if pts:
                    path_data = "M " + " ".join(f"{x + p[0]:.1f},{y + p[1]:.1f}" for p in pts)
                    svg_parts.append(
                        f'  <path d="{path_data}" fill="none" stroke="{html.escape(str(stroke), quote=True)}" '
                        f'stroke-width="{stroke_w:.1f}" stroke-linecap="round" stroke-linejoin="round"{opacity_attr} />'
                    )

            elif t == "image":
                file_id = el.get("fileId", "")
                file_entry = files.get(file_id)
                if not isinstance(file_entry, dict):
                    continue
                data_url = str(file_entry.get("dataURL", ""))
                mime = str(file_entry.get("mimeType", "")).lower()
                if not data_url:
                    continue
                if mime == "image/svg+xml" and data_url.startswith("data:image/svg+xml;base64,"):
                    try:
                        svg_parts.append(_wrap_rot(_render_embedded_svg(data_url, x, y, w, h, opacity_attr)))
                        continue
                    except Exception:
                        pass
                escaped_url = html.escape(data_url, quote=True)
                svg_parts.append(_wrap_rot(
                    f'  <image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                    f'href="{escaped_url}" xlink:href="{escaped_url}" preserveAspectRatio="xMidYMid meet"{opacity_attr} />'
                ))

        svg_parts.append('</svg>')

        os.makedirs(os.path.dirname(os.path.abspath(output_path)) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(svg_parts))

        return output_path
