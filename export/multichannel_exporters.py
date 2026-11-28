"""
Sketion Multichannel Exporters (v12.2)
Exportadores listos para compartir sin dependencias externas pesadas:
  - MermaidExporter    : Compila escenas Sketion a código Mermaid (`flowchart LR`) limpio y ejecutable.
  - VectorPDFExporter  : Generador PDF 1.4 vectorial 100% puro Python stdlib (rectángulos, elipses, polígonos, flechas y texto).
  - PNGExporter        : Rasterizador PNG de alta resolución usando herramientas nativas del OS (rsvg-convert / inkscape / qlmanage).
  - export_dual_theme  : Genera `<stem>_light.svg` + `<stem>_dark.svg` + snippet HTML `<picture>` para GitHub READMEs.
"""

import math
import os
import re
import shutil
import subprocess
import tempfile
import zlib
from typing import Any, Callable, Dict, List, Optional, Tuple

from ._image_embed_utils import decode_png_to_rgb_alpha, resolve_scene_file_to_png
from .svg_exporter import SVGExporter


def _hex_to_rgb01(hex_col: Optional[str]) -> Optional[Tuple[float, float, float]]:
    if not hex_col:
        return None
    s = str(hex_col).strip()
    if not s or s.lower() == "transparent":
        return None
    if s.startswith("#"):
        s = s[1:]
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return None
    try:
        return (int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0)
    except ValueError:
        return None


def _pdf_escape(text: str) -> str:
    # PDF standard Helvetica (WinAnsiEncoding): reemplazar acentos comunes o ASCII seguro
    repl = {
        "á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ñ": "n", "ü": "u",
        "Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U", "Ñ": "N", "Ü": "U",
        "—": "-", "–": "-", "·": "|", "▸": ">", "•": "*", "→": "->", "←": "<-",
    }
    clean = "".join(repl.get(ch, ch if 32 <= ord(ch) < 127 else " ") for ch in str(text or ""))
    return clean.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


class VectorPDFExporter:
    """Exportador PDF 1.4 vectorial puro en Python stdlib (cero dependencias externas)."""

    @classmethod
    def export(cls, scene_dict: Dict[str, Any], output_path: str) -> str:
        elements = scene_dict.get("elements", [])
        bg_hex = scene_dict.get("appState", {}).get("viewBackgroundColor", "#FFFFFF")
        bg_rgb = _hex_to_rgb01(bg_hex) or (1.0, 1.0, 1.0)

        # Calcular bounding box real de la escena
        min_x, min_y = float("inf"), float("inf")
        max_x, max_y = float("-inf"), float("-inf")
        for el in elements:
            if el.get("isDeleted"):
                continue
            ex = float(el.get("x", 0.0))
            ey = float(el.get("y", 0.0))
            pts = el.get("points")
            if pts and isinstance(pts, list):
                for p in pts:
                    min_x = min(min_x, ex + float(p[0]))
                    min_y = min(min_y, ey + float(p[1]))
                    max_x = max(max_x, ex + float(p[0]))
                    max_y = max(max_y, ey + float(p[1]))
            else:
                ew = float(el.get("width", 0.0))
                eh = float(el.get("height", 0.0))
                min_x = min(min_x, ex)
                min_y = min(min_y, ey)
                max_x = max(max_x, ex + ew)
                max_y = max(max_y, ey + eh)

        if min_x == float("inf"):
            min_x, min_y, max_x, max_y = 0.0, 0.0, 1200.0, 720.0

        pad = 32.0
        scene_w = max(200.0, (max_x - min_x) + 2 * pad)
        scene_h = max(140.0, (max_y - min_y) + 2 * pad)

        # Página PDF en puntos ajustada proporcionalmente (ancho base 842pt = A4 Landscape)
        page_w = 842.0
        scale = min(page_w / scene_w, 1.0)
        page_w = round(scene_w * scale, 2)
        page_h = round(scene_h * scale, 2)

        def tx(px: float) -> float:
            return (px - min_x + pad) * scale

        def ty(py: float) -> float:
            return page_h - (py - min_y + pad) * scale

        ops: List[str] = []
        # Fondo
        ops.append(f"{bg_rgb[0]:.3f} {bg_rgb[1]:.3f} {bg_rgb[2]:.3f} rg 0 0 {page_w:.2f} {page_h:.2f} re f")

        files_map: Dict[str, Any] = scene_dict.get("files") or {}
        pdf_images: Dict[str, Tuple[str, int, int, bytes, Optional[bytes]]] = {}  # fid -> (im_name, iw, ih, z_rgb, z_alpha)
        im_counter = 1

        for el in elements:
            if el.get("isDeleted"):
                continue
            etype = el.get("type", "")
            ex = float(el.get("x", 0.0))
            ey = float(el.get("y", 0.0))
            ew = float(el.get("width", 0.0))
            eh = float(el.get("height", 0.0))
            sw = max(0.5, float(el.get("strokeWidth", 1.5)) * scale)
            st_rgb = _hex_to_rgb01(el.get("strokeColor"))
            bg_c = _hex_to_rgb01(el.get("backgroundColor"))
            dashed = el.get("strokeStyle") in ("dashed", "dotted")

            if etype == "image":
                fid = str(el.get("fileId") or "")
                if fid and fid in files_map:
                    if fid not in pdf_images:
                        png_b, _ = resolve_scene_file_to_png(files_map[fid], target_px=128)
                        dec = decode_png_to_rgb_alpha(png_b) if png_b else None
                        if dec:
                            iw, ih, rgb_b, alpha_b = dec
                            z_rgb = zlib.compress(rgb_b, 6)
                            z_alpha = zlib.compress(alpha_b, 6) if alpha_b is not None else None
                            pdf_images[fid] = (f"Im{im_counter}", iw, ih, z_rgb, z_alpha)
                            im_counter += 1
                    if fid in pdf_images:
                        im_name = pdf_images[fid][0]
                        x0, y_top = tx(ex), ty(ey)
                        rw, rh = max(1.0, ew * scale), max(1.0, eh * scale)
                        y0 = y_top - rh
                        ops.append(f"q {rw:.2f} 0 0 {rh:.2f} {x0:.2f} {y0:.2f} cm /{im_name} Do Q")
                continue

            if etype in ("rectangle", "frame"):
                x0, y_top = tx(ex), ty(ey)
                rw, rh = ew * scale, eh * scale
                y0 = y_top - rh
                ops.append("q")
                ops.append(f"{sw:.2f} w")
                if dashed:
                    ops.append("[4 3] 0 d")
                if bg_c and etype != "frame":
                    ops.append(f"{bg_c[0]:.3f} {bg_c[1]:.3f} {bg_c[2]:.3f} rg")
                if st_rgb:
                    ops.append(f"{st_rgb[0]:.3f} {st_rgb[1]:.3f} {st_rgb[2]:.3f} RG")
                paint = "B" if (bg_c and etype != "frame" and st_rgb) else ("f" if (bg_c and etype != "frame") else "S")
                ops.append(f"{x0:.2f} {y0:.2f} {rw:.2f} {rh:.2f} re {paint}")
                ops.append("Q")
                if etype == "frame" and el.get("name"):
                    lbl = _pdf_escape(str(el["name"]))
                    ops.append(f"BT /F2 {max(7.0, 10.0 * scale):.2f} Tf 0.35 0.42 0.52 rg {x0:.2f} {y_top + 4.0:.2f} Td ({lbl}) Tj ET")

            elif etype == "diamond":
                cx, cy = tx(ex + ew * 0.5), ty(ey + eh * 0.5)
                rx, ry = (ew * 0.5) * scale, (eh * 0.5) * scale
                ops.append("q")
                ops.append(f"{sw:.2f} w")
                if bg_c:
                    ops.append(f"{bg_c[0]:.3f} {bg_c[1]:.3f} {bg_c[2]:.3f} rg")
                if st_rgb:
                    ops.append(f"{st_rgb[0]:.3f} {st_rgb[1]:.3f} {st_rgb[2]:.3f} RG")
                paint = "B" if (bg_c and st_rgb) else ("f" if bg_c else "S")
                ops.append(f"{cx:.2f} {cy + ry:.2f} m {cx + rx:.2f} {cy:.2f} l {cx:.2f} {cy - ry:.2f} l {cx - rx:.2f} {cy:.2f} l h {paint}")
                ops.append("Q")

            elif etype == "ellipse":
                cx, cy = tx(ex + ew * 0.5), ty(ey + eh * 0.5)
                rx, ry = (ew * 0.5) * scale, (eh * 0.5) * scale
                k = 0.55228475
                kx, ky = rx * k, ry * k
                ops.append("q")
                ops.append(f"{sw:.2f} w")
                if bg_c:
                    ops.append(f"{bg_c[0]:.3f} {bg_c[1]:.3f} {bg_c[2]:.3f} rg")
                if st_rgb:
                    ops.append(f"{st_rgb[0]:.3f} {st_rgb[1]:.3f} {st_rgb[2]:.3f} RG")
                paint = "B" if (bg_c and st_rgb) else ("f" if bg_c else "S")
                ops.append(
                    f"{cx + rx:.2f} {cy:.2f} m "
                    f"{cx + rx:.2f} {cy + ky:.2f} {cx + kx:.2f} {cy + ry:.2f} {cx:.2f} {cy + ry:.2f} c "
                    f"{cx - kx:.2f} {cy + ry:.2f} {cx - rx:.2f} {cy + ky:.2f} {cx - rx:.2f} {cy:.2f} c "
                    f"{cx - rx:.2f} {cy - ky:.2f} {cx - kx:.2f} {cy - ry:.2f} {cx:.2f} {cy - ry:.2f} c "
                    f"{cx + kx:.2f} {cy - ry:.2f} {cx + rx:.2f} {cy - ky:.2f} {cx + rx:.2f} {cy:.2f} c h {paint}"
                )
                ops.append("Q")

            elif etype in ("line", "arrow"):
                pts = el.get("points") or [[0, 0], [ew, eh]]
                if len(pts) < 2:
                    continue
                is_closed = (etype == "line" and len(pts) >= 4 and abs(pts[0][0] - pts[-1][0]) < 1.5 and abs(pts[0][1] - pts[-1][1]) < 1.5)
                ops.append("q")
                ops.append(f"{sw:.2f} w")
                if dashed:
                    ops.append("[4 3] 0 d")
                if st_rgb:
                    ops.append(f"{st_rgb[0]:.3f} {st_rgb[1]:.3f} {st_rgb[2]:.3f} RG")
                if is_closed and bg_c:
                    ops.append(f"{bg_c[0]:.3f} {bg_c[1]:.3f} {bg_c[2]:.3f} rg")
                path_cmds = [f"{tx(ex + float(pts[0][0])):.2f} {ty(ey + float(pts[0][1])):.2f} m"]
                for pt in pts[1:]:
                    path_cmds.append(f"{tx(ex + float(pt[0])):.2f} {ty(ey + float(pt[1])):.2f} l")
                if is_closed:
                    paint = "B" if (bg_c and st_rgb) else ("f" if bg_c else "S")
                    ops.append(" ".join(path_cmds) + f" h {paint}")
                else:
                    ops.append(" ".join(path_cmds) + " S")
                if etype == "arrow" and el.get("endArrowhead") and st_rgb:
                    p1x, p1y = tx(ex + float(pts[-2][0])), ty(ey + float(pts[-2][1]))
                    p2x, p2y = tx(ex + float(pts[-1][0])), ty(ey + float(pts[-1][1]))
                    ang = math.atan2(p2y - p1y, p2x - p1x)
                    ah = max(4.5, 8.0 * scale)
                    a1x, a1y = p2x - ah * math.cos(ang - 0.45), p2y - ah * math.sin(ang - 0.45)
                    a2x, a2y = p2x - ah * math.cos(ang + 0.45), p2y - ah * math.sin(ang + 0.45)
                    ops.append(f"{st_rgb[0]:.3f} {st_rgb[1]:.3f} {st_rgb[2]:.3f} rg {p2x:.2f} {p2y:.2f} m {a1x:.2f} {a1y:.2f} l {a2x:.2f} {a2y:.2f} l h f")
                ops.append("Q")

            elif etype == "text":
                raw_txt = str(el.get("text") or "")
                if not raw_txt.strip():
                    continue
                fs = max(5.5, float(el.get("fontSize", 12)) * scale)
                fg = st_rgb or (0.06, 0.09, 0.16)
                font_ref = "/F2" if el.get("fontFamily") == 3 else "/F1"
                lines = raw_txt.split("\n")
                for li, ln in enumerate(lines):
                    esc = _pdf_escape(ln)
                    if not esc.strip():
                        continue
                    lx = tx(ex)
                    ly = ty(ey + (li + 0.85) * float(el.get("fontSize", 12)) * 1.25)
                    ops.append(f"BT {font_ref} {fs:.2f} Tf {fg[0]:.3f} {fg[1]:.3f} {fg[2]:.3f} rg {lx:.2f} {ly:.2f} Td ({esc}) Tj ET")

        stream_bytes = ("\n".join(ops) + "\n").encode("latin-1", errors="replace")

        # Construir objetos XObject de imágenes (RGB + SMask opcional) a partir del ID 7
        xobj_refs: List[str] = []
        extra_objs: List[bytes] = []
        next_obj_id = 7
        for im_name, iw, ih, z_rgb, z_alpha in pdf_images.values():
            smask_ref = ""
            if z_alpha is not None:
                smask_id = next_obj_id
                next_obj_id += 1
                extra_objs.append(
                    f"{smask_id} 0 obj\n<< /Type /XObject /Subtype /Image /Width {iw} /Height {ih} /ColorSpace /DeviceGray /BitsPerComponent 8 /Filter /FlateDecode /Length {len(z_alpha)} >>\nstream\n".encode("ascii")
                    + z_alpha
                    + b"\nendstream\nendobj\n"
                )
                smask_ref = f" /SMask {smask_id} 0 R"
            im_id = next_obj_id
            next_obj_id += 1
            extra_objs.append(
                f"{im_id} 0 obj\n<< /Type /XObject /Subtype /Image /Width {iw} /Height {ih} /ColorSpace /DeviceRGB /BitsPerComponent 8{smask_ref} /Filter /FlateDecode /Length {len(z_rgb)} >>\nstream\n".encode("ascii")
                + z_rgb
                + b"\nendstream\nendobj\n"
            )
            xobj_refs.append(f"/{im_name} {im_id} 0 R")

        xobj_dict = f" /XObject << {' '.join(xobj_refs)} >>" if xobj_refs else ""

        # Ensamblar PDF 1.4 binario válido con tabla xref exacta
        objects: List[bytes] = [
            b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
            b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
            f"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_w:.2f} {page_h:.2f}] /Resources << /Font << /F1 4 0 R /F2 5 0 R >>{xobj_dict} >> /Contents 6 0 R >>\nendobj\n".encode("ascii"),
            b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
            b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>\nendobj\n",
            f"6 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii") + stream_bytes + b"endstream\nendobj\n",
        ] + extra_objs

        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets: List[int] = [0]
        for obj in objects:
            offsets.append(len(out))
            out.extend(obj)
        xref_pos = len(out)
        out.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
        out.extend(b"0000000000 65535 f \n")
        for off in offsets[1:]:
            out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
        out.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii"))

        os.makedirs(os.path.dirname(os.path.abspath(output_path)) or ".", exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(out)
        return output_path


class PNGExporter:
    """Exportador PNG de alta resolución usando renderizadores nativos del sistema (cero pip)."""

    @classmethod
    def export(cls, scene_dict: Dict[str, Any], output_path: str, width: int = 2000) -> str:
        os.makedirs(os.path.dirname(os.path.abspath(output_path)) or ".", exist_ok=True)
        with tempfile.TemporaryDirectory() as td:
            svg_tmp = os.path.join(td, "render.svg")
            SVGExporter.export(scene_dict, svg_tmp)

            if shutil.which("rsvg-convert"):
                subprocess.run(["rsvg-convert", "-w", str(width), "-o", output_path, svg_tmp], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                return output_path
            if shutil.which("inkscape"):
                subprocess.run(["inkscape", svg_tmp, f"--export-width={width}", f"--export-filename={output_path}"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                return output_path
            if shutil.which("qlmanage"):
                subprocess.run(["qlmanage", "-t", "-s", str(width), "-o", td, svg_tmp], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                ql_png = os.path.join(td, "render.svg.png")
                if os.path.isfile(ql_png):
                    shutil.copyfile(ql_png, output_path)
                    return output_path
            raise RuntimeError("No se encontró un rasterizador SVG->PNG nativo (rsvg-convert, inkscape o qlmanage).")


class MermaidExporter:
    """Compila cualquier escena Sketion en código Mermaid `flowchart LR` limpio."""

    @staticmethod
    def _clean_label(txt: str) -> str:
        s = re.sub(r"\s+", " ", str(txt or "").strip())
        return s.replace('"', "'").replace("[", "(").replace("]", ")")[:64]

    @classmethod
    def to_mermaid(cls, scene_dict: Dict[str, Any]) -> str:
        elements = [e for e in scene_dict.get("elements", []) if not e.get("isDeleted")]
        texts = [e for e in elements if e.get("type") == "text"]
        frames = [e for e in elements if e.get("type") == "frame"]

        # Identificar nodos principales (cajas suficientemente grandes, diamantes, elipses y polígonos cerrados)
        candidates: List[Dict[str, Any]] = []
        for el in elements:
            et = el.get("type")
            ew = float(el.get("width", 0.0))
            eh = float(el.get("height", 0.0))
            if et in ("rectangle", "diamond", "ellipse") and ew >= 100.0 and eh >= 52.0:
                if ew > 900.0 and eh > 400.0:
                    continue  # Ignorar contenedores de fondo gigantes
                candidates.append(el)
            elif et == "line" and el.get("points") and len(el["points"]) >= 5:
                pts = el["points"]
                if abs(pts[0][0] - pts[-1][0]) < 2.0 and abs(pts[0][1] - pts[-1][1]) < 2.0 and ew >= 100.0 and eh >= 52.0:
                    candidates.append(el)

        # Asociar textos internos a cada nodo
        node_records: List[Dict[str, Any]] = []
        used_text_ids = set()
        for idx, nd in enumerate(candidates):
            nx, ny = float(nd.get("x", 0.0)), float(nd.get("y", 0.0))
            nw, nh = float(nd.get("width", 0.0)), float(nd.get("height", 0.0))
            inside: List[Tuple[float, str]] = []
            for t in texts:
                if t.get("containerId") == nd.get("id"):
                    inside.append((float(t.get("fontSize", 12)), str(t.get("text", ""))))
                    used_text_ids.add(t.get("id"))
                    continue
                tx = float(t.get("x", 0.0)) + float(t.get("width", 0.0)) * 0.5
                ty = float(t.get("y", 0.0)) + float(t.get("height", 0.0)) * 0.5
                if (nx - 4.0) <= tx <= (nx + nw + 4.0) and (ny - 4.0) <= ty <= (ny + nh + 4.0):
                    inside.append((float(t.get("fontSize", 12)), str(t.get("text", ""))))
                    used_text_ids.add(t.get("id"))
            if not inside:
                continue
            inside.sort(key=lambda pair: pair[0], reverse=True)
            title = cls._clean_label(inside[0][1])
            if not title or title.upper() in ("LEGEND", "CORE HERO"):
                if len(inside) > 1:
                    title = cls._clean_label(inside[1][1])
                else:
                    continue
            mid = f"N{idx+1}"
            et = nd.get("type")
            all_t = " ".join(x[1].upper() for x in inside)
            if et == "diamond":
                decl = f'{mid}{{"{title}"}}'
            elif et == "ellipse":
                decl = f'{mid}(["{title}"])'
            elif "DATABASE" in all_t or "POSTGRES" in all_t or "REDIS" in all_t or "DB" in all_t:
                decl = f'{mid}[("{title}")]'
            elif et == "line":
                decl = f'{mid}{{{{"{title}"}}}}'
            else:
                decl = f'{mid}["{title}"]'
            node_records.append({
                "mid": mid,
                "decl": decl,
                "cx": nx + nw * 0.5,
                "cy": ny + nh * 0.5,
                "x": nx, "y": ny, "w": nw, "h": nh,
                "frameId": nd.get("frameId"),
            })

        def nearest_node(px: float, py: float) -> Optional[str]:
            best_mid, best_d = None, 1e9
            for nr in node_records:
                dx = max(nr["x"] - px, 0.0, px - (nr["x"] + nr["w"]))
                dy = max(nr["y"] - py, 0.0, py - (nr["y"] + nr["h"]))
                d = math.hypot(dx, dy)
                if d < best_d:
                    best_d = d
                    best_mid = nr["mid"]
            return best_mid if best_d <= 65.0 else None

        edge_lines: List[str] = []
        seen_edges = set()
        for el in elements:
            if el.get("type") != "arrow":
                continue
            pts = el.get("points") or []
            if len(pts) < 2:
                continue
            ax, ay = float(el.get("x", 0.0)), float(el.get("y", 0.0))
            s_id = nearest_node(ax + float(pts[0][0]), ay + float(pts[0][1]))
            t_id = nearest_node(ax + float(pts[-1][0]), ay + float(pts[-1][1]))
            if not s_id or not t_id or s_id == t_id or (s_id, t_id) in seen_edges:
                continue
            # Buscar etiqueta de flecha más cercana al punto medio
            mid_pt = pts[len(pts) // 2]
            mx, my = ax + float(mid_pt[0]), ay + float(mid_pt[1])
            elbl = ""
            best_td = 52.0
            for t in texts:
                if t.get("id") in used_text_ids:
                    continue
                tx = float(t.get("x", 0.0)) + float(t.get("width", 0.0)) * 0.5
                ty = float(t.get("y", 0.0)) + float(t.get("height", 0.0)) * 0.5
                d = math.hypot(tx - mx, ty - my)
                if d < best_td:
                    best_td = d
                    elbl = cls._clean_label(t.get("text", ""))
            seen_edges.add((s_id, t_id))
            if elbl:
                edge_lines.append(f'    {s_id} -->|"{elbl}"| {t_id}')
            else:
                edge_lines.append(f"    {s_id} --> {t_id}")

        out_lines = ["flowchart LR"]
        frame_title = cls._clean_label(frames[0].get("name", "")) if frames else ""
        if frame_title and node_records:
            out_lines.append(f'    subgraph SG0["{frame_title}"]')
            for nr in node_records:
                out_lines.append(f"        {nr['decl']}")
            out_lines.append("    end")
        else:
            for nr in node_records:
                out_lines.append(f"    {nr['decl']}")
        out_lines.extend(edge_lines)
        return "\n".join(out_lines) + "\n"

    @classmethod
    def export(cls, scene_dict: Dict[str, Any], output_path: str) -> str:
        os.makedirs(os.path.dirname(os.path.abspath(output_path)) or ".", exist_ok=True)
        code = cls.to_mermaid(scene_dict)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(code)
        return output_path


def export_dual_theme(render_fn: Callable[[Any], Any],
                      output_stem: str,
                      alt_text: str = "Sketion Architecture Diagram",
                      light_style: Any = None,
                      dark_style: Any = None,
                      write_markdown_snippet: bool = True) -> Dict[str, str]:
    """
    Genera variantes sincronizadas claro (`_light.svg`) y oscuro (`_dark.svg`) junto con el
    bloque HTML `<picture>` compatible con GitHub READMEs.
    """
    from design.theme_engine import VisualStyleType

    l_style = light_style or VisualStyleType.TECH
    d_style = dark_style or VisualStyleType.BLUEPRINT

    stem = output_stem[:-4] if output_stem.lower().endswith(".svg") else output_stem
    light_path = f"{stem}_light.svg"
    dark_path = f"{stem}_dark.svg"

    res_light = render_fn(l_style)
    res_dark = render_fn(d_style)

    scene_l = res_light.scene.to_dict() if hasattr(res_light, "scene") else (res_light.to_dict() if hasattr(res_light, "to_dict") else res_light)
    scene_d = res_dark.scene.to_dict() if hasattr(res_dark, "scene") else (res_dark.to_dict() if hasattr(res_dark, "to_dict") else res_dark)

    os.makedirs(os.path.dirname(os.path.abspath(light_path)) or ".", exist_ok=True)
    SVGExporter.export(scene_l, light_path)
    SVGExporter.export(scene_d, dark_path)

    rel_light = os.path.basename(light_path)
    rel_dark = os.path.basename(dark_path)
    picture_html = (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark)" srcset="{rel_dark}">\n'
        f'  <source media="(prefers-color-scheme: light)" srcset="{rel_light}">\n'
        f'  <img alt="{alt_text}" src="{rel_light}" width="100%">\n'
        "</picture>\n"
    )
    md_path = ""
    if write_markdown_snippet:
        md_path = f"{stem}_dual.md"
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(picture_html)

    return {
        "light_svg": light_path,
        "dark_svg": dark_path,
        "markdown_snippet": md_path,
        "picture_html": picture_html,
    }
