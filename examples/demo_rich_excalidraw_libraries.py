"""
Demostración Maestra: Uso Integral de las Librerías Ricas de Excalidraw dentro del Motor Sketion
Combina en un solo lienzo cohesivo:
1. Librería de UI & Lo-Fi Wireframe (Form Controls, Buttons, Inputs, Tabs, Search)
2. Librería de Data Visualization (Bar Charts, Donut Charts, Gauges, KPI Cards)
3. Librería de Database & Cloud Infrastructure (Postgres Aurora, Redis, Kafka Stream)
4. Librería de Technology Logos & Brands (Kubernetes, Docker, Cloudflare, Stripe)
5. Librería de System Icons (155+ iconos vectoriales puros)
"""

import os
import sys

workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, workspace_dir)

import sketion
from sketion import ExcalidrawScene

def build_rich_libraries_showcase():
    scene = ExcalidrawScene()
    fid = scene.add_frame("Sketion — Catálogo de Librerías y Componentes Ricos Integrados", 40, 20, 1920, 1260)

    # ═════════════════════════════════════════════════════════════════════════
    # HEADER
    # ═════════════════════════════════════════════════════════════════════════
    scene.add_rect(60, 35, 1880, 55, bg="#0F172A", stroke="#0F172A", roundness_type=3, frame_id=fid)
    scene.add_text(85, 48, "SKETION ENGINE — INTEGRACIÓN NATIVA DE LIBRERÍAS VISUALES DE EXCALIDRAW", font_size=13, font_family=2, color="#38BDF8", frame_id=fid)
    scene.add_text(85, 68, "UI Wireframing · Data Visualization & Charts · Cloud & Database Infrastructure · Tech Brands & Logos · System Icons", font_size=9, font_family=1, color="#CBD5E1", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # PANEL 1: LIBRERÍA DE UI & WIREFRAMING / FORM CONTROLS (x=60, y=105, w=590, h=550)
    # ═════════════════════════════════════════════════════════════════════════
    scene.add_rect(60, 105, 590, 550, bg="#FFFFFF", stroke="#0284C7", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_rect(75, 120, 240, 24, bg="#0284C7", stroke="#0284C7", roundness_type=3, frame_id=fid)
    scene.add_text(85, 126, "1. UI CONTROLS & WIREFRAME", font_size=9, font_family=2, color="#FFFFFF", frame_id=fid)
    scene.add_text(75, 155, "Componentes nativos para prototipado y apps:", font_size=9, font_family=1, color="#64748B", frame_id=fid)

    # Search Input Bar con Icono
    scene.add_rect(75, 180, 560, 38, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.2, roundness_type=3, frame_id=fid)
    scene.add_icon("search", 90, 190, size=18, color="#64748B", frame_id=fid)
    scene.add_text(120, 192, "Buscar transacciones, clientes o eventos...", font_size=10, font_family=1, color="#94A3B8", frame_id=fid)

    # Tabs de Navegación
    tabs = [("En Vivo", True, 75, "#2563EB", "#EFF6FF"), ("Historial", False, 175, "#64748B", "#F1F5F9"), ("Alertas (3)", False, 280, "#D97706", "#FFFBEB")]
    for tlabel, tact, tx, tcol, tbg in tabs:
        scene.add_rect(tx, 235, 90, 28, bg=tbg, stroke=tcol if tact else "#CBD5E1", stroke_w=1.2 if tact else 1.0, roundness_type=3, frame_id=fid)
        scene.add_text(tx + 12, 242, tlabel, font_size=9, font_family=2 if tact else 1, color=tcol, frame_id=fid)

    # Form Controls (Checkboxes, Radios, Toggles)
    scene.add_rect(75, 280, 560, 150, bg="#F8FAFC", stroke="#E2E8F0", stroke_w=1.0, roundness_type=3, frame_id=fid)
    scene.add_text(90, 292, "FILTROS Y PREFERENCIAS:", font_size=9, font_family=2, color="#0F172A", frame_id=fid)

    # Checkbox 1 (Checked)
    scene.add_rect(90, 320, 18, 18, bg="#2563EB", stroke="#2563EB", stroke_w=1.0, roundness_type=3, frame_id=fid)
    scene.add_text(94, 321, "✓", font_size=10, font_family=2, color="#FFFFFF", frame_id=fid)
    scene.add_text(118, 322, "Solo transferencias internacionales (> $10.000)", font_size=9, font_family=1, color="#1E293B", frame_id=fid)

    # Checkbox 2 (Unchecked)
    scene.add_rect(90, 350, 18, 18, bg="#FFFFFF", stroke="#94A3B8", stroke_w=1.2, roundness_type=3, frame_id=fid)
    scene.add_text(118, 352, "Incluir transacciones rechazadas por antifraude", font_size=9, font_family=1, color="#475569", frame_id=fid)

    # Toggle Switch (Active)
    scene.add_rect(90, 385, 36, 18, bg="#10B981", stroke="#10B981", stroke_w=1.0, roundness_type=3, frame_id=fid)
    scene.add_ellipse(108, 386, 16, 16, bg="#FFFFFF", stroke="#10B981", stroke_w=1.0, frame_id=fid)
    scene.add_text(135, 387, "Notificaciones automáticas en tiempo real (Webhook)", font_size=9, font_family=2, color="#065F46", frame_id=fid)

    # Botones de Acción (Primary CTA & Secondary)
    scene.add_rect(75, 450, 260, 42, bg="#2563EB", stroke="#2563EB", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_text(115, 463, "[ Exportar Informe CSV ]", font_size=10, font_family=2, color="#FFFFFF", frame_id=fid)

    scene.add_rect(355, 450, 280, 42, bg="#FFFFFF", stroke="#CBD5E1", stroke_w=1.2, roundness_type=3, frame_id=fid)
    scene.add_text(410, 463, "Cancelar y Limpiar", font_size=10, font_family=1, color="#64748B", frame_id=fid)

    # Badge de status
    scene.add_rect(75, 510, 560, 30, bg="#EFF6FF", stroke="#93C5FD", stroke_w=1.0, roundness_type=3, frame_id=fid)
    scene.add_text(90, 518, "ℹ Estado: 1.420 transacciones procesadas hoy (0 errores)", font_size=8, font_family=1, color="#1E40AF", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # PANEL 2: LIBRERÍA DE DATA VIZ & CHARTS (x=670, y=105, w=610, h=550)
    # ═════════════════════════════════════════════════════════════════════════
    scene.add_rect(670, 105, 610, 550, bg="#FFFFFF", stroke="#16A34A", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_rect(685, 120, 240, 24, bg="#16A34A", stroke="#16A34A", roundness_type=3, frame_id=fid)
    scene.add_text(695, 126, "2. DATA VISUALIZATION & CHARTS", font_size=9, font_family=2, color="#FFFFFF", frame_id=fid)
    scene.add_text(685, 155, "Gráficos de barras, comparativas y KPIs ejecutivos:", font_size=9, font_family=1, color="#64748B", frame_id=fid)

    # 2 KPI Cards ejecutivos
    scene.add_rect(685, 180, 275, 80, bg="#F0FDF4", stroke="#86EFAC", stroke_w=1.2, roundness_type=3, frame_id=fid)
    scene.add_text(700, 192, "THROUGHPUT MÁXIMO", font_size=8, font_family=2, color="#166534", frame_id=fid)
    scene.add_text(700, 212, "48.200 req/s", font_size=15, font_family=2, color="#15803D", frame_id=fid)
    scene.add_text(700, 242, "▲ +14% vs semana anterior", font_size=8, font_family=1, color="#166534", frame_id=fid)

    scene.add_rect(980, 180, 285, 80, bg="#EFF6FF", stroke="#93C5FD", stroke_w=1.2, roundness_type=3, frame_id=fid)
    scene.add_text(995, 192, "DISPONIBILIDAD (SLA)", font_size=8, font_family=2, color="#1E40AF", frame_id=fid)
    scene.add_text(995, 212, "99.995 %", font_size=15, font_family=2, color="#2563EB", frame_id=fid)
    scene.add_text(995, 242, "Cero downtime en los últimos 90 días", font_size=8, font_family=1, color="#1E40AF", frame_id=fid)

    # Gráfico de Barras Comparativo (Throughput por Servicio)
    scene.add_rect(685, 275, 580, 255, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.2, roundness_type=3, frame_id=fid)
    scene.add_text(700, 290, "DISTRIBUCIÓN DE CARGA POR SERVICIO (REQ/S):", font_size=9, font_family=2, color="#0F172A", frame_id=fid)

    bars = [
        ("Auth Gateway", 450, 48000, "#2563EB"),
        ("Payment Saga", 380, 41000, "#D93829"),
        ("Catalog Query", 310, 33500, "#0891B2"),
        ("Fraud ML Engine", 240, 26000, "#7C3AED"),
        ("Notification Bus", 160, 17500, "#10B981")
    ]

    for b_idx, (b_name, b_w, b_val, b_col) in enumerate(bars):
        by = 320 + b_idx * 42
        scene.add_text(700, by, b_name, font_size=8, font_family=2, color="#334155", frame_id=fid)
        # Barra de fondo
        scene.add_rect(810, by - 2, 430, 18, bg="#E2E8F0", stroke="#E2E8F0", stroke_w=1.0, roundness_type=3, frame_id=fid)
        # Barra de progreso
        scene.add_rect(810, by - 2, b_w * 0.9, 18, bg=b_col, stroke=b_col, stroke_w=1.0, roundness_type=3, frame_id=fid)
        # Valor numérico
        scene.add_text(815 + int(b_w * 0.9) + 8, by, f"{b_val:,} r/s", font_size=8, font_family=1, color="#0F172A", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # PANEL 3: DATABASE & CLOUD INFRASTRUCTURE (x=1300, y=105, w=640, h=550)
    # ═════════════════════════════════════════════════════════════════════════
    scene.add_rect(1300, 105, 640, 550, bg="#FFFFFF", stroke="#D93829", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_rect(1315, 120, 260, 24, bg="#D93829", stroke="#D93829", roundness_type=3, frame_id=fid)
    scene.add_text(1325, 126, "3. DATABASE & INFRASTRUCTURE", font_size=9, font_family=2, color="#FFFFFF", frame_id=fid)
    scene.add_text(1315, 155, "Cilindros 3D, Colas de Streaming y Barreras WAF:", font_size=9, font_family=1, color="#64748B", frame_id=fid)

    # Cilindro Postgres Master/Replica
    scene.add_database_cylinder(1315, 180, 280, 110, "PostgreSQL Aurora", "Sync Multi-AZ Master (ACID)", badge="PRIMARY DB", is_hero=True, bg="#FFF5F2", stroke="#D93829", frame_id=fid)
    scene.add_database_cylinder(1620, 180, 305, 110, "PostgreSQL Replica", "Read-Only Replica (Region 2)", badge="READ REPLICA", bg="#EFF6FF", stroke="#2563EB", frame_id=fid)

    # Flecha de replicación
    scene.add_arrow(1595, 235, 1620, 235, stroke="#2563EB", stroke_w=1.5, dashed=True, frame_id=fid)

    # Kafka Streaming Pipe
    scene.add_streaming_pipe(1315, 310, 610, 95, "Kafka Distributed Event Mesh", ["orders.settled.v1", "inventory.reserved.v1", "fraud.alerts.v1"], badge="EVENT BUS", stroke="#4F46E5", bg="#EEF2FF", frame_id=fid)

    # Barrera Zero-Trust WAF
    scene.add_security_barrier(1315, 425, 610, 105, "Cloudflare Edge Security Barrier", ["DDoS Layer 7 Shield", "TLS 1.3 Strict Mode", "mTLS Service Mesh Gateway"], badge="PERÍMETRO ZERO-TRUST", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # PANEL INFERIOR: TECH LOGOS & BRAND REGISTRY (x=60, y=675, w=1880, h=540)
    # ═════════════════════════════════════════════════════════════════════════
    scene.add_rect(60, 675, 1880, 540, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_rect(80, 690, 260, 24, bg="#0F172A", stroke="#0F172A", roundness_type=3, frame_id=fid)
    scene.add_text(90, 696, "4. TECH LOGOS & BRAND REGISTRY (46+ MARCAS)", font_size=9, font_family=2, color="#38BDF8", frame_id=fid)
    scene.add_text(80, 725, "El motor reconoce automáticamente tecnologías y les asigna su color de marca oficial, icono y categoría:", font_size=9, font_family=1, color="#64748B", frame_id=fid)

    brands = [
        ("Kubernetes", "Container Orchestration", "K8S CLUSTER", "server", "#326CE5", "#EFF6FF", 80, 755),
        ("Docker", "Container Runtime Engine", "CONTAINER", "server", "#2496ED", "#EFF6FF", 450, 755),
        ("PostgreSQL", "Relational Database (SQL)", "SQL DATABASE", "database", "#4169E1", "#EFF6FF", 820, 755),
        ("Redis", "In-Memory Key-Value Store", "IN-MEMORY", "database", "#DC382D", "#FEF2F2", 1190, 755),
        ("Apache Kafka", "Distributed Event Streaming", "STREAMING", "server", "#231F20", "#F1F5F9", 1560, 755),

        ("AWS Cloud", "Amazon Web Services VPC", "CLOUD PROVIDER", "server", "#FF9900", "#FFFBEB", 80, 890),
        ("Google Cloud", "GCP BigQuery & Vertex AI", "DATA / ML", "server", "#4285F4", "#EFF6FF", 450, 890),
        ("Stripe", "Global Payment Gateway", "FINTECH", "gateway", "#635BFF", "#EEF2FF", 820, 890),
        ("Cloudflare", "Edge CDN, WAF & DNS", "EDGE SECURITY", "shield", "#F38020", "#FFF7ED", 1190, 890),
        ("Snowflake", "Data Cloud & Analytics", "DATA LAKEHOUSE", "database", "#29B5E8", "#ECFEFF", 1560, 890),

        ("Python 3.11", "Backend / AI Pipelines", "RUNTIME", "server", "#3776AB", "#EFF6FF", 80, 1025),
        ("React / Next.js", "Frontend SPA Framework", "WEB CLIENT", "browser", "#61DAFB", "#F0FDFA", 450, 1025),
        ("FastAPI", "High-Performance REST API", "MICROSERVICE", "server", "#059669", "#F0FDF4", 820, 1025),
        ("Supabase", "Auth, DB & Real-Time Sync", "BACKEND / AUTH", "database", "#3ECF8E", "#F0FDF4", 1190, 1025),
        ("OpenAI / Gemini", "LLM Semantic Orchestration", "AI FOUNDATION", "shield", "#7C3AED", "#F5F3FF", 1560, 1025)
    ]

    for bname, bdesc, bbadge, bicon, bstroke, bbg, bx, by in brands:
        scene.add_rect(bx, by, 350, 115, bg=bbg, stroke=bstroke, stroke_w=1.5, roundness_type=3, frame_id=fid)
        # Badge
        scene.add_rect(bx + 12, by + 12, len(bbadge) * 6.5 + 14, 20, bg="#FFFFFF", stroke=bstroke, stroke_w=1.0, roundness_type=3, frame_id=fid)
        scene.add_text(bx + 16, by + 14, bbadge, font_size=8, font_family=2, color=bstroke, frame_id=fid)
        scene.add_icon(bicon, bx + 315, by + 12, size=18, color=bstroke, frame_id=fid)
        # Nombre y descripción
        scene.add_text(bx + 12, by + 42, bname, font_size=12, font_family=2, color="#0F172A", frame_id=fid)
        scene.add_text(bx + 12, by + 68, bdesc, font_size=9, font_family=1, color="#475569", frame_id=fid)

    # Exportación
    out_excalidraw = os.path.join(workspace_dir, "docs", "demo_rich_libraries_showcase.excalidraw")
    out_svg = os.path.join(workspace_dir, "docs", "demo_rich_libraries_showcase.svg")

    scene.save(out_excalidraw)
    sketion.export(scene, out_svg, format="svg")

    print(f"✅ Catálogo de Librerías Ricas exportado:")
    print(f"   • Excalidraw: {out_excalidraw}")
    print(f"   • SVG:        {out_svg}")

if __name__ == "__main__":
    build_rich_libraries_showcase()
