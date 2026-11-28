"""
Sketion Stdlib Image Embedding Utilities (v13.0)
Permite incrustar logos/íconos reales (PNG y SVG) dentro de exportaciones `.pptx` y `.pdf`
sin dependencias pip externas (100% Python stdlib + rasterizador nativo del OS opcional).
"""

import base64
import hashlib
import os
import shutil
import struct
import subprocess
import tempfile
import zlib
from typing import Dict, Optional, Tuple


_SVG_RASTER_CACHE: Dict[str, bytes] = {}


def decode_data_url(data_url: str) -> Tuple[str, bytes]:
    """Decodifica un data URL (`data:mime;base64,...`) a `(mime_type, raw_bytes)`."""
    s = str(data_url or "").strip()
    if not s.startswith("data:") or "," not in s:
        return "", b""
    header, payload = s.split(",", 1)
    mime = header[5:].split(";")[0].strip().lower()
    if ";base64" in header.lower():
        try:
            return mime, base64.b64decode(payload)
        except Exception:
            return mime, b""
    return mime, payload.encode("utf-8")


def svg_bytes_to_png_bytes(svg_bytes: bytes, size: int = 128) -> Optional[bytes]:
    """
    Rasteriza un icono/logo SVG a PNG nítido usando herramientas nativas del sistema
    (`rsvg-convert`, `inkscape` o macOS `qlmanage`), con caché en memoria por hash.
    """
    if not svg_bytes:
        return None
    cache_key = f"{hashlib.md5(svg_bytes).hexdigest()}_{size}"
    if cache_key in _SVG_RASTER_CACHE:
        return _SVG_RASTER_CACHE[cache_key]

    with tempfile.TemporaryDirectory() as td:
        svg_path = os.path.join(td, "icon.svg")
        png_path = os.path.join(td, "icon.png")
        with open(svg_path, "wb") as f:
            f.write(svg_bytes)
        try:
            if shutil.which("rsvg-convert"):
                subprocess.run(
                    ["rsvg-convert", "-w", str(size), "-h", str(size), "-o", png_path, svg_path],
                    check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                )
            elif shutil.which("inkscape"):
                subprocess.run(
                    ["inkscape", svg_path, f"--export-width={size}", f"--export-filename={png_path}"],
                    check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                )
            elif shutil.which("qlmanage"):
                subprocess.run(
                    ["qlmanage", "-t", "-s", str(size), "-o", td, svg_path],
                    check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                )
                ql_out = os.path.join(td, "icon.svg.png")
                if os.path.isfile(ql_out):
                    png_path = ql_out
            else:
                return None

            if os.path.isfile(png_path):
                data = open(png_path, "rb").read()
                if data.startswith(b"\x89PNG\r\n\x1a\n"):
                    _SVG_RASTER_CACHE[cache_key] = data
                    return data
        except Exception:
            return None
    return None


def resolve_scene_file_to_png(file_entry: Dict[str, str], target_px: int = 128) -> Tuple[Optional[bytes], Optional[bytes]]:
    """
    Resuelve una entrada de `scene["files"][fileId]` a `(png_bytes, svg_bytes)`.
    Siempre preserva `png_bytes` para PNGs nativos y rasteriza SVGs si el OS dispone de herramienta nativa.
    """
    if not isinstance(file_entry, dict):
        return None, None
    mime, raw = decode_data_url(file_entry.get("dataURL", ""))
    if not raw:
        return None, None
    if mime == "image/png" or raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return raw, None
    if mime == "image/svg+xml" or raw.lstrip().startswith((b"<svg", b"<?xml")):
        png_b = svg_bytes_to_png_bytes(raw, size=target_px)
        return png_b, raw
    return None, None


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def decode_png_to_rgb_alpha(png_bytes: bytes) -> Optional[Tuple[int, int, bytes, Optional[bytes]]]:
    """
    Decodificador PNG 8-bit 100% Python stdlib -> `(width, height, rgb_bytes, alpha_bytes_or_None)`
    para incrustación directa como XObject `/Image` + `/SMask` en PDF 1.4.
    Soporta tipos de color 0 (Gray), 2 (RGB), 3 (Indexed PLTE+tRNS), 4 (Gray+A) y 6 (RGBA).
    """
    if not png_bytes or not png_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return None

    pos = 8
    width = height = bit_depth = color_type = interlace = 0
    idat_chunks = []
    plte = b""
    trns = b""

    while pos + 8 <= len(png_bytes):
        length = struct.unpack(">I", png_bytes[pos:pos + 4])[0]
        ctype = png_bytes[pos + 4:pos + 8]
        data = png_bytes[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR" and len(data) >= 13:
            width, height, bit_depth, color_type, _, _, interlace = struct.unpack(">IIBBBBB", data[:13])
        elif ctype == b"PLTE":
            plte = data
        elif ctype == b"tRNS":
            trns = data
        elif ctype == b"IDAT":
            idat_chunks.append(data)
        elif ctype == b"IEND":
            break

    if width <= 0 or height <= 0 or bit_depth != 8 or interlace != 0:
        return None

    bpp_map = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
    bpp = bpp_map.get(color_type)
    if not bpp:
        return None

    try:
        raw = zlib.decompress(b"".join(idat_chunks))
    except Exception:
        return None

    stride = width * bpp
    if len(raw) < height * (stride + 1):
        return None

    # Desfiltrar scanlines PNG (0..4)
    prev = bytearray(stride)
    pixels = bytearray(height * stride)
    in_pos = 0
    for row in range(height):
        ftype = raw[in_pos]
        in_pos += 1
        cur = bytearray(raw[in_pos:in_pos + stride])
        in_pos += stride
        if ftype == 1:  # Sub
            for i in range(bpp, stride):
                cur[i] = (cur[i] + cur[i - bpp]) & 0xFF
        elif ftype == 2:  # Up
            for i in range(stride):
                cur[i] = (cur[i] + prev[i]) & 0xFF
        elif ftype == 3:  # Average
            for i in range(stride):
                left = cur[i - bpp] if i >= bpp else 0
                cur[i] = (cur[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:  # Paeth
            for i in range(stride):
                a = cur[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                cur[i] = (cur[i] + _paeth(a, b, c)) & 0xFF
        pixels[row * stride:(row + 1) * stride] = cur
        prev = cur

    rgb = bytearray(width * height * 3)
    alpha: Optional[bytearray] = None

    if color_type == 2:  # RGB
        return width, height, bytes(pixels), None
    if color_type == 6:  # RGBA
        alpha = bytearray(width * height)
        for i in range(width * height):
            rgb[i * 3:i * 3 + 3] = pixels[i * 4:i * 4 + 3]
            alpha[i] = pixels[i * 4 + 3]
        return width, height, bytes(rgb), bytes(alpha)
    if color_type == 0:  # Grayscale
        for i in range(width * height):
            v = pixels[i]
            rgb[i * 3] = rgb[i * 3 + 1] = rgb[i * 3 + 2] = v
        return width, height, bytes(rgb), None
    if color_type == 4:  # Gray + Alpha
        alpha = bytearray(width * height)
        for i in range(width * height):
            v = pixels[i * 2]
            rgb[i * 3] = rgb[i * 3 + 1] = rgb[i * 3 + 2] = v
            alpha[i] = pixels[i * 2 + 1]
        return width, height, bytes(rgb), bytes(alpha)
    if color_type == 3 and plte:  # Indexed
        has_trns = len(trns) > 0
        if has_trns:
            alpha = bytearray(width * height)
        for i in range(width * height):
            idx = pixels[i]
            if idx * 3 + 3 <= len(plte):
                rgb[i * 3:i * 3 + 3] = plte[idx * 3:idx * 3 + 3]
            if alpha is not None:
                alpha[i] = trns[idx] if idx < len(trns) else 255
        return width, height, bytes(rgb), (bytes(alpha) if alpha is not None else None)
    return None
