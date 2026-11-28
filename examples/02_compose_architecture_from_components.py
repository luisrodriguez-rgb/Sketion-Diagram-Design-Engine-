"""
Ejemplo 2: Composición de Arquitectura a partir del Vocabulario de Componentes y Estilo
Muestra cómo Sketion combina:
[Pattern: Layered] + [Components: Actor, WAF, Gateway, Core Service, DB, Cache, Kafka] + [Style: SKETION_TECH]
"""

import os
import sys

workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, workspace_dir)

import sketion
from sketion import ExcalidrawScene, ThemeEngine, VisualStyleType, VisualDensity

def main():
    print("🚀 Componiendo arquitectura de E-Commerce a partir de componentes semánticos...\n")

    # 1. Obtener el estilo SKETION_TECH y la configuración de densidad
    palette = ThemeEngine.get_palette(VisualStyleType.TECH)
    density = ThemeEngine.get_density_config(VisualDensity.MEDIUM)

    scene = ExcalidrawScene()
    fid = scene.add_frame("E-Commerce High-Throughput Core (Composed Scene)", 40, 20, 1680, 950)

    # 2. Header
    scene.add_rect(60, 35, 1640, 55, bg="#0F172A", stroke="#0F172A", roundness_type=3, frame_id=fid)
    scene.add_text(85, 48, "GLOBAL E-COMMERCE & SETTLEMENT CORE — COMPOSED VIA SEMANTIC VOCABULARY", font_size=13, font_family=2, color="#38BDF8", frame_id=fid)
    scene.add_text(85, 68, "Patrón: Layered Architecture · Estilo: SKETION_TECH · Ruteo: Manhattan A* 90°", font_size=9, font_family=1, color="#CBD5E1", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # CAPA 1: CLIENTES & INGRESS (x=80..400)
    # ═════════════════════════════════════════════════════════════════════════
    scene.add_rect(80, 110, 360, 800, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_text(100, 130, "1. INGRESS & SEGURIDAD", font_size=12, font_family=2, color="#0F172A", frame_id=fid)

    # Componente: Client Actor (Mobile)
    scene.add_actor_node(100, 170, 320, 65, "Comprador Móvil (iOS/Android)", "Cliente Final", icon="mobile", frame_id=fid)
    
    # Componente: Client Actor (Web SPA)
    scene.add_actor_node(100, 260, 320, 65, "Portal Web (Next.js SPA)", "Comprador Web", icon="browser", frame_id=fid)

    # Componente: Security WAF Barrier
    scene.add_security_barrier(100, 380, 320, 110, "Cloudflare Edge WAF", ["DDoS Shield L7", "TLS 1.3 Strict", "Bot Mitigation"], badge="SECURITY", frame_id=fid)

    # Componente: API Gateway
    scene.add_quad_card(100, 530, 320, 110, "Kong API Gateway", "JWT Validation & Rate Limit", badge="GATEWAY", icon="gateway", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # CAPA 2: MICROSERVICIOS TRANSACCIONALES (x=480..860)
    # ═════════════════════════════════════════════════════════════════════════
    scene.add_rect(480, 110, 480, 800, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_text(500, 130, "2. DOMINIO DE SERVICIOS (CORE SAGA)", font_size=12, font_family=2, color="#0F172A", frame_id=fid)

    # Componente: Microservicio Auth
    scene.add_quad_card(500, 170, 440, 100, "Auth & Identity Service", "OAuth 2.0 / OIDC Token Issuer", badge="AUTH", icon="shield", frame_id=fid)

    # Componente: Hero Core Service (Checkout Saga)
    scene.add_quad_card(500, 300, 440, 130, "Checkout & Payment Saga Core", "Orquestación Transaccional ACID · SLA < 50ms", badge="HERO CORE", is_hero=True, icon="server", frame_id=fid)

    # Componente: Microservicio Catálogo
    scene.add_quad_card(500, 460, 440, 100, "Catalog & Inventory Service", "Lectura optimizada de productos", badge="CATALOG", icon="server", frame_id=fid)

    # Componente: Microservicio Notificaciones
    scene.add_quad_card(500, 590, 440, 100, "Notification & Webhooks", "Push / Email / SMS Asíncrono", badge="NOTIFICATION", icon="mobile", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # CAPA 3: PERSISTENCIA, STREAMING & CACHE (x=1000..1640)
    # ═════════════════════════════════════════════════════════════════════════
    scene.add_rect(1000, 110, 680, 800, bg="#F8FAFC", stroke="#CBD5E1", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_text(1020, 130, "3. PERSISTENCIA & EVENT MESH", font_size=12, font_family=2, color="#0F172A", frame_id=fid)

    # Componente: Redis Cache
    scene.add_database_cylinder(1020, 170, 310, 115, "Redis Cluster (Cache)", "Sessions & Rate Limiting < 2ms", badge="IN-MEMORY", bg="#EFF6FF", stroke="#2563EB", frame_id=fid)

    # Componente: PostgreSQL Aurora
    scene.add_database_cylinder(1350, 170, 310, 115, "PostgreSQL Aurora", "Sync Multi-AZ Master/Replica", badge="PRIMARY DB", is_hero=True, bg="#FFF5F2", stroke="#D93829", frame_id=fid)

    # Componente: Kafka Event Stream
    scene.add_streaming_pipe(1020, 340, 640, 100, "Kafka Distributed Event Mesh", ["orders.created", "payments.settled", "inventory.reserved"], badge="STREAMING", stroke="#4F46E5", bg="#EEF2FF", frame_id=fid)

    # Componente: Lakehouse Storage (S3 / Snowflake)
    scene.add_database_cylinder(1020, 490, 310, 115, "S3 Bronze/Silver Lake", "Raw Parquet & Audit Logs", badge="STORAGE", stroke="#0891B2", bg="#ECFEFF", frame_id=fid)
    scene.add_database_cylinder(1350, 490, 310, 115, "Snowflake Analytics", "Financial Ledger & BI Queries", badge="ANALYTICS", stroke="#0284C7", bg="#EFF6FF", frame_id=fid)

    # ═════════════════════════════════════════════════════════════════════════
    # CONEXIONES Y RUTEO MANHATTAN ORTOGONAL (CERO COLISIONES)
    # ═════════════════════════════════════════════════════════════════════════
    scene.add_arrow(420, 202, 450, 435, stroke="#0284C7", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(420, 292, 450, 435, stroke="#0284C7", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(260, 490, 260, 530, stroke="#0284C7", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(420, 585, 500, 365, stroke="#2563EB", stroke_w=2.0, frame_id=fid)
    scene.add_arrow(940, 365, 1020, 227, stroke="#2563EB", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(940, 365, 1350, 227, stroke="#D93829", stroke_w=2.0, frame_id=fid)
    scene.add_arrow(940, 365, 1020, 390, stroke="#4F46E5", stroke_w=2.0, frame_id=fid)

    # 3. Exportar resultado
    out_excalidraw = os.path.join(workspace_dir, "docs", "output_composed_architecture.excalidraw")
    out_svg = os.path.join(workspace_dir, "docs", "output_composed_architecture.svg")

    scene.save(out_excalidraw)
    sketion.export(scene, out_svg, format="svg")

    print(f"✅ Arquitectura compuesta exportada:")
    print(f"   • Excalidraw: {out_excalidraw}")
    print(f"   • SVG:        {out_svg}")

if __name__ == "__main__":
    main()
