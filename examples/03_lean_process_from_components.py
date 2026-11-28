"""
Ejemplo 3: Composición de Proceso Lean / VSM a partir de Componentes de Ingeniería
Muestra cómo Sketion combina:
[Pattern: Sequential Flow + Decision Loop] + [Components: Lean Stations, WIP Buffers, Rework] + [Style: SKETION_ENGINEERING]
"""

import os
import sys

workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, workspace_dir)

import sketion
from sketion import ExcalidrawScene, ThemeEngine, VisualStyleType, VisualDensity

def main():
    print("🏭 Componiendo Proceso Industrial Lean / VSM a partir de componentes semánticos...\n")

    palette = ThemeEngine.get_palette(VisualStyleType.ENGINEERING)
    scene = ExcalidrawScene()
    fid = scene.add_frame("Manufactura Industrial — Balance de Línea & TOC", 40, 20, 1820, 950)

    # Header
    scene.add_rect(60, 35, 1780, 55, bg="#0F172A", stroke="#0F172A", roundness_type=3, frame_id=fid)
    scene.add_text(85, 48, "LÍNEA DE PRODUCCIÓN MULTI-FAMILIA (A, B, C) — DIAGNÓSTICO DE CUELLO DE BOTELLA", font_size=13, font_family=2, color="#10B981", frame_id=fid)
    scene.add_text(85, 68, "Patrón: Sequential Pipeline + Rework Loop · Estilo: SKETION_ENGINEERING · Densidad: Medium", font_size=9, font_family=1, color="#CBD5E1", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # ESTACIONES DE TRABAJO SECUENCIALES + BUFFERS DE INVENTARIO (WIP)
    # ═════════════════════════════════════════════════════════════════════════
    stations = [
        # (title, sub, badge, is_hero, x, bg, stroke)
        ("1. Corte Láser", "Cap: 2.800 u/sem · Ciclo 4.2m\nVariabilidad: Baja (σ=0.3)", "ESTACIÓN 1", False, 80, "#F8FAFC", "#334155"),
        ("2. Mecanizado CNC", "Cap: 2.300 u/sem · Ciclo 5.1m\nVariabilidad: Media (σ=0.6)", "ESTACIÓN 2", False, 420, "#F8FAFC", "#334155"),
        ("3. Ensamblaje Final", "Cap: 1.700 u/sem · Ciclo 8.4m\nMayor tiempo de ciclo medio", "CUELLO BOTELLA (TOC)", True, 760, "#FFF5F2", "#D93829"),
        ("4. Inspección Óptica", "Cap: 2.000 u/sem · Ciclo 6.0m\nMayor variabilidad (σ=1.8)", "CONTROL CALIDAD", False, 1140, "#EFF6FF", "#0284C7"),
        ("5. Empaque & Palet", "Cap: 2.500 u/sem · Ciclo 4.8m\nDespacho a centro logístico", "ESTACIÓN FINAL", False, 1500, "#F0FDF4", "#16A34A")
    ]

    for stit, ssub, sbadge, is_h, sx, sbg, sstr in stations:
        scene.add_quad_card(sx, 160, 240, 120, stit, ssub, badge=sbadge, is_hero=is_h, icon="server", frame_id=fid)

    # Buffers de Inventario (WIP) entre estaciones
    scene.add_rect(335, 185, 70, 70, bg="#FEF3C7", stroke="#D97706", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_text(342, 195, "WIP 1", font_size=10, font_family=2, color="#92400E", frame_id=fid)
    scene.add_text(342, 220, "400 u", font_size=10, font_family=1, color="#78350F", frame_id=fid)

    # WIP Crítico (1.600 unidades acumuladas antes del cuello de botella)
    scene.add_rect(675, 175, 70, 90, bg="#FEE2E2", stroke="#DC2626", stroke_w=2.0, roundness_type=3, frame_id=fid)
    scene.add_text(682, 185, "🔴 CRÍTICO", font_size=8, font_family=2, color="#991B1B", frame_id=fid)
    scene.add_text(682, 210, "1.600 u", font_size=12, font_family=2, color="#991B1B", frame_id=fid)
    scene.add_text(682, 235, "Acumuladas", font_size=8, font_family=1, color="#7F1D1D", frame_id=fid)

    # WIP Secundario (900 unidades acumuladas después del cuello de botella)
    scene.add_rect(1015, 175, 70, 90, bg="#FEF3C7", stroke="#D97706", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_text(1022, 185, "🟡 ALERTA", font_size=8, font_family=2, color="#92400E", frame_id=fid)
    scene.add_text(1022, 210, "900 u", font_size=12, font_family=2, color="#92400E", frame_id=fid)
    scene.add_text(1022, 235, "Acumuladas", font_size=8, font_family=1, color="#78350F", frame_id=fid)

    scene.add_rect(1395, 185, 70, 70, bg="#F0FDF4", stroke="#16A34A", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_text(1402, 195, "WIP 3", font_size=10, font_family=2, color="#166534", frame_id=fid)
    scene.add_text(1402, 220, "150 u", font_size=10, font_family=1, color="#14532D", frame_id=fid)

    # Flechas de Flujo Secuencial
    scene.add_arrow(320, 220, 335, 220, stroke="#334155", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(405, 220, 420, 220, stroke="#334155", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(660, 220, 675, 220, stroke="#334155", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(745, 220, 760, 220, stroke="#DC2626", stroke_w=2.0, frame_id=fid)
    scene.add_arrow(1000, 220, 1015, 220, stroke="#334155", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(1085, 220, 1140, 220, stroke="#334155", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(1380, 220, 1395, 220, stroke="#334155", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(1465, 220, 1500, 220, stroke="#16A34A", stroke_w=1.5, frame_id=fid)

    # Bucle de Reproceso Inferior (7% Retrabajo de Inspección a Mecanizado)
    scene.add_arrow(1260, 280, 540, 280, stroke="#DC2626", stroke_w=2.0, dashed=True, frame_id=fid)
    scene.add_rect(800, 310, 240, 30, bg="#FEE2E2", stroke="#DC2626", stroke_w=1.0, roundness_type=3, frame_id=fid)
    scene.add_text(810, 318, "◀ Bucle de Reproceso (7% Defectos)", font_size=9, font_family=2, color="#991B1B", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # PANEL INFERIOR: MATRIZ DE DECISIÓN PRIORIZADA (A3 LEAN)
    # ═════════════════════════════════════════════════════════════════════════
    scene.add_rect(80, 420, 1660, 480, bg="#FFFFFF", stroke="#0F172A", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_text(105, 445, "MATRIZ DE DECISIÓN Y PLAN DE ACCIÓN INMEDIATO (LEAN 6-SIGMA)", font_size=12, font_family=2, color="#0F172A", frame_id=fid)

    actions = [
        ("ACCION 1 (INMEDIATA)", "Rebalanceo de tareas de Ensamblaje hacia Estación 2 y 4 para bajar tiempo de ciclo a 6.2 min.", "ALTO IMPACTO", "#16A34A", "#F0FDF4", 105),
        ("ACCION 2 (CALIDAD)", "Poka-Yoke en Mecanizado CNC para erradicar el 7% de rebabas que causan el retrabajo.", "MEDIO IMPACTO", "#0284C7", "#EFF6FF", 515),
        ("ACCION 3 (KANBAN)", "Límite WIP máximo de 500 unidades antes de Ensamblaje mediante sistema de tarjetas pull.", "CONTROL FLUJO", "#D97706", "#FFFBEB", 925),
        ("ACCION 4 (MANTENIMIENTO)", "Plan TPM preventivo en CNC para reducir paradas no planificadas de 12h/semana a < 2h.", "ESTABILIDAD", "#7C3AED", "#F5F3FF", 1335)
    ]

    for atit, adesc, abadge, acol, abg, ax in actions:
        scene.add_rect(ax, 490, 385, 380, bg=abg, stroke=acol, stroke_w=1.2, roundness_type=3, frame_id=fid)
        scene.add_rect(ax + 14, 505, 160, 24, bg=acol, stroke=acol, roundness_type=3, frame_id=fid)
        scene.add_text(ax + 20, 511, abadge, font_size=8, font_family=2, color="#FFFFFF", frame_id=fid)
        scene.add_text(ax + 14, 545, atit, font_size=11, font_family=2, color="#0F172A", frame_id=fid)
        scene.add_line(ax + 14, 565, ax + 370, 565, stroke=acol, stroke_w=1.0, frame_id=fid)
        scene.add_text(ax + 14, 580, adesc, font_size=9, font_family=1, color="#334155", frame_id=fid)

    # Exportación
    out_excalidraw = os.path.join(workspace_dir, "docs", "output_composed_lean_process.excalidraw")
    out_svg = os.path.join(workspace_dir, "docs", "output_composed_lean_process.svg")

    scene.save(out_excalidraw)
    sketion.export(scene, out_svg, format="svg")

    print(f"✅ Proceso Lean compuesto exportado:")
    print(f"   • Excalidraw: {out_excalidraw}")
    print(f"   • SVG:        {out_svg}")

if __name__ == "__main__":
    main()
