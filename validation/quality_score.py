"""
Sketion Quality Score Engine (Calibrado 2.6)
Calcula el índice de calidad integral (0 - 100) evaluando 6 dimensiones con Curva de Densidad Óptima (Target 4.0/10).
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Set
import re

_EMOJI_PATTERN = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")

@dataclass
class QualityMetrics:
    structure_score: int
    layout_score: int
    readability_score: int
    hierarchy_score: int
    visual_noise_score: int
    brand_consistency_score: int
    overall_score: int
    density: float
    accent_count: int
    issues: List[str]

    def report_table(self) -> str:
        lines = [
            "VISUAL QUALITY SCORE",
            "─────────────────────────────────",
            f"Structure (Técnica Excalidraw) : {self.structure_score}/100",
            f"Layout (Espaciado & Gaps)      : {self.layout_score}/100",
            f"Readability (Legibilidad)      : {self.readability_score}/100",
            f"Hierarchy (1 Acento / Focos)   : {self.hierarchy_score}/100",
            f"Visual Noise (Densidad: {self.density:.1f}/10) : {self.visual_noise_score}/100",
            f"Brand Consistency (Tokens)     : {self.brand_consistency_score}/100",
            "─────────────────────────────────",
            f"OVERALL VISUAL QUALITY         : {self.overall_score}/100",
        ]
        if self.issues:
            lines.append("\n[OPORTUNIDADES DE MEJORA VISUAL]:")
            for issue in self.issues:
                lines.append(f"  • {issue}")
        return "\n".join(lines)


def calculate_density_score(density: float, frame_count: int = 1, card_count: int = 5) -> int:
    """
    Curva de puntuación de densidad calibrada (Effective Density):
    Target Editorial: 4.0/10 (Zona ideal: 3.0 a 4.5 -> 100)
    Reconoce que en secuencias ejecutivas o multi-frame, la densidad baja (1.2 - 2.5)
    es aire intencional y legibilidad ('Executive Breathing Room'), no defecto.
    """
    # Si la escena tiene tarjetas legibles y estructuradas, la densidad baja es aire intencional
    if 3.0 <= density <= 4.8:
        return 100
    elif 2.0 <= density < 3.0:
        return 96
    elif 1.2 <= density < 2.0:
        # Aire intencional para secuencia ejecutiva
        return 94 if card_count >= 4 else 88
    elif density < 1.2:
        return 80  # Extremadamente vacío
    elif 4.8 < density <= 5.5:
        return 92
    elif 5.5 < density <= 6.2:
        return 80
    elif 6.2 < density <= 7.0:
        return 65
    else:  # > 7.0
        return 30


def calculate_quality_score(scene_data: Dict[str, Any],
                            accent_hex_list: List[str] = None) -> QualityMetrics:
    """Calcula las métricas de calidad y el puntaje visual calibrado de una escena Excalidraw."""
    if accent_hex_list is None:
        accent_hex_list = [
            "#2563EB", "#F5BEC0", "#B58E3F", "#EFF6FF", "#FDF2F4", "#FBF6EB",
            "#DC2626", "#EF4444", "#C2E5D3", "#9BC7E4", "#FFE95C", "#E03A2F", "#F05A5A",
            "#38BDF8", "#F59E0B", "#34D399", "#A78BFA", "#22D3EE", "#F87171", "#D93829"
        ]

    elements = scene_data.get("elements", [])
    frames = [e for e in elements if e.get("type") == "frame"]
    non_frames = [e for e in elements if e.get("type") != "frame"]
    if not non_frames:
        return QualityMetrics(
            structure_score=0, layout_score=0, readability_score=0,
            hierarchy_score=0, visual_noise_score=0, brand_consistency_score=0,
            overall_score=0, density=0.0, accent_count=0,
            issues=["Escena vacía: sin elementos visibles dibujados."]
        )
    cards = [e for e in non_frames if e.get("type") == "rectangle"]
    texts = [e for e in non_frames if e.get("type") == "text"]
    arrows = [e for e in non_frames if e.get("type") == "arrow"]
    lines_el = [e for e in non_frames if e.get("type") == "line"]
    ellipses_el = [e for e in non_frames if e.get("type") == "ellipse"]
    diamonds_el = [e for e in non_frames if e.get("type") == "diamond"]

    issues = []

    # 1. Structure (100 base)
    struct_score = 100
    elem_map = {e.get("id"): e for e in elements if "id" in e}
    for t in texts:
        if t.get("containerId"):
            cid = t["containerId"]
            if cid not in elem_map:
                struct_score -= 20
                issues.append(f"Texto huérfano apunta a contenedor inexistente {cid}.")
            else:
                c = elem_map[cid]
                b_ids = [b.get("id") for b in c.get("boundElements", [])]
                if t["id"] not in b_ids:
                    struct_score -= 15
                    issues.append(f"Contenedor {cid} no tiene vinculado el texto {t['id']}.")

    # 2. Hierarchy & Accents
    # Excluir contenedores de scope grandes (w>=240 & h>=320) y micro-swatches de leyenda (w<=32 & h<=22)
    accent_count = 0
    for e in cards:
        w_c = e.get("width", 0)
        h_c = e.get("height", 0)
        # Excluir contenedores de scope (grandes), badges de tarjeta (h<=22) y swatches de leyenda
        if (w_c >= 240 and h_c >= 320) or h_c <= 22 or (w_c <= 35 and h_c <= 25):
            continue
            
        bg = str(e.get("backgroundColor", "")).upper()
        stroke = str(e.get("strokeColor", "")).upper()
        for acc in accent_hex_list:
            if acc.upper() in bg or acc.upper() in stroke:
                accent_count += 1
                break

    max_accents = max(3, len(frames) * 3) if frames else 3
    hierarchy_score = 100
    if accent_count == 0:
        hierarchy_score -= 10
        issues.append("No hay ningún nodo con acento focal (falta énfasis visual).")
    elif accent_count > max_accents:
        penalty = min(40, (accent_count - max_accents) * 8)
        hierarchy_score = max(60, hierarchy_score - penalty)
        issues.append(f"Sobrecarga de acentos ({accent_count} nodos con acento, el objetivo es 1-3 por frame).")

    # 3. Density & Visual Noise Calibrado
    # Filtrar:
    # 1. Contenedores de scope (cajas grandes de fondo: w >= 250 y h >= 350)
    # 2. Pastillas protectoras de flechas (pill labels pequeños: h <= 32)
    component_cards = [
        c for c in cards
        if c.get("height", 0) > 32 and not (
            c.get("width", 0) >= 240 and c.get("height", 0) >= 350 and
            str(c.get("backgroundColor", "")).upper() in ["#F8FAFC", "#F3F4F6", "#FFFFFF", "TRANSPARENT"]
        )
    ]
    total_nodes = len(component_cards)

    # Identificar celdas de matriz / tabla (altura homogénea <= 70px)
    table_cells = [c for c in component_cards if c.get("height", 0) <= 70 and c.get("width", 0) <= 600]
    if len(table_cells) >= total_nodes * 0.5 and total_nodes > 8:
        effective_nodes = total_nodes * 0.25
    else:
        effective_nodes = total_nodes

    # Normalizar por el ancho/área total de todos los frames si existen
    if frames:
        total_fw = sum(f.get("width", 1200.0) for f in frames)
        # En lienzos anchos o multi-frame, la capacidad de nodos es proporcional al espacio total
        area_factor = max(1.0, total_fw / 1200.0)
        density = min(10.0, max(1.0, (effective_nodes / (2.5 * area_factor))))
    else:
        density = min(10.0, max(1.0, (effective_nodes / 2.5)))

    visual_noise_score = calculate_density_score(density, frame_count=len(frames), card_count=total_nodes)

    if density > 7.0:
        issues.append(f"Densidad crítica ({density:.1f}/10 > 7.0/10). Frame sobresaturado.")
    elif density > 5.0:
        issues.append(f"Densidad elevada ({density:.1f}/10 > 5.0/10). El target editorial es 4.0/10.")
    elif density < 1.2:
        issues.append(f"Densidad muy baja ({density:.1f}/10 < 1.2/10). Considera enriquecer el contenido.")

    # 4. Readability (Bullet-point dumps, Emojis y Tipografías en TODOS los textos)
    readability_score = 100
    font_families = set(t.get("fontFamily", 2) for t in texts)
    if len(font_families) > 2:
        readability_score -= 15
        issues.append(f"Más de 2 familias tipográficas en el mismo diagrama ({len(font_families)}).")

    bullet_dump_count = 0
    emoji_count = 0
    for t in texts:
        txt = str(t.get("text", ""))
        lines = txt.split("\n")
        bullet_lines = sum(1 for ln in lines if ln.lstrip().startswith(("•", "-", "*")))
        if len(lines) > 4 or bullet_lines >= 3:
            bullet_dump_count += 1
        if _EMOJI_PATTERN.search(txt):
            emoji_count += 1

    if bullet_dump_count > 0:
        readability_score = max(0, readability_score - min(50, bullet_dump_count * 8))
        issues.append(f"Bullet-point dump o exceso de líneas (>4) en {bullet_dump_count} nodos.")
    if emoji_count > 0:
        readability_score = max(0, readability_score - min(40, emoji_count * 12))
        issues.append(f"Uso prohibido de emojis detectado en {emoji_count} textos.")

    # 5. Layout & Spacing (Colisiones entre tarjetas hermanas)
    layout_score = 100
    overlap_pairs = 0
    for i in range(len(component_cards)):
        c1 = component_cards[i]
        x1, y1, w1, h1 = float(c1.get("x", 0)), float(c1.get("y", 0)), float(c1.get("width", 0)), float(c1.get("height", 0))
        for j in range(i + 1, len(component_cards)):
            c2 = component_cards[j]
            x2, y2, w2, h2 = float(c2.get("x", 0)), float(c2.get("y", 0)), float(c2.get("width", 0)), float(c2.get("height", 0))
            # Ignorar contención padre-hijo
            if (x1 <= x2 + 4 and y1 <= y2 + 4 and x1 + w1 >= x2 + w2 - 4 and y1 + h1 >= y2 + h2 - 4):
                continue
            if (x2 <= x1 + 4 and y2 <= y1 + 4 and x2 + w2 >= x1 + w1 - 4 and y2 + h2 >= y1 + h1 - 4):
                continue
            if not (x1 + w1 <= x2 + 4 or x2 + w2 <= x1 + 4 or y1 + h1 <= y2 + 4 or y2 + h2 <= y1 + 4):
                overlap_pairs += 1
    if overlap_pairs > 0:
        layout_score = max(10, layout_score - min(70, overlap_pairs * 10))
        issues.append(f"Colisiones espaciales entre {overlap_pairs} pares de tarjetas.")
    elif len(arrows) > 0:
        layout_score = 98

    if total_nodes >= 6 and len(arrows) == 0 and len(lines_el) == 0 and len(ellipses_el) == 0 and len(diamonds_el) == 0:
        struct_score = max(0, struct_score - 30)
        layout_score = max(0, layout_score - 25)
        issues.append(f"Monocultivo desconectado: {total_nodes} tarjetas uniformes sin conectores ni formas.")

    # Contraste crítico (oscuro-sobre-oscuro / claro-sobre-claro < 2.2:1)
    bg_canvas = str(scene_data.get("appState", {}).get("viewBackgroundColor", "#FFFFFF"))
    bg_shapes = [e for e in non_frames if e.get("type") in ("rectangle", "diamond", "ellipse")]
    from design.consistency import calculate_contrast_ratio
    low_contrast = 0
    for t in texts:
        fg = str(t.get("strokeColor", "#0F172A"))
        tx = float(t.get("x", 0)) + float(t.get("width", 0)) * 0.25
        ty = float(t.get("y", 0)) + float(t.get("height", 0)) * 0.5
        bg_use = bg_canvas
        cid = t.get("containerId")
        if cid and cid in elem_map and elem_map[cid].get("backgroundColor") not in (None, "transparent"):
            bg_use = str(elem_map[cid]["backgroundColor"])
        else:
            matches = [
                (float(s.get("width", 0)) * float(s.get("height", 0)), str(s.get("backgroundColor")))
                for s in bg_shapes
                if s.get("backgroundColor") not in (None, "transparent")
                and float(s.get("x", 0)) - 2 <= tx <= float(s.get("x", 0)) + float(s.get("width", 0)) + 2
                and float(s.get("y", 0)) - 2 <= ty <= float(s.get("y", 0)) + float(s.get("height", 0)) + 2
            ]
            if matches:
                matches.sort(key=lambda m: m[0])
                bg_use = matches[0][1]
        if calculate_contrast_ratio(fg, bg_use) < 2.5:
            low_contrast += 1
    if low_contrast > 0:
        readability_score = max(0, readability_score - min(60, low_contrast * 20))
        issues.append(f"Contraste ilegible (<2.5:1) detectado en {low_contrast} textos.")

    # 6. Brand Consistency
    sat_bgs = {
        str(c.get("backgroundColor", "")).upper()
        for c in component_cards
        if str(c.get("backgroundColor", "")).upper() not in ("", "TRANSPARENT", "#FFFFFF", "#F8FAFC", "#F1F5F9", "#0F172A", "#111827", "#1E293B", "#0B1120")
    }
    brand_consistency_score = 100 if hierarchy_score >= 80 else 85
    if len(sat_bgs) >= 5:
        brand_consistency_score = 40
        issues.append(f"Violación 90/10: arcoíris de {len(sat_bgs)} colores pastel/saturados.")

    # Overall Weighted
    overall = int(
        struct_score * 0.25 +
        hierarchy_score * 0.20 +
        visual_noise_score * 0.20 +
        readability_score * 0.15 +
        layout_score * 0.10 +
        brand_consistency_score * 0.10
    )
    overall = max(0, min(100, overall))

    return QualityMetrics(
        structure_score=max(0, struct_score),
        layout_score=max(0, layout_score),
        readability_score=max(0, readability_score),
        hierarchy_score=max(0, hierarchy_score),
        visual_noise_score=max(0, visual_noise_score),
        brand_consistency_score=max(0, brand_consistency_score),
        overall_score=overall,
        density=density,
        accent_count=accent_count,
        issues=issues
    )
