"""
Test Benchmark: 4 Gramáticas Visuales Radicalmente Diferentes para el Mismo Sistema
Genera 4 archivos (.svg y .excalidraw) independientes sin cambiar el contenido:
- Version A: Cards / Dashboard (La versión con badges y fondos pastel)
- Version B: Neutral (Monocromático sobrio, 95% escala de grises, 1 acento azul, 0 badges)
- Version C: Technical Diagrammatic (Límites de VPC/Zonas, nodos [ SERVICE ], [ DB ], conectores ortogonales de red)
- Version D: Editorial Blueprint (Lámina técnica, alto espacio en blanco, líneas finas, tipografía refinada)
"""

import os
import sys

workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, workspace_dir)

import sketion
from sketion import ExcalidrawScene, ThemeEngine, VisualStyleType

def generate_version_a_cards():
    """Versión A: Cards / Dashboard (Estilo anterior con badges y pasteles)"""
    scene = ExcalidrawScene()
    fid = scene.add_frame("Versión A — Cards & Badges (Dashboard Style)", 40, 20, 1600, 850)
    
    scene.add_rect(60, 35, 1560, 50, bg="#0F172A", stroke="#0F172A", roundness_type=3, frame_id=fid)
    scene.add_text(80, 50, "VERSIÓN A — FORMATO CARDS & BADGES (ESTILO DASHBOARD SAAS)", font_size=12, font_family=2, color="#38BDF8", frame_id=fid)
    
    # 3 Paneles contenedores
    scene.add_rect(60, 100, 480, 720, bg="#F8FAFC", stroke="#0284C7", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_text(80, 120, "1. INGRESS & EDGE", font_size=11, font_family=2, color="#0284C7", frame_id=fid)
    scene.add_quad_card(80, 160, 440, 100, "Mobile & Web Clients", "Tráfico HTTPS / REST", badge="CLIENTS", icon="mobile", frame_id=fid)
    scene.add_security_barrier(80, 290, 440, 110, "Cloudflare Edge WAF", ["DDoS Layer 7", "TLS 1.3 Strict"], badge="SECURITY", frame_id=fid)
    scene.add_quad_card(80, 430, 440, 100, "Kong API Gateway", "JWT Auth & Rate Limiting", badge="GATEWAY", icon="gateway", frame_id=fid)
    
    scene.add_rect(570, 100, 480, 720, bg="#F8FAFC", stroke="#D93829", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_text(590, 120, "2. CORE SERVICES", font_size=11, font_family=2, color="#D93829", frame_id=fid)
    scene.add_quad_card(590, 160, 440, 110, "Auth & Identity Service", "Token Verification & RBAC", badge="AUTH", icon="shield", frame_id=fid)
    scene.add_quad_card(590, 300, 440, 130, "Payment Saga Orchestrator", "ACID Workflow & Rollback", badge="HERO CORE", is_hero=True, icon="server", frame_id=fid)
    scene.add_quad_card(590, 460, 440, 100, "Catalog & Inventory", "Stock Reservation Engine", badge="CATALOG", icon="server", frame_id=fid)
    
    scene.add_rect(1080, 100, 540, 720, bg="#F8FAFC", stroke="#16A34A", stroke_w=1.5, roundness_type=3, frame_id=fid)
    scene.add_text(1100, 120, "3. PERSISTENCE & STREAM", font_size=11, font_family=2, color="#16A34A", frame_id=fid)
    scene.add_database_cylinder(1100, 160, 500, 110, "PostgreSQL Aurora Multi-AZ", "Sync Primary & Read Replica", badge="PRIMARY DB", is_hero=True, bg="#FFF5F2", stroke="#D93829", frame_id=fid)
    scene.add_database_cylinder(1100, 300, 500, 105, "Redis Cluster (Cache)", "Sub-millisecond Session Store", badge="CACHE", bg="#EFF6FF", stroke="#2563EB", frame_id=fid)
    scene.add_streaming_pipe(1100, 435, 500, 95, "Kafka Distributed Event Mesh", ["orders.settled", "inventory.reserved"], badge="STREAMING", stroke="#4F46E5", bg="#EEF2FF", frame_id=fid)

    # Conectores
    scene.add_arrow(520, 480, 590, 365, stroke="#D93829", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(1030, 365, 1100, 215, stroke="#D93829", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(1030, 365, 1100, 350, stroke="#2563EB", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(1030, 365, 1100, 480, stroke="#4F46E5", stroke_w=1.5, frame_id=fid)

    out_svg = os.path.join(workspace_dir, "docs", "variant_A_cards.svg")
    out_exc = os.path.join(workspace_dir, "docs", "variant_A_cards.excalidraw")
    scene.save(out_exc)
    sketion.export(scene, out_svg, format="svg")
    print("✅ Variante A (Cards) generada.")

def generate_version_b_neutral():
    """Versión B: Neutral (Monocromático, 95% escala de grises, 1 acento azul, 0 badges, 0 pasteles)"""
    scene = ExcalidrawScene()
    fid = scene.add_frame("Versión B — Neutral (Sobrio, Monocromático, 1 Acento)", 40, 20, 1600, 850)
    
    # Encabezado sobrio
    scene.add_text(60, 45, "SETTLEMENT SYSTEM ARCHITECTURE", font_size=14, font_family=2, color="#0F172A", frame_id=fid)
    scene.add_text(60, 70, "Neutral Specification · High-Contrast Grayscale · Single Blue Accent", font_size=9, font_family=1, color="#64748B", frame_id=fid)
    scene.add_line(60, 95, 1560, 95, stroke="#0F172A", stroke_w=1.5, frame_id=fid)

    # Capa 1: Ingress (x=80, y=140)
    scene.add_text(80, 120, "INGRESS / BOUNDARY", font_size=9, font_family=2, color="#64748B", frame_id=fid)
    scene.add_compact_node(80, 150, 320, 75, "Clients (Mobile / Web SPA)", "HTTPS · TLS 1.3 Direct", stroke="#334155", frame_id=fid)
    scene.add_compact_node(80, 260, 320, 75, "Cloudflare Edge WAF", "DDoS L7 & Rate Limiting", stroke="#334155", frame_id=fid)
    scene.add_compact_node(80, 370, 320, 75, "Kong API Gateway", "mTLS Ingress & Route Matcher", stroke="#334155", frame_id=fid)

    # Capa 2: Core Domain (x=500, y=140)
    scene.add_text(500, 120, "DOMAIN SERVICES", font_size=9, font_family=2, color="#64748B", frame_id=fid)
    scene.add_compact_node(500, 150, 420, 75, "Auth & Identity Service", "JWT Token Verification", stroke="#334155", frame_id=fid)
    # Hero Node (Único acento azul del diagrama)
    scene.add_compact_node(500, 260, 420, 95, "Payment Saga Orchestrator", "ACID Distributed Transaction · Target SLA < 50ms", stroke="#2563EB", bg="#FFFFFF", frame_id=fid)
    scene.add_compact_node(500, 390, 420, 75, "Catalog & Inventory Service", "Event-driven stock allocation", stroke="#334155", frame_id=fid)

    # Capa 3: Persistence (x=1020, y=140)
    scene.add_text(1020, 120, "DATA & MESSAGING", font_size=9, font_family=2, color="#64748B", frame_id=fid)
    scene.add_compact_node(1020, 150, 480, 80, "PostgreSQL Aurora (Multi-AZ)", "Transactional persistence · Sync replicas", stroke="#334155", frame_id=fid)
    scene.add_compact_node(1020, 260, 480, 80, "Redis Cluster (In-Memory)", "Distributed Session & Cache", stroke="#334155", frame_id=fid)
    scene.add_compact_node(1020, 370, 480, 80, "Apache Kafka (Event Mesh)", "Topics: orders.settled, inventory.reserved", stroke="#334155", frame_id=fid)

    # Conectores Ortogonales Sobrios
    scene.add_arrow(400, 407, 500, 307, stroke="#334155", stroke_w=1.2, frame_id=fid)
    scene.add_arrow(920, 307, 1020, 190, stroke="#2563EB", stroke_w=1.5, frame_id=fid)
    scene.add_arrow(920, 307, 1020, 300, stroke="#334155", stroke_w=1.2, frame_id=fid)
    scene.add_arrow(920, 307, 1020, 410, stroke="#334155", stroke_w=1.2, frame_id=fid)

    out_svg = os.path.join(workspace_dir, "docs", "variant_B_neutral.svg")
    out_exc = os.path.join(workspace_dir, "docs", "variant_B_neutral.excalidraw")
    scene.save(out_exc)
    sketion.export(scene, out_svg, format="svg")
    print("✅ Variante B (Neutral) generada.")

def generate_version_c_technical_diagrammatic():
    """Versión C: Technical Diagrammatic (Límites de VPC/Zonas, Nodos [ SERVICE ], Conectores de Red)"""
    scene = ExcalidrawScene()
    fid = scene.add_frame("Versión C — Technical Diagrammatic (System Architecture)", 40, 20, 1680, 920)

    # Cabecera Técnica
    scene.add_text(60, 40, "SYSTEM ARCHITECTURE SPECIFICATION :: LEVEL-2 COMPONENT TOPOLOGY", font_size=11, font_family=3, color="#0F172A", frame_id=fid)
    scene.add_text(60, 60, "Security Zone: PCI-DSS Compliant VPC · Routing: Dedicated Private Subnets", font_size=8, font_family=3, color="#64748B", frame_id=fid)

    # Límites de Sistema (VPC Boundaries)
    scene.add_system_boundary(60, 95, 360, 780, "ZONE 01 :: DMZ & EDGE INGRESS", stroke="#94A3B8", frame_id=fid)
    scene.add_system_boundary(460, 95, 520, 780, "ZONE 02 :: PRIVATE APP SUBNET (EKS CLUSTER)", stroke="#94A3B8", frame_id=fid)
    scene.add_system_boundary(1020, 95, 600, 780, "ZONE 03 :: SECURE DATA TIER (ISOLATED)", stroke="#94A3B8", frame_id=fid)

    # Nodos Técnicos Zona 1
    scene.add_technical_node(85, 140, 310, 80, "Mobile & Web SPA", "Origin: Public Internet", node_type="CLIENT", stroke="#0F172A", frame_id=fid)
    scene.add_technical_node(85, 270, 310, 80, "Cloudflare Edge WAF", "Port 443 -> SSL Termination", node_type="FIREWALL", stroke="#0F172A", frame_id=fid)
    scene.add_technical_node(85, 400, 310, 80, "Kong Ingress Controller", "Upstream: Cluster IP", node_type="GATEWAY", stroke="#0F172A", frame_id=fid)

    # Nodos Técnicos Zona 2
    scene.add_technical_node(490, 140, 460, 80, "Auth Service (OIDC)", "Token Validation & Grants", node_type="MICROSERVICE", stroke="#0F172A", frame_id=fid)
    scene.add_technical_node(490, 270, 460, 95, "Payment Saga Orchestrator", "ACID Orchestration · Latency < 45ms", node_type="CORE SAGA", is_hero=True, stroke="#2563EB", frame_id=fid)
    scene.add_technical_node(490, 410, 460, 80, "Inventory Service", "gRPC Internal Endpoint", node_type="MICROSERVICE", stroke="#0F172A", frame_id=fid)

    # Nodos Técnicos Zona 3
    scene.add_technical_node(1050, 140, 540, 85, "PostgreSQL Aurora Multi-AZ", "Engine 15.3 · Multi-AZ Sync Master", node_type="RELATIONAL DB", is_hero=True, stroke="#0F172A", frame_id=fid)
    scene.add_technical_node(1050, 270, 540, 85, "Redis Enterprise Cluster", "Port 6379 · Cache & Fast Lock", node_type="IN-MEMORY DB", stroke="#0F172A", frame_id=fid)
    scene.add_technical_node(1050, 400, 540, 85, "Apache Kafka Event Bus", "Replication Factor 3 · 12 Partitions", node_type="EVENT STREAM", stroke="#0F172A", frame_id=fid)

    # Conectores Ortogonales con Protocolo y Puerto
    scene.add_arrow(395, 440, 490, 317, stroke="#0F172A", stroke_w=1.2, frame_id=fid)
    scene.add_text(405, 365, "mTLS :443", font_size=8, font_family=3, color="#64748B", frame_id=fid)

    scene.add_arrow(950, 317, 1050, 182, stroke="#2563EB", stroke_w=1.5, frame_id=fid)
    scene.add_text(960, 235, "TCP :5432", font_size=8, font_family=3, color="#2563EB", frame_id=fid)

    scene.add_arrow(950, 317, 1050, 312, stroke="#0F172A", stroke_w=1.2, frame_id=fid)
    scene.add_text(960, 298, "TCP :6379", font_size=8, font_family=3, color="#64748B", frame_id=fid)

    scene.add_arrow(950, 317, 1050, 442, stroke="#0F172A", stroke_w=1.2, frame_id=fid)
    scene.add_text(960, 375, "TCP :9092", font_size=8, font_family=3, color="#64748B", frame_id=fid)

    out_svg = os.path.join(workspace_dir, "docs", "variant_C_technical.svg")
    out_exc = os.path.join(workspace_dir, "docs", "variant_C_technical.excalidraw")
    scene.save(out_exc)
    sketion.export(scene, out_svg, format="svg")
    print("✅ Variante C (Technical Diagrammatic) generada.")

def generate_version_d_editorial():
    """Versión D: Editorial Blueprint (Lámina Técnica, Alto Espacio en Blanco, Líneas Finas, 0 Contenedores Innecesarios)"""
    scene = ExcalidrawScene()
    fid = scene.add_frame("Versión D — Editorial Engineering Sheet", 40, 20, 1680, 850)

    # Título Editorial
    scene.add_text(70, 50, "Settlement & Ledger Engine", font_size=20, font_family=2, color="#0F172A", frame_id=fid)
    scene.add_text(70, 80, "SYSTEM DESIGN SPECIFICATION — DISTRIBUTED SAGA & EVENT-DRIVEN CONSISTENCY", font_size=8, font_family=2, color="#64748B", frame_id=fid)
    scene.add_line(70, 105, 1600, 105, stroke="#0F172A", stroke_w=1.0, frame_id=fid)

    # 3 Columnas sin cajas contenedoras pesadas (Puro espacio en blanco y tipografía)
    # Col 1: Ingress
    scene.add_text(90, 140, "01 / INGRESS", font_size=10, font_family=2, color="#0F172A", frame_id=fid)
    scene.add_line(90, 160, 380, 160, stroke="#E2E8F0", stroke_w=1.0, frame_id=fid)
    
    scene.add_text(90, 185, "Clients & Devices", font_size=12, font_family=2, color="#0F172A", frame_id=fid)
    scene.add_text(90, 205, "Native iOS/Android + React SPA via TLS 1.3", font_size=9, font_family=1, color="#64748B", frame_id=fid)

    scene.add_text(90, 275, "Edge WAF & DDoS Shield", font_size=12, font_family=2, color="#0F172A", frame_id=fid)
    scene.add_text(90, 295, "Global Anycast · Cloudflare Security Mesh", font_size=9, font_family=1, color="#64748B", frame_id=fid)

    scene.add_text(90, 365, "API Gateway (Kong)", font_size=12, font_family=2, color="#0F172A", frame_id=fid)
    scene.add_text(90, 385, "Ingress routing, rate limiting & JWT verification", font_size=9, font_family=1, color="#64748B", frame_id=fid)

    # Col 2: Core Processing
    scene.add_text(520, 140, "02 / PROCESSING CORE", font_size=10, font_family=2, color="#0F172A", frame_id=fid)
    scene.add_line(520, 160, 940, 160, stroke="#E2E8F0", stroke_w=1.0, frame_id=fid)

    scene.add_text(520, 185, "Identity & Access (OAuth)", font_size=12, font_family=2, color="#0F172A", frame_id=fid)
    scene.add_text(520, 205, "Stateless token verification & role enforcement", font_size=9, font_family=1, color="#64748B", frame_id=fid)

    # Hero element destacado con línea lateral fina
    scene.add_line(510, 265, 510, 345, stroke="#D93829", stroke_w=2.5, frame_id=fid)
    scene.add_text(520, 275, "Payment Saga Orchestrator", font_size=14, font_family=2, color="#D93829", frame_id=fid)
    scene.add_text(520, 300, "High-throughput 2-phase transactional settlement.\nTarget SLA < 45ms at 50,000 rps.", font_size=9, font_family=1, color="#334155", frame_id=fid)

    scene.add_text(520, 365, "Catalog & Stock Reservation", font_size=12, font_family=2, color="#0F172A", frame_id=fid)
    scene.add_text(520, 385, "Optimistic locking and distributed inventory sync", font_size=9, font_family=1, color="#64748B", frame_id=fid)

    # Col 3: Storage
    scene.add_text(1080, 140, "03 / PERSISTENCE & FABRIC", font_size=10, font_family=2, color="#0F172A", frame_id=fid)
    scene.add_line(1080, 160, 1560, 160, stroke="#E2E8F0", stroke_w=1.0, frame_id=fid)

    scene.add_text(1080, 185, "PostgreSQL Aurora (Multi-AZ)", font_size=12, font_family=2, color="#0F172A", frame_id=fid)
    scene.add_text(1080, 205, "Primary transactional ACID ledger with zero data loss", font_size=9, font_family=1, color="#64748B", frame_id=fid)

    scene.add_text(1080, 275, "Redis Enterprise Cache", font_size=12, font_family=2, color="#0F172A", frame_id=fid)
    scene.add_text(1080, 295, "In-memory session state & low-latency idempotency keys", font_size=9, font_family=1, color="#64748B", frame_id=fid)

    scene.add_text(1080, 365, "Apache Kafka Event Bus", font_size=12, font_family=2, color="#0F172A", frame_id=fid)
    scene.add_text(1080, 385, "Distributed log for orders.settled and billing webhooks", font_size=9, font_family=1, color="#64748B", frame_id=fid)

    # Conectores sutiles y elegantes
    scene.add_arrow(380, 385, 510, 305, stroke="#64748B", stroke_w=1.0, frame_id=fid)
    scene.add_arrow(940, 305, 1080, 205, stroke="#D93829", stroke_w=1.2, frame_id=fid)
    scene.add_arrow(940, 305, 1080, 295, stroke="#64748B", stroke_w=1.0, frame_id=fid)
    scene.add_arrow(940, 305, 1080, 385, stroke="#64748B", stroke_w=1.0, frame_id=fid)

    # Footer
    scene.add_line(70, 720, 1600, 720, stroke="#E2E8F0", stroke_w=1.0, frame_id=fid)
    scene.add_text(70, 740, "SKETION EDITORIAL COMPOSITION ENGINE · PURE TYPOGRAPHY & STRUCTURAL BALANCE · 0 DASHBOARD CARDS", font_size=8, font_family=3, color="#94A3B8", frame_id=fid)

    out_svg = os.path.join(workspace_dir, "docs", "variant_D_editorial.svg")
    out_exc = os.path.join(workspace_dir, "docs", "variant_D_editorial.excalidraw")
    scene.save(out_exc)
    sketion.export(scene, out_svg, format="svg")
    print("✅ Variante D (Editorial) generada.")

def main():
    print("🔬 Ejecutando Benchmark de 4 Gramáticas Visuales para el mismo contenido:\n")
    generate_version_a_cards()
    generate_version_b_neutral()
    generate_version_c_technical_diagrammatic()
    generate_version_d_editorial()
    print("\n🎉 Todas las variantes generadas exitosamente en docs/")

if __name__ == "__main__":
    main()
