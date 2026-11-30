"""
Generador oficial de la Guía Visual No Técnica de Sketion v13.0 (con Analogías y Ejemplos Claros)
Explica qué hace el proyecto y cómo funciona por dentro sin tecnicismos, usando la analogía de
"Un Estudio de Arquitectura + Imprenta Automática de 5 Especialistas".
Compila `docs/sketion_guia_no_tecnica.excalidraw` y `.svg` con el propio motor Sketion v13.0.
"""

import os
import sys

workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, workspace_dir)

import sketion
from design.consistency import VisualConsistencyEngine
from render.excalidraw_builder import ExcalidrawScene
from validation.validator import validate_scene


def build_non_technical_diagram():
    scene = ExcalidrawScene(roughness=0, bg_color="#FFFFFF")
    fid = scene.add_frame("SKETION v13.0 — GUIA VISUAL SIN TECNICISMOS (ANALOGIAS Y EJEMPLOS)", 20.0, 20.0, 1840.0, 1240.0)

    logo_path = os.path.join(workspace_dir, "assets", "logo.png")

    # ── CABECERA AMIGABLE Y SOBRIA (BLANCO Y NEGRO + LOGO OFICIAL) ──
    scene.add_rect(50.0, 48.0, 1780.0, 78.0, bg="#0F172A", stroke="#0F172A", stroke_w=1.5, roundness_type=3, frame_id=fid)
    if os.path.isfile(logo_path):
        scene.add_icon(logo_path, 68.0, 64.0, size=46.0, frame_id=fid)
    scene.add_text(130.0, 60.0, "QUE ES SKETION Y COMO FUNCIONA POR DENTRO (EXPLICADO CON ANALOGIAS)", font_size=16, font_family=2, color="#FFFFFF", frame_id=fid)
    scene.add_text(130.0, 88.0, "Imagina un estudio de arquitectura + imprenta automatica: le entregas apuntes, tablas o archivos y 5 especialistas construyen tu diagrama listo para presentar.", font_size=11, font_family=2, color="#CBD5E1", frame_id=fid)

    # ── SECCION 1: LA ANALOGIA DE LOS 5 ESPECIALISTAS (FLUJO IZQUIERDA -> DERECHA) ──
    scene.add_rect(50.0, 144.0, 1780.0, 310.0, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.4, roundness_type=3, frame_id=fid)
    scene.add_text(72.0, 160.0, "1. COMO TRABAJA SKETION POR DENTRO: LA ANALOGIA DEL ESTUDIO DE 5 ESPECIALISTAS", font_size=11, font_family=3, color="#0F172A", frame_id=fid)

    specialists = [
        (
            "1. EL TRADUCTOR",
            "Lee lo que ya tienes",
            "Analogia: Como pasarle tus notas en una servilleta, un Excel o un plano tecnico a un asistente.\n\nNo tienes que dibujar nada: entiende textos, minutas de reunion, tablas CSV o archivos tecnicos.",
            "ENTRADA", "file", False,
        ),
        (
            "2. EL DIRECTOR CREATIVO",
            "Elige el mejor formato",
            "Analogia: Un buen disenador nunca usa la misma plantilla aburrida para todo.\n\nDecide si tu idea se entiende mejor como mapa de viaje, cronograma, tablero de KPIs o tabla comparativa.",
            "ESTRATEGIA", "brain", False,
        ),
        (
            "3. EL URBANISTA",
            "Ordena sin enredos",
            "Analogia: Como planear una ciudad bien trazada.\n\nUbica cada bloque en su manzana, destaca lo mas importante en el centro y traza calles rectas sin cruzar textos.",
            "CORAZON HERO", "layers", True,
        ),
        (
            "4. EL INSPECTOR CON LUPA",
            "Revisa antes de entregar",
            "Analogia: Un editor exigente que no deja salir una revista con errores.\n\nComprueba que todo se lea con buen contraste, que no falte ningun dato y que ninguna caja tape a otra.",
            "CALIDAD", "shield", False,
        ),
        (
            "5. LA IMPRENTA MULTIFORMATO",
            "Listo para tu reunion",
            "Analogia: Una imprenta que saca el mismo plano en varios soportes a la vez.\n\nTe entrega el diagrama en PowerPoint editable, PDF, pizarra Excalidraw o imagen nitida para la web.",
            "ENTREGA", "share", False,
        ),
    ]

    sp_w, sp_h, sp_gap = 324.0, 232.0, 28.0
    sp_y = 196.0
    for idx, (tit, sub, desc, badge, ico, is_h) in enumerate(specialists):
        sx = 72.0 + idx * (sp_w + sp_gap)
        bg_c = "#EFF6FF" if is_h else "#FFFFFF"
        st_c = "#2563EB" if is_h else "#CBD5E1"
        scene.add_quad_card(
            sx, sp_y, sp_w, sp_h,
            f"{tit} — {sub}",
            desc,
            badge=badge,
            icon=ico,
            bg=bg_c,
            stroke=st_c,
            text_color="#0F172A",
            is_hero=is_h,
            frame_id=fid,
        )
        if idx < len(specialists) - 1:
            ay = sp_y + sp_h * 0.5
            scene.add_arrow(sx + sp_w, ay, sx + sp_w + sp_gap, ay, stroke="#2563EB" if (is_h or idx == 1) else "#64748B", stroke_w=2.0, frame_id=fid)

    # Conectores hacia abajo (Comparativa y Ejemplos del dia a dia)
    scene.add_arrow(480.0, 454.0, 480.0, 482.0, stroke="#64748B", stroke_w=1.6, frame_id=fid)
    scene.add_arrow(1360.0, 454.0, 1360.0, 482.0, stroke="#2563EB", stroke_w=1.8, frame_id=fid)

    # ── SECCION 2 (IZQUIERDA): ANTES VS CON SKETION (DUELO CLARO Y VISUAL) ──
    scene.add_rect(50.0, 482.0, 860.0, 560.0, bg="#FFFFFF", stroke="#CBD5E1", stroke_w=1.4, roundness_type=3, frame_id=fid)
    scene.add_text(72.0, 500.0, "2. QUE PROBLEMA RESUELVE EN LA VIDA REAL (ANTES VS CON SKETION)", font_size=11, font_family=3, color="#0F172A", frame_id=fid)

    # Tarjeta Problema (Rojo sobrio)
    scene.add_rect(72.0, 532.0, 816.0, 218.0, bg="#FFFFFF", stroke="#DC2626", stroke_w=1.4, roundness_type=3, frame_id=fid)
    scene.add_rect(72.0, 532.0, 816.0, 34.0, bg="#FEF2F2", stroke="#DC2626", stroke_w=1.0, roundness_type=3, frame_id=fid)
    scene.add_text(90.0, 542.0, "SIN SKETION: HACERLO A MANO O CON GENERADORES GENERICOS", font_size=10, font_family=3, color="#991B1B", frame_id=fid)
    bad_rows = [
        "1. Pierdes 2 horas moviendo cajitas en PowerPoint para que queden alineadas.",
        "2. Todas las cajas se ven iguales: no se distingue que es cliente, dato o paso clave.",
        "3. Las flechas se cruzan encima de los textos y el diagrama cuesta trabajo leerlo.",
        "4. Si cambias un dato del proyecto, toca volver a dibujar todo desde cero.",
    ]
    for bi, txt in enumerate(bad_rows):
        scene.add_text(92.0, 580.0 + bi * 38.0, txt, font_size=11, font_family=2, color="#334155", frame_id=fid)

    # Flecha de transformacion central
    scene.add_arrow(480.0, 750.0, 480.0, 792.0, stroke="#2563EB", stroke_w=2.2, frame_id=fid)
    scene.add_rect(380.0, 758.0, 200.0, 24.0, bg="#EFF6FF", stroke="#2563EB", stroke_w=1.0, roundness_type=3, frame_id=fid)
    t_vs = scene.add_text(384.0, 763.0, "TRANSFORMACION EN SEGUNDOS", font_size=9, font_family=3, color="#1D4ED8", align="center", frame_id=fid)
    t_vs["width"] = 192.0

    # Tarjeta Solucion Sketion (Azul/Verde sobrio)
    scene.add_rect(72.0, 794.0, 816.0, 226.0, bg="#F8FAFC", stroke="#059669", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_rect(72.0, 794.0, 816.0, 34.0, bg="#ECFDF5", stroke="#059669", stroke_w=1.0, roundness_type=3, frame_id=fid)
    scene.add_text(90.0, 804.0, "CON SKETION: COMO TENER UN DISENADOR DE DIAGRAMAS EN TU EQUIPO", font_size=10, font_family=3, color="#065F46", frame_id=fid)
    good_rows = [
        "1. Arrastras un archivo o pegas tus notas en Sketion Studio y sale listo en menos de 1 segundo.",
        "2. Usa formas con sentido (cilindros, carpetas, tableros KPI, curvas emocionales) + tu logo.",
        "3. Temas listos para junta directiva (Institucional, Blanco y Negro puro o Modo Oscuro Obsidian).",
        "4. Descargas en PowerPoint editable, PDF, pizarra Excalidraw o web sin perder calidad.",
    ]
    for gi, txt in enumerate(good_rows):
        scene.add_text(92.0, 844.0 + gi * 40.0, txt, font_size=11, font_family=2, color="#0F172A", frame_id=fid)

    # ── SECCION 3 (DERECHA): 4 EJEMPLOS COTIDIANOS (DE TU TRABAJO AL DIAGRAMA) ──
    scene.add_rect(936.0, 482.0, 894.0, 560.0, bg="#FFFFFF", stroke="#2563EB", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_text(958.0, 500.0, "3. EJEMPLOS REALES: QUE LE DAS A SKETION Y QUE TE DEVUELVE", font_size=11, font_family=3, color="#1D4ED8", frame_id=fid)

    ex_x = 958.0
    ex_w = 850.0
    ex_h = 112.0
    ex_gap = 16.0
    ex_y0 = 532.0

    scene.add_actor_node(
        ex_x, ex_y0, ex_w, ex_h,
        "Ejemplo 1 — Acta de Reunion (Ventas, Legal, Finanzas)",
        "Le pegas las notas: 'Ventas califica -> Legal revisa contrato -> Finanzas factura'.\nSketion devuelve: Mapa claro de responsabilidades y pasos sin que nadie se confunda.",
        icon="user", bg="#F8FAFC", stroke="#334155", frame_id=fid,
    )
    scene.add_kpi_sparkline_card(
        ex_x, ex_y0 + (ex_h + ex_gap), ex_w, ex_h,
        "Ejemplo 2 — Reporte de Resultados al Comite / CEO (Bento KPI -> PowerPoint)",
        "Excel -> PPTX",
        delta="PPTX / PDF",
        trend=[32, 44, 51, 63, 78, 92],
        badge="DIRECCION",
        is_hero=True,
        bg="#EFF6FF",
        stroke="#2563EB",
        frame_id=fid,
    )
    scene.add_document_node(
        ex_x, ex_y0 + 2 * (ex_h + ex_gap), ex_w, ex_h,
        "Ejemplo 3 — Experiencia del Cliente o Comparativa de Proveedores",
        "Le cuentas donde se frustra un cliente o que ofrece cada proveedor.\nSketion devuelve: Curva emocional de satisfaccion o tabla comparativa recomendada.",
        badge="NEGOCIO & UX", icon="chart", bg="#F8FAFC", stroke="#334155", frame_id=fid,
    )
    scene.add_device_mockup(
        ex_x, ex_y0 + 3 * (ex_h + ex_gap), ex_w, ex_h + 14.0,
        "Ejemplo 4 — Documentacion de Software o Nube sin Dibujar a Mano",
        "Arrastras un archivo SQL, Docker, Terraform o carpeta de codigo en Studio.\nSketion devuelve: Plano tecnico con logos reales, listo para documentacion o auditoria.",
        device="browser", icon="cloud", bg="#F8FAFC", stroke="#334155", frame_id=fid,
    )

    # ── CALLOUTS RESUMEN + PIE DE PAGINA ──
    scene.add_callout_pin(56.0, 1062.0, 1, "Sin programar: arrastra archivos en Studio", bg="#F8FAFC", stroke="#2563EB", frame_id=fid)
    scene.add_callout_pin(660.0, 1062.0, 2, "Sube tu logo y exporta a PowerPoint o PDF", bg="#F8FAFC", stroke="#047857", frame_id=fid)
    scene.add_callout_pin(1270.0, 1062.0, 3, "100% editable en Excalidraw cuando quieras", bg="#F8FAFC", stroke="#334155", frame_id=fid)

    scene.add_legend_footer(
        50.0, 1114.0, 1780.0,
        swatches=[
            {"label": "Paso del Estudio", "bg": "#FFFFFF", "stroke": "#CBD5E1"},
            {"label": "Corazon del Proceso", "bg": "#EFF6FF", "stroke": "#2563EB"},
            {"label": "Beneficio Comprobado", "bg": "#F8FAFC", "stroke": "#059669"},
            {"label": "Flujo Natural", "bg": "#FFFFFF", "stroke": "#2563EB", "is_arrow": True},
        ],
        note="Sketion v13.0 — Guia Visual No Tecnica creada por el propio motor para equipos de negocio, producto y direccion.",
        frame_id=fid,
    )
    scene.auto_fit_frame(fid, padding=36.0)

    out_dir = os.path.join(workspace_dir, "docs")
    os.makedirs(out_dir, exist_ok=True)
    exc_path = os.path.join(out_dir, "sketion_guia_no_tecnica.excalidraw")
    svg_path = os.path.join(out_dir, "sketion_guia_no_tecnica.svg")
    scene.save(exc_path)
    sketion.export(scene, svg_path, format="svg")

    vcs = VisualConsistencyEngine.evaluate_scene(scene.to_dict())
    _, val = validate_scene(exc_path)
    print(f"[NON-TECH GUIDE] VCS={vcs.vcs_score} passed={vcs.passed} val={val.sketion_overall_score} valid={val.is_valid} findings={vcs.findings}")
    print(f"  -> {exc_path}\n  -> {svg_path}")


if __name__ == "__main__":
    build_non_technical_diagram()
