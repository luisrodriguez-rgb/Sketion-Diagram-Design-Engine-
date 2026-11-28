"""
Sketion Design System — Visual Consistency Engine (v11.0 GA)
Evalúa la coherencia de un diagrama a través de 6 dimensiones de consistencia:
1. Icon Consistency (Coherencia de iconografía por rol)
2. Typography Consistency (Adhesión a la escala tipográfica formal)
3. Spacing & Grid Consistency (Adhesión a la escala de espaciado y márgenes)
4. Brand Treatment Consistency (Aplicación uniforme de tokens de marca)
5. Connector Consistency (Coherencia en grosor y estilo de conectores)
6. WCAG 2.1 Contrast Consistency (Auditoría matemática de contraste AA >4.5:1 y >3.0:1)

Calcula el Visual Consistency Score (VCS: 0–100).
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Tuple
import json
import re

from design.visual_tokens import TypographyScale, SpacingScale, SemanticColorPalette


_EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")


def _rect_overlap(r1: Dict[str, Any], r2: Dict[str, Any], margin: float = 4.0) -> bool:
    x1, y1, w1, h1 = float(r1.get("x", 0)), float(r1.get("y", 0)), float(r1.get("width", 0)), float(r1.get("height", 0))
    x2, y2, w2, h2 = float(r2.get("x", 0)), float(r2.get("y", 0)), float(r2.get("width", 0)), float(r2.get("height", 0))
    if (x1 <= x2 + margin and y1 <= y2 + margin and x1 + w1 >= x2 + w2 - margin and y1 + h1 >= y2 + h2 - margin):
        return False
    if (x2 <= x1 + margin and y2 <= y1 + margin and x2 + w2 >= x1 + w1 - margin and y2 + h2 >= y1 + h1 - margin):
        return False
    return not (x1 + w1 <= x2 + margin or x2 + w2 <= x1 + margin or y1 + h1 <= y2 + margin or y2 + h2 <= y1 + margin)


def _find_containing_rect(text_el: Dict[str, Any], shapes: List[Dict[str, Any]], shape_map: Dict[str, Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    cid = text_el.get("containerId")
    if cid and cid in shape_map:
        return shape_map[cid]
    tx = float(text_el.get("x", 0)) + float(text_el.get("width", 0)) * 0.25
    ty = float(text_el.get("y", 0)) + float(text_el.get("height", 0)) * 0.5
    candidates = []
    for r in shapes:
        rx, ry, rw, rh = float(r.get("x", 0)), float(r.get("y", 0)), float(r.get("width", 0)), float(r.get("height", 0))
        if rx - 2.0 <= tx <= rx + rw + 2.0 and ry - 2.0 <= ty <= ry + rh + 2.0:
            candidates.append((rw * rh, r))
    if not candidates:
        return None
    candidates.sort(key=lambda pair: pair[0])
    return candidates[0][1]


def calculate_relative_luminance(hex_color: str) -> float:
    """
    Calcula la luminancia relativa según la fórmula W3C WCAG 2.1 (sRGB):
    L = 0.2126 * R + 0.7152 * G + 0.0722 * B
    """
    hex_str = hex_color.lstrip("#").strip()
    if len(hex_str) == 3:
        hex_str = "".join(c * 2 for c in hex_str)
    if len(hex_str) != 6:
        return 0.5  # Fallback neutro para transparentes o formatos desconocidos

    try:
        r = int(hex_str[0:2], 16) / 255.0
        g = int(hex_str[2:4], 16) / 255.0
        b = int(hex_str[4:6], 16) / 255.0

        r_lin = r / 12.92 if r <= 0.03928 else ((r + 0.055) / 1.055) ** 2.4
        g_lin = g / 12.92 if g <= 0.03928 else ((g + 0.055) / 1.055) ** 2.4
        b_lin = b / 12.92 if b <= 0.03928 else ((b + 0.055) / 1.055) ** 2.4

        return 0.2126 * r_lin + 0.7152 * g_lin + 0.0722 * b_lin
    except Exception:
        return 0.5


def calculate_contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    """
    Calcula el ratio de contraste matemático WCAG 2.1 entre dos colores HEX:
    Ratio = (L1 + 0.05) / (L2 + 0.05), donde L1 es el color más claro.
    """
    l1 = calculate_relative_luminance(fg_hex)
    l2 = calculate_relative_luminance(bg_hex)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


@dataclass
class ConsistencyReport:
    vcs_score: float  # 0 to 100
    icon_consistency: float  # 0 to 100
    typography_consistency: float  # 0 to 100
    spacing_consistency: float  # 0 to 100
    brand_consistency: float  # 0 to 100
    connector_consistency: float  # 0 to 100
    contrast_consistency: float = 100.0  # 0 to 100 (WCAG 2.1 AA)
    passed: bool = True
    findings: List[str] = field(default_factory=list)


class VisualConsistencyEngine:
    """Motor de validación y cálculo del Visual Consistency Score (VCS)."""

    @classmethod
    def evaluate_scene(cls, scene_dict: Dict[str, Any]) -> ConsistencyReport:
        elements = scene_dict.get("elements", [])
        if not elements:
            return ConsistencyReport(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, False, ["Lienzo vacío: sin elementos vectoriales"])

        findings: List[str] = []

        bg_canvas = scene_dict.get("appState", {}).get("viewBackgroundColor", "#F8FAFC")
        files = scene_dict.get("files", {}) or {}
        rects = [e for e in elements if e.get("type") == "rectangle"]
        all_bg_shapes = [e for e in elements if e.get("type") in ("rectangle", "diamond", "ellipse")]
        shape_map: Dict[str, Dict[str, Any]] = {s["id"]: s for s in all_bg_shapes if s.get("id")}
        rect_map: Dict[str, Dict[str, Any]] = {r["id"]: r for r in rects if r.get("id")}
        container_bgs: Dict[str, str] = {}
        for e in elements:
            eid = e.get("id")
            bg = e.get("backgroundColor")
            if eid and bg and bg != "transparent":
                container_bgs[eid] = bg

        # 1. Typography Consistency Check & Emoji Gate
        text_elements = [e for e in elements if e.get("type") == "text"]
        allowed_sizes = {TypographyScale.DISPLAY_HERO, TypographyScale.DISPLAY_LARGE,
                         TypographyScale.FRAME_TITLE, TypographyScale.FRAME_TITLE_COMPACT,
                         TypographyScale.FRAME_KICKER, TypographyScale.SECTION_HEADER,
                         TypographyScale.CARD_TITLE_LARGE, TypographyScale.CARD_TITLE_MEDIUM,
                         TypographyScale.CARD_TITLE_SMALL, TypographyScale.BODY_TEXT,
                         TypographyScale.BODY_MUTED, TypographyScale.BADGE_TEXT,
                         TypographyScale.MICRO_LABEL, TypographyScale.MICRO_TINY, 15, 22, 24}

        valid_typo = sum(1 for t in text_elements if t.get("fontSize") in allowed_sizes)
        typo_score = (valid_typo / max(1, len(text_elements))) * 100.0 if text_elements else 50.0

        emoji_hits = sum(1 for t in text_elements if _EMOJI_RE.search(str(t.get("text", ""))))
        if emoji_hits > 0:
            findings.append(f"Violación 0 Emojis: {emoji_hits} textos contienen emojis.")
            typo_score = max(0.0, typo_score - emoji_hits * 20.0)

        # 2. Icon & Image Integrity Check
        image_elements = [e for e in elements if e.get("type") == "image"]
        if image_elements:
            valid_imgs = sum(1 for im in image_elements if im.get("fileId") in files)
            icon_score = (valid_imgs / len(image_elements)) * 100.0
            if valid_imgs < len(image_elements):
                findings.append(f"Iconos/Imágenes huérfanas sin entrada en files: {len(image_elements) - valid_imgs}")
        else:
            icon_score = 95.0 if len(rects) <= 12 else 75.0
        if emoji_hits > 0:
            icon_score = min(icon_score, 20.0)

        # 3. Real Spacing, Sibling Collisions & Overflow Check
        component_cards = [
            r for r in rects
            if float(r.get("height", 0)) > 25.0 and not (float(r.get("width", 0)) >= 400.0 and float(r.get("height", 0)) >= 500.0)
        ]
        collision_pairs = 0
        for i in range(len(component_cards)):
            for j in range(i + 1, len(component_cards)):
                if _rect_overlap(component_cards[i], component_cards[j]):
                    collision_pairs += 1
        if collision_pairs > 0:
            findings.append(f"Colisiones espaciales detectadas entre tarjetas: {collision_pairs} pares superpuestos.")

        overflow_count = 0
        for t in text_elements:
            cont = _find_containing_rect(t, component_cards, rect_map)
            if cont:
                cw = float(cont.get("width", 0))
                ch = float(cont.get("height", 0))
                cx = float(cont.get("x", 0))
                cy = float(cont.get("y", 0))
                fs = float(t.get("fontSize", 12))
                lines = str(t.get("text", "")).split("\n")
                est_w = max((len(l) for l in lines), default=0) * fs * 0.56
                est_bottom = float(t.get("y", 0)) + len(lines) * fs * 1.25
                if float(t.get("x", 0)) + est_w > cx + cw + 18.0 or est_bottom > cy + ch + 12.0:
                    overflow_count += 1
        if overflow_count > 0:
            findings.append(f"Desbordamientos de texto fuera de tarjeta: {overflow_count} textos exceden su caja.")

        spacing_score = max(0.0, 100.0 - (collision_pairs * 12.0) - (overflow_count * 6.0))

        # 4. Brand & Palette Discipline Check (90/10 vs Arcoíris)
        card_bgs = {
            str(r.get("backgroundColor", "")).upper()
            for r in component_cards
            if str(r.get("backgroundColor", "")).upper() not in ("", "TRANSPARENT", "#FFFFFF", "#F8FAFC", "#F1F5F9", "#0F172A", "#111827", "#1E293B", "#0B1120")
        }
        if len(card_bgs) >= 5:
            brand_score = 35.0
            findings.append(f"Violación 90/10 (Arcoíris): {len(card_bgs)} colores de fondo saturados/pastel simultáneos.")
        elif len(card_bgs) == 4:
            brand_score = 78.0
        else:
            brand_score = 99.0

        # 5. Connector Consistency Check
        arrows = [e for e in elements if e.get("type") in ("arrow", "line")]
        actual_arrows = [e for e in elements if e.get("type") == "arrow"]
        sparkline_lines = [e for e in elements if e.get("type") == "line" and len(e.get("points") or []) >= 3]
        ellipses = [e for e in elements if e.get("type") == "ellipse"]
        # Detectar visualizaciones no-flujo legítimas (Bento KPI con sparklines o Matriz/Tabla con celdas contiguas)
        adjacent_cell_pairs = 0
        for i in range(len(component_cards)):
            ci = component_cards[i]
            xi, yi, wi, hi = float(ci.get("x", 0)), float(ci.get("y", 0)), float(ci.get("width", 0)), float(ci.get("height", 0))
            for j in range(i + 1, len(component_cards)):
                cj = component_cards[j]
                xj, yj, wj, hj = float(cj.get("x", 0)), float(cj.get("y", 0)), float(cj.get("width", 0)), float(cj.get("height", 0))
                if (abs((xi + wi) - xj) <= 1.0 and abs(yi - yj) <= 1.0) or (abs((yi + hi) - yj) <= 1.0 and abs(xi - xj) <= 1.0):
                    adjacent_cell_pairs += 1
        is_structured_grid_or_kpi = (len(sparkline_lines) >= 2 and len(ellipses) >= 2) or (adjacent_cell_pairs >= 6)

        disconnected_wall = False
        if actual_arrows:
            valid_arrows = sum(1 for a in actual_arrows if 1.0 <= float(a.get("strokeWidth", 1.5)) <= 3.5)
            connector_score = (valid_arrows / len(actual_arrows)) * 100.0
        elif is_structured_grid_or_kpi:
            connector_score = 95.0
        elif len(component_cards) >= 5:
            connector_score = 20.0
            disconnected_wall = True
            findings.append(f"Diagrama desconectado: {len(component_cards)} tarjetas sin flechas ni relaciones.")
        else:
            connector_score = 95.0 if arrows else 85.0

        # 6. WCAG 2.1 Contrast Consistency Check (contra contenedor real rect/diamond/ellipse o canvas)
        compliant_texts = 0
        for t in text_elements:
            fg = t.get("strokeColor", "#0F172A")
            cont = _find_containing_rect(t, all_bg_shapes, shape_map)
            if cont and cont.get("backgroundColor") and cont.get("backgroundColor") != "transparent":
                bg = cont.get("backgroundColor")
            else:
                cid = t.get("containerId")
                bg = container_bgs.get(cid, bg_canvas) if cid else bg_canvas
            ratio = calculate_contrast_ratio(fg, bg)
            font_size = float(t.get("fontSize", 14))
            threshold = 3.0 if font_size >= 18.0 else 4.5
            if ratio >= threshold:
                compliant_texts += 1
            else:
                findings.append(f"WCAG Warning: Texto '{t.get('text', '')[:20]}' ratio {ratio:.2f}:1 < {threshold}:1")

        contrast_score = (compliant_texts / max(1, len(text_elements))) * 100.0 if text_elements else 100.0

        # Weighted VCS
        vcs = (typo_score * 0.25) + (spacing_score * 0.25) + (icon_score * 0.15) + (brand_score * 0.15) + (connector_score * 0.10) + (contrast_score * 0.10)
        vcs = round(min(100.0, max(0.0, vcs)), 1)
        passed = (vcs >= 90.0) and (emoji_hits == 0) and (collision_pairs == 0) and (contrast_score >= 70.0) and (not disconnected_wall)

        return ConsistencyReport(
            vcs_score=vcs,
            icon_consistency=round(icon_score, 1),
            typography_consistency=round(typo_score, 1),
            spacing_consistency=round(spacing_score, 1),
            brand_consistency=round(brand_score, 1),
            connector_consistency=round(connector_score, 1),
            contrast_consistency=round(contrast_score, 1),
            passed=passed,
            findings=findings
        )
