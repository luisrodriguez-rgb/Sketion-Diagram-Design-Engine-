import os
import sys

workspace_dir = "/Users/leonfeliperodriguez/Desktop/Trabajos/Sketion SKILL"
sys.path.insert(0, workspace_dir)

import sketion
from sketion import ExcalidrawScene

def build_sketion_bmc():
    scene = ExcalidrawScene()
    fid = scene.add_frame("Business Model Canvas — Sketion Platform & Engine (v11.0)", 40, 20, 1920, 1180)

    # ═════════════════════════════════════════════════════════════════════════
    # HEADER PRINCIPAL
    # ═════════════════════════════════════════════════════════════════════════
    scene.add_rect(60, 35, 1800, 60, bg="#0F172A", stroke="#0F172A", roundness_type=3, frame_id=fid)
    scene.add_text(85, 46, "BUSINESS MODEL CANVAS — SKETION (PLATAFORMA & MOTOR DE COMPOSICIÓN)", font_size=14, font_family=2, color="#38BDF8", frame_id=fid)
    scene.add_text(85, 70, "Modelo de negocio estratégico: Think. Structure. Build. — De la información a la composición visual editable", font_size=10, font_family=1, color="#CBD5E1", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # LOS 9 BLOQUES DEL CANVAS (MATRIZ 5 COLUMNAS SUPERIOR + 2 COLUMNAS INFERIOR)
    # Dimensiones estándar BMC:
    # Col 1: Socios Clave (x=60, w=340, y=110, h=660)
    # Col 2: Actividades Clave (x=415, w=340, y=110, h=320) & Recursos Clave (x=415, w=340, y=445, h=325)
    # Col 3: Propuesta de Valor (x=770, w=380, y=110, h=660) [HERO]
    # Col 4: Relación Clientes (x=1165, w=340, y=110, h=320) & Canales (x=1165, w=340, y=445, h=325)
    # Col 5: Segmentos de Clientes (x=1520, w=340, y=110, h=660)
    # Fila Inferior:
    # Estructura de Costes (x=60, w=895, y=785, h=360)
    # Fuentes de Ingresos (x=965, w=895, y=785, h=360)
    # ═════════════════════════════════════════════════════════════════════════

    # 1. SOCIOS CLAVE (KEY PARTNERS)
    scene.add_rect(60, 110, 340, 660, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_rect(75, 125, 160, 24, bg="#0284C7", stroke="#0284C7", roundness_type=3, frame_id=fid)
    scene.add_text(85, 131, "1. SOCIOS CLAVE", font_size=9, font_family=2, color="#FFFFFF", frame_id=fid)
    
    partners_text = (
        "• Excalidraw:\n  Base tecnológica del canvas y\n  ecosistema visual abierto.\n\n"
        "• Supabase:\n  Infraestructura cloud para Auth,\n  Storage y sincronización de boards.\n\n"
        "• Proveedores de IA:\n  Gemini (integración nativa),\n  OpenAI, Anthropic y modelos open.\n\n"
        "• Ecosistema Cloud & Hosting:\n  Vercel, AWS / Cloudflare Edge.\n\n"
        "• Sector Educativo & Tech:\n  Universidades, comunidades dev,\n  organizaciones de innovación."
    )
    scene.add_text(75, 170, partners_text, font_size=9, font_family=1, color="#1E293B", frame_id=fid)

    # 2. ACTIVIDADES CLAVE (KEY ACTIVITIES)
    scene.add_rect(415, 110, 340, 320, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_rect(430, 125, 190, 24, bg="#D97706", stroke="#D97706", roundness_type=3, frame_id=fid)
    scene.add_text(440, 131, "2. ACTIVIDADES CLAVE", font_size=9, font_family=2, color="#FFFFFF", frame_id=fid)
    
    act_text = (
        "• Desarrollo de Producto:\n  Canvas, Workspace, Study Mode y sync.\n\n"
        "• Evolución del Sketion Engine:\n  LayoutSolver, Manhattan A*, 20 patrones.\n\n"
        "• Curación de Plantillas & Know-How:\n  Mapeo estructural y benchmarks.\n\n"
        "• Integración Engine ➔ Platform:\n  Prompt ➔ Semántica ➔ Board editable."
    )
    scene.add_text(430, 165, act_text, font_size=9, font_family=1, color="#1E293B", frame_id=fid)

    # 6. RECURSOS CLAVE (KEY RESOURCES)
    scene.add_rect(415, 445, 340, 325, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_rect(430, 460, 180, 24, bg="#059669", stroke="#059669", roundness_type=3, frame_id=fid)
    scene.add_text(440, 466, "6. RECURSOS CLAVE", font_size=9, font_family=2, color="#FFFFFF", frame_id=fid)
    
    res_text = (
        "• Sketion Engine v11.0 GA:\n  ContentModel, Router, DiversityJudge.\n\n"
        "• Ecosistema de 212+ Plantillas:\n  Conocimiento estructural por dominio.\n\n"
        "• Arquitectura Local-First:\n  IndexedDB + Supabase Cloud Sync.\n\n"
        "• Marca & Posicionamiento:\n  'Think. Structure. Build.'"
    )
    scene.add_text(430, 500, res_text, font_size=9, font_family=1, color="#1E293B", frame_id=fid)

    # 4. PROPUESTA DE VALOR (VALUE PROPOSITION - HERO)
    scene.add_rect(770, 110, 380, 660, bg="#FFF5F2", stroke="#D93829", stroke_w=2.0, roundness_type=3, frame_id=fid)
    scene.add_rect(785, 125, 230, 26, bg="#D93829", stroke="#D93829", roundness_type=3, frame_id=fid)
    scene.add_text(795, 131, "4. PROPUESTA DE VALOR", font_size=10, font_family=2, color="#FFFFFF", frame_id=fid)
    
    # Subtítulo Hero
    scene.add_text(785, 165, "De la Información al Diagrama Conectado", font_size=11, font_family=2, color="#991B1B", frame_id=fid)
    scene.add_line(785, 185, 1130, 185, stroke="#D93829", stroke_w=1.0, frame_id=fid)
    
    vp_text = (
        "✦ Pensar Visualmente:\n  Idea ➔ Estructura ➔ Diagrama ➔ Tablero.\n\n"
        "✦ Más que Dibujo: Comprensión:\n  El motor entiende la semántica y elige\n  la composición ideal (20 patrones).\n\n"
        "✦ Información Conectada:\n  Visualiza historias completas\n  (Problema ➔ Causas ➔ Solución).\n\n"
        "✦ 100% Vectorial & Editable:\n  Total compatibilidad con Excalidraw.\n\n"
        "✦ Multidominio & Local-First:\n  Estudio, Ingeniería, Software, Negocios,\n  UX y Gestión con privacidad total.\n\n"
        "✦ Herramientas Integradas:\n  PDF, LaTeX, Mermaid, Study Mode."
    )
    scene.add_text(785, 195, vp_text, font_size=9, font_family=1, color="#450A0A", frame_id=fid)

    # 5. RELACIÓN CON CLIENTES (CUSTOMER RELATIONSHIPS)
    scene.add_rect(1165, 110, 340, 320, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_rect(1180, 125, 220, 24, bg="#7C3AED", stroke="#7C3AED", roundness_type=3, frame_id=fid)
    scene.add_text(1190, 131, "5. RELACIÓN CON CLIENTES", font_size=9, font_family=2, color="#FFFFFF", frame_id=fid)
    
    rel_text = (
        "• Experiencia Self-Service:\n  Entrar, elegir plantilla, generar y editar\n  sin curva de aprendizaje.\n\n"
        "• Asistencia Contextual:\n  Recomendación inteligente de plantillas.\n\n"
        "• IA como Copiloto Estructural:\n  Prompt ➔ Estructura ➔ Canvas editable.\n\n"
        "• Comunidad & Marketplace:\n  Plantillas compartidas por industria."
    )
    scene.add_text(1180, 165, rel_text, font_size=9, font_family=1, color="#1E293B", frame_id=fid)

    # 3. CANALES (CHANNELS)
    scene.add_rect(1165, 445, 340, 325, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_rect(1180, 460, 150, 24, bg="#2563EB", stroke="#2563EB", roundness_type=3, frame_id=fid)
    scene.add_text(1190, 466, "3. CANALES", font_size=9, font_family=2, color="#FFFFFF", frame_id=fid)
    
    chan_text = (
        "• Aplicación Web Sketion:\n  Punto central de interacción y Workspace.\n\n"
        "• Web Pública & Demostraciones:\n  Landing de conversión y presentación.\n\n"
        "• Biblioteca de Plantillas (SEO / Inbound):\n  Adquisición orgánica por búsquedas.\n\n"
        "• Sketion Docs & SDK:\n  Documentación y distribución a devs.\n\n"
        "• Sketion Engine API:\n  Canal B2B para aplicaciones terceras."
    )
    scene.add_text(1180, 500, chan_text, font_size=9, font_family=1, color="#1E293B", frame_id=fid)

    # 7. SEGMENTOS DE CLIENTES (CUSTOMER SEGMENTS)
    scene.add_rect(1520, 110, 340, 660, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_rect(1535, 125, 230, 24, bg="#0284C7", stroke="#0284C7", roundness_type=3, frame_id=fid)
    scene.add_text(1545, 131, "7. SEGMENTOS DE CLIENTES", font_size=9, font_family=2, color="#FFFFFF", frame_id=fid)
    
    seg_text = (
        "• Estudiantes Universitarios (Principal):\n  Ingeniería, diseño, negocios y ciencias.\n  Necesitan mapas, resúmenes y apuntes.\n\n"
        "• Ingenieros & Equipos Técnicos:\n  Software Engineers, Arquitectos Cloud,\n  DevOps, RAG & Agentes IA.\n\n"
        "• Equipos de Producto & Negocios:\n  Product Managers, Operaciones,\n  Estrategia, OKRs y Roadmaps.\n\n"
        "• Empresas & Universidades (B2B):\n  Consultoras, departamentos de I+D,\n  capacitación y licencias educativas."
    )
    scene.add_text(1535, 170, seg_text, font_size=9, font_family=1, color="#1E293B", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # FILA INFERIOR: COSTES E INGRESOS
    # ═════════════════════════════════════════════════════════════════════════

    # 8. ESTRUCTURA DE COSTES (COST STRUCTURE)
    scene.add_rect(60, 785, 895, 360, bg="#FEF2F2", stroke="#DC2626", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_rect(75, 800, 230, 24, bg="#DC2626", stroke="#DC2626", roundness_type=3, frame_id=fid)
    scene.add_text(85, 806, "8. ESTRUCTURA DE COSTES", font_size=9, font_family=2, color="#FFFFFF", frame_id=fid)
    
    cost_text = (
        "• Consumo de IA & Tokens: LLM inference (mitigado por arquitectura de Retrieval y prompts estructurados).\n"
        "• Infraestructura Cloud: Hosting web, Supabase DB, almacenamiento de boards y ancho de banda.\n"
        "• Desarrollo de Software: Mantenimiento del frontend React, Canvas Excalidraw, backend y algoritmos.\n"
        "• Curación & Benchmarking: Diseño continuo de plantillas, eliminación de duplicados y métricas VCS."
    )
    scene.add_text(75, 845, cost_text, font_size=9, font_family=1, color="#7F1D1D", frame_id=fid)

    # 9. FUENTES DE INGRESOS (REVENUE STREAMS)
    scene.add_rect(965, 785, 895, 360, bg="#F0FDF4", stroke="#16A34A", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_rect(980, 800, 230, 24, bg="#16A34A", stroke="#16A34A", roundness_type=3, frame_id=fid)
    scene.add_text(990, 806, "9. FUENTES DE INGRESOS", font_size=9, font_family=2, color="#FFFFFF", frame_id=fid)
    
    rev_text = (
        "• Modelo Freemium B2C:\n"
        "  - Free: Workspace básico, canvas, 62 plantillas oficiales y guardado local.\n"
        "  - Pro ($): Generación ilimitada con IA, plantillas premium, mayor almacenamiento y exportaciones avanzadas.\n\n"
        "• Planes B2B (Team & Enterprise):\n"
        "  - Team: Colaboración en tiempo real, workspaces compartidos, plantillas internas y control de roles.\n"
        "  - Enterprise: SSO, seguridad avanzada, soporte dedicado y despliegue privado.\n\n"
        "• Sketion Engine API (B2B SaaS / PaaS):\n"
        "  - Monetización del motor de composición visual como API para terceros (generación de SVG/Excalidraw)."
    )
    scene.add_text(980, 840, rev_text, font_size=9, font_family=1, color="#14532D", frame_id=fid)

    # Exportación
    output_dir = os.path.join(workspace_dir, "docs")
    os.makedirs(output_dir, exist_ok=True)

    excalidraw_file = os.path.join(output_dir, "sketion_business_model_canvas.excalidraw")
    scene.save(excalidraw_file)
    print(f"Saved Excalidraw: {excalidraw_file}")

    svg_file = os.path.join(output_dir, "sketion_business_model_canvas.svg")
    sketion.export(scene, svg_file, format="svg")
    print(f"Saved SVG: {svg_file}")

if __name__ == "__main__":
    build_sketion_bmc()
