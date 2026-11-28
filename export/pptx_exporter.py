"""
Sketion Native PowerPoint (.pptx) Exporter (v12.4 — 100% Python stdlib OpenXML)
Genera presentaciones widescreen 16:9 (.pptx) con formas vectoriales y textos NATIVOS EDITABLES
compatibles con Microsoft PowerPoint, Apple Keynote y Google Slides — cero dependencias pip.
"""

import os
import zipfile
from typing import Any, Dict, List, Optional, Tuple
from xml.sax.saxutils import escape as xml_escape

from ._image_embed_utils import resolve_scene_file_to_png


# Widescreen 16:9 en EMUs (13.333 in x 7.5 in; 1 in = 914400 EMU)
SLIDE_W_EMU = 12192000
SLIDE_H_EMU = 6858000


def _clean_hex(color: Optional[str]) -> Optional[str]:
    if not color:
        return None
    s = str(color).strip()
    if not s or s.lower() == "transparent":
        return None
    if s.startswith("#"):
        s = s[1:]
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return None
    try:
        int(s, 16)
        return s.upper()
    except ValueError:
        return None


class PPTXExporter:
    """Compila escenas Sketion en archivos OpenXML `.pptx` nativos editables (0 dependencias)."""

    @classmethod
    def export(cls, scene_dict: Dict[str, Any], output_path: str) -> str:
        elements = [e for e in scene_dict.get("elements", []) if not e.get("isDeleted")]
        bg_hex = _clean_hex(scene_dict.get("appState", {}).get("viewBackgroundColor", "#FFFFFF")) or "FFFFFF"

        # Bounding box real de la escena
        min_x, min_y = float("inf"), float("inf")
        max_x, max_y = float("-inf"), float("-inf")
        for el in elements:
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
            min_x, min_y, max_x, max_y = 0.0, 0.0, 1280.0, 720.0

        pad_px = 32.0
        scene_w = max(200.0, (max_x - min_x) + 2 * pad_px)
        scene_h = max(140.0, (max_y - min_y) + 2 * pad_px)

        margin_emu = 280000
        avail_w = SLIDE_W_EMU - 2 * margin_emu
        avail_h = SLIDE_H_EMU - 2 * margin_emu
        scale = min(avail_w / scene_w, avail_h / scene_h)

        drawn_w = scene_w * scale
        drawn_h = scene_h * scale
        off_x = (SLIDE_W_EMU - drawn_w) * 0.5
        off_y = (SLIDE_H_EMU - drawn_h) * 0.5

        def to_x(px: float) -> int:
            return int(round(off_x + (px - min_x + pad_px) * scale))

        def to_y(py: float) -> int:
            return int(round(off_y + (py - min_y + pad_px) * scale))

        def to_dim(d: float) -> int:
            return max(12700, int(round(d * scale)))

        # Escala de fuente (pt -> hundredths of a point)
        px_to_pt = (scale / 12700.0)

        shapes_xml: List[str] = []
        shape_id = 10
        files_map: Dict[str, Any] = scene_dict.get("files") or {}
        media_files: Dict[str, Tuple[str, str, bytes]] = {}  # fileId -> (rId, media_filename, raw_bytes)
        next_media_idx = 1

        for el in elements:
            etype = el.get("type", "")
            ex = float(el.get("x", 0.0))
            ey = float(el.get("y", 0.0))
            ew = float(el.get("width", 0.0))
            eh = float(el.get("height", 0.0))
            st_hex = _clean_hex(el.get("strokeColor"))
            fill_hex = _clean_hex(el.get("backgroundColor"))
            sw_emu = max(9525, int(round(float(el.get("strokeWidth", 1.5)) * scale * 0.85)))
            dashed = el.get("strokeStyle") in ("dashed", "dotted")
            dash_xml = '<a:prstDash val="dash"/>' if dashed else ""

            if etype == "image":
                fid = str(el.get("fileId") or "")
                if fid and fid in files_map:
                    if fid not in media_files:
                        png_b, svg_b = resolve_scene_file_to_png(files_map[fid], target_px=128)
                        if png_b:
                            rid_img = f"rId{next_media_idx + 1}"
                            mname = f"image{next_media_idx}.png"
                            media_files[fid] = (rid_img, mname, png_b)
                            next_media_idx += 1
                        elif svg_b:
                            rid_img = f"rId{next_media_idx + 1}"
                            mname = f"image{next_media_idx}.svg"
                            media_files[fid] = (rid_img, mname, svg_b)
                            next_media_idx += 1
                    if fid in media_files:
                        rid_img, mname, _ = media_files[fid]
                        shape_id += 1
                        shapes_xml.append(
                            f'<p:pic><p:nvPicPr><p:cNvPr id="{shape_id}" name="{mname}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
                            f'<p:blipFill><a:blip r:embed="{rid_img}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
                            f'<p:spPr><a:xfrm><a:off x="{to_x(ex)}" y="{to_y(ey)}"/><a:ext cx="{to_dim(ew)}" cy="{to_dim(eh)}"/></a:xfrm>'
                            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
                        )
                continue

            if etype in ("rectangle", "frame", "ellipse", "diamond"):
                shape_id += 1
                if etype == "ellipse":
                    prst = "ellipse"
                elif etype == "diamond":
                    prst = "diamond"
                elif el.get("roundness") and etype != "frame":
                    prst = "roundRect"
                else:
                    prst = "rect"
                fill_xml = (f'<a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill>' if (fill_hex and etype != "frame") else "<a:noFill/>")
                ln_xml = (f'<a:ln w="{sw_emu}"><a:solidFill><a:srgbClr val="{st_hex}"/></a:solidFill>{dash_xml}</a:ln>' if st_hex else '<a:ln><a:noFill/></a:ln>')
                shapes_xml.append(
                    f'<p:sp><p:nvSpPr><p:cNvPr id="{shape_id}" name="Shape {shape_id}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
                    f'<p:spPr><a:xfrm><a:off x="{to_x(ex)}" y="{to_y(ey)}"/><a:ext cx="{to_dim(ew)}" cy="{to_dim(eh)}"/></a:xfrm>'
                    f'<a:prstGeom prst="{prst}"><a:avLst/></a:prstGeom>{fill_xml}{ln_xml}</p:spPr>'
                    f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>'
                )

            elif etype in ("line", "arrow"):
                pts = el.get("points") or [[0.0, 0.0], [ew, eh]]
                if len(pts) < 2:
                    continue
                is_closed = (etype == "line" and len(pts) >= 4 and abs(pts[0][0] - pts[-1][0]) < 2.0 and abs(pts[0][1] - pts[-1][1]) < 2.0)
                xs = [ex + float(p[0]) for p in pts]
                ys = [ey + float(p[1]) for p in pts]
                bx0, by0 = min(xs), min(ys)
                bw = max(1.0, max(xs) - bx0)
                bh = max(1.0, max(ys) - by0)
                shape_id += 1

                if is_closed:
                    path_cmds = [f'<a:moveTo><a:pt x="{int(round((xs[0]-bx0)*100))}" y="{int(round((ys[0]-by0)*100))}"/></a:moveTo>']
                    for px_i, py_i in zip(xs[1:], ys[1:]):
                        path_cmds.append(f'<a:lnTo><a:pt x="{int(round((px_i-bx0)*100))}" y="{int(round((py_i-by0)*100))}"/></a:lnTo>')
                    path_cmds.append("<a:close/>")
                    fill_xml = (f'<a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill>' if fill_hex else "<a:noFill/>")
                    ln_xml = (f'<a:ln w="{sw_emu}"><a:solidFill><a:srgbClr val="{st_hex or "334155"}"/></a:solidFill>{dash_xml}</a:ln>')
                    shapes_xml.append(
                        f'<p:sp><p:nvSpPr><p:cNvPr id="{shape_id}" name="Poly {shape_id}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
                        f'<p:spPr><a:xfrm><a:off x="{to_x(bx0)}" y="{to_y(by0)}"/><a:ext cx="{to_dim(bw)}" cy="{to_dim(bh)}"/></a:xfrm>'
                        f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/>'
                        f'<a:pathLst><a:path w="{max(100, int(round(bw*100)))}" h="{max(100, int(round(bh*100)))}">{"".join(path_cmds)}</a:path></a:pathLst></a:custGeom>'
                        f'{fill_xml}{ln_xml}</p:spPr><p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>'
                    )
                else:
                    # Polilínea o flecha por segmentos ortogonales/directos
                    path_cmds = [f'<a:moveTo><a:pt x="{int(round((xs[0]-bx0)*100))}" y="{int(round((ys[0]-by0)*100))}"/></a:moveTo>']
                    for px_i, py_i in zip(xs[1:], ys[1:]):
                        path_cmds.append(f'<a:lnTo><a:pt x="{int(round((px_i-bx0)*100))}" y="{int(round((py_i-by0)*100))}"/></a:lnTo>')
                    tail_xml = '<a:tailEnd type="triangle" w="med" len="med"/>' if (etype == "arrow" and el.get("endArrowhead")) else ""
                    ln_xml = f'<a:ln w="{sw_emu}"><a:solidFill><a:srgbClr val="{st_hex or "64748B"}"/></a:solidFill>{dash_xml}{tail_xml}</a:ln>'
                    shapes_xml.append(
                        f'<p:sp><p:nvSpPr><p:cNvPr id="{shape_id}" name="Connector {shape_id}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
                        f'<p:spPr><a:xfrm><a:off x="{to_x(bx0)}" y="{to_y(by0)}"/><a:ext cx="{to_dim(bw)}" cy="{to_dim(bh)}"/></a:xfrm>'
                        f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/>'
                        f'<a:pathLst><a:path w="{max(100, int(round(bw*100)))}" h="{max(100, int(round(bh*100)))}">{"".join(path_cmds)}</a:path></a:pathLst></a:custGeom>'
                        f'<a:noFill/>{ln_xml}</p:spPr><p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>'
                    )

            elif etype == "text":
                raw_txt = str(el.get("text") or "")
                if not raw_txt.strip():
                    continue
                shape_id += 1
                fg_hex = st_hex or "0F172A"
                fs_pt = max(6.0, float(el.get("fontSize", 12)) * px_to_pt * 0.92)
                fs_sz = int(round(fs_pt * 100))
                font_face = "Courier New" if el.get("fontFamily") == 3 else "Inter"
                align_map = {"center": "ctr", "right": "r", "left": "l"}
                al = align_map.get(str(el.get("textAlign", "left")).lower(), "l")
                lines = raw_txt.split("\n")
                est_w = max(ew, max(len(ln) for ln in lines) * float(el.get("fontSize", 12)) * 0.65 + 16.0)
                est_h = max(eh, len(lines) * float(el.get("fontSize", 12)) * 1.4 + 8.0)
                bold_attr = ' b="1"' if float(el.get("fontSize", 12)) >= 14 else ""
                p_xml = "".join(
                    f'<a:p><a:pPr algn="{al}"/><a:r><a:rPr lang="en-US" sz="{fs_sz}"{bold_attr} dirty="0">'
                    f'<a:solidFill><a:srgbClr val="{fg_hex}"/></a:solidFill><a:latin typeface="{font_face}"/></a:rPr>'
                    f'<a:t>{xml_escape(ln)}</a:t></a:r></a:p>'
                    for ln in lines
                )
                shapes_xml.append(
                    f'<p:sp><p:nvSpPr><p:cNvPr id="{shape_id}" name="Text {shape_id}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
                    f'<p:spPr><a:xfrm><a:off x="{to_x(ex)}" y="{to_y(ey)}"/><a:ext cx="{to_dim(est_w)}" cy="{to_dim(est_h)}"/></a:xfrm>'
                    f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
                    f'<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0"/><a:lstStyle/>{p_xml}</p:txBody></p:sp>'
                )

        slide_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
            '<p:cSld>'
            f'<p:bg><p:bgPr><a:solidFill><a:srgbClr val="{bg_hex}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
            '<p:spTree>'
            '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            + "".join(shapes_xml)
            + "</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>"
        )

        content_types = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Default Extension="png" ContentType="image/png"/>'
            '<Default Extension="svg" ContentType="image/svg+xml"/>'
            '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
            '<Override PartName="/ppt/slides/slide1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
            '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>'
            '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>'
            '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
            "</Types>"
        )
        root_rels = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
            "</Relationships>"
        )
        pres_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
            '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
            '<p:sldIdLst><p:sldId id="256" r:id="rId2"/></p:sldIdLst>'
            f'<p:sldSz cx="{SLIDE_W_EMU}" cy="{SLIDE_H_EMU}" type="screen16x9"/>'
            '<p:notesSz cx="6858000" cy="9144000"/></p:presentation>'
        )
        pres_rels = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide1.xml"/>'
            "</Relationships>"
        )
        img_rels_xml = "".join(
            f'<Relationship Id="{rid_img}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/{mname}"/>'
            for rid_img, mname, _ in media_files.values()
        )
        slide_rels = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
            + img_rels_xml
            + "</Relationships>"
        )
        layout_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">'
            '<p:cSld name="Blank"><p:spTree>'
            '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            "</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>"
        )
        layout_rels = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>'
            "</Relationships>"
        )
        master_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
            '<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
            '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            "</p:spTree></p:cSld>"
            '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
            '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst></p:sldMaster>'
        )
        master_rels = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
            "</Relationships>"
        )
        theme_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Sketion Theme">'
            '<a:themeElements><a:clrScheme name="Sketion">'
            '<a:dk1><a:srgbClr val="0F172A"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>'
            '<a:dk2><a:srgbClr val="334155"/></a:dk2><a:lt2><a:srgbClr val="F8FAFC"/></a:lt2>'
            '<a:accent1><a:srgbClr val="2563EB"/></a:accent1><a:accent2><a:srgbClr val="059669"/></a:accent2>'
            '<a:accent3><a:srgbClr val="D97706"/></a:accent3><a:accent4><a:srgbClr val="DC2626"/></a:accent4>'
            '<a:accent5><a:srgbClr val="4F46E5"/></a:accent5><a:accent6><a:srgbClr val="0891B2"/></a:accent6>'
            '<a:hlink><a:srgbClr val="2563EB"/></a:hlink><a:folHlink><a:srgbClr val="4F46E5"/></a:folHlink>'
            "</a:clrScheme>"
            '<a:fontScheme name="Sketion"><a:majorFont><a:latin typeface="Inter"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>'
            '<a:minorFont><a:latin typeface="Inter"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme>'
            '<a:fmtScheme name="Sketion"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>'
            '<a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>'
            '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
            '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme>'
            "</a:themeElements></a:theme>"
        )

        os.makedirs(os.path.dirname(os.path.abspath(output_path)) or ".", exist_ok=True)
        with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", content_types)
            zf.writestr("_rels/.rels", root_rels)
            zf.writestr("ppt/presentation.xml", pres_xml)
            zf.writestr("ppt/_rels/presentation.xml.rels", pres_rels)
            zf.writestr("ppt/slides/slide1.xml", slide_xml)
            zf.writestr("ppt/slides/_rels/slide1.xml.rels", slide_rels)
            zf.writestr("ppt/slideLayouts/slideLayout1.xml", layout_xml)
            zf.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", layout_rels)
            zf.writestr("ppt/slideMasters/slideMaster1.xml", master_xml)
            zf.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", master_rels)
            zf.writestr("ppt/theme/theme1.xml", theme_xml)
            for _, mname, mbytes in media_files.values():
                zf.writestr(f"ppt/media/{mname}", mbytes)
        return output_path
