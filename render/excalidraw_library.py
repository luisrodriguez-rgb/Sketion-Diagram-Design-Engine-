"""
Sketion Excalidraw Library (.excalidrawlib) Manager (v11.0 GA)
Permite:
1. Importar y parsear archivos .excalidrawlib públicos u oficiales.
2. Enriquecer los LibraryItems con semántica, roles, dominio y patrones compatibles.
3. Exportar el vocabulario canónico de Sketion como una librería .excalidrawlib nativa para Excalidraw Web / Desktop.
"""

import json
import time
import os
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass, field, asdict

from render.excalidraw_builder import ExcalidrawScene, rid
from visual_intelligence.semantic_shapes import SemanticShapeType


@dataclass
class ExcalidrawLibraryItem:
    """Representa un ítem nativo de librería Excalidraw."""
    id: str
    name: str
    elements: List[Dict[str, Any]]
    status: str = "published"
    created: int = field(default_factory=lambda: int(time.time() * 1000))
    metadata: Dict[str, Any] = field(default_factory=dict)


class ExcalidrawLibraryManager:
    """Manejador integral de librerías .excalidrawlib."""

    @classmethod
    def load_library(cls, file_path: str) -> List[ExcalidrawLibraryItem]:
        """Carga y parsea un archivo .excalidrawlib (soporta v1 y v2)."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"No se encontró el archivo de librería: {file_path}")

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        items: List[ExcalidrawLibraryItem] = []

        # Formato v2 (Oficial actual)
        if isinstance(data, dict) and "libraryItems" in data:
            for it in data["libraryItems"]:
                item_id = it.get("id", rid())
                name = it.get("name", "Component")
                elements = it.get("elements", [])
                status = it.get("status", "published")
                created = it.get("created", int(time.time() * 1000))
                metadata = it.get("metadata", {})
                items.append(ExcalidrawLibraryItem(id=item_id, name=name, elements=elements, status=status, created=created, metadata=metadata))

        # Formato v1 (Legacy array de arrays de elementos)
        elif isinstance(data, dict) and "library" in data:
            for idx, elem_group in enumerate(data["library"]):
                if isinstance(elem_group, list):
                    items.append(ExcalidrawLibraryItem(id=rid(), name=f"Component {idx+1}", elements=elem_group))

        elif isinstance(data, list):
            for idx, elem_group in enumerate(data):
                if isinstance(elem_group, list):
                    items.append(ExcalidrawLibraryItem(id=rid(), name=f"Component {idx+1}", elements=elem_group))

        return items

    @classmethod
    def export_library(cls,
                       items: List[Union[ExcalidrawLibraryItem, Dict[str, Any]]],
                       output_path: str,
                       name: str = "Sketion Component Library"):
        """Exporta una lista de items a formato estándar .excalidrawlib (v2)."""
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

        library_items_json = []
        for it in items:
            if isinstance(it, ExcalidrawLibraryItem):
                library_items_json.append({
                    "id": it.id,
                    "status": it.status,
                    "name": it.name,
                    "created": it.created,
                    "elements": it.elements,
                    "metadata": it.metadata
                })
            elif isinstance(it, dict):
                library_items_json.append({
                    "id": it.get("id", rid()),
                    "status": it.get("status", "published"),
                    "name": it.get("name", "Component"),
                    "created": it.get("created", int(time.time() * 1000)),
                    "elements": it.get("elements", []),
                    "metadata": it.get("metadata", {})
                })

        payload = {
            "type": "excalidrawlib",
            "version": 2,
            "source": "https://github.com/luisrodriguez-rgb/Sketion-Diagram-Design-Engine-",
            "name": name,
            "libraryItems": library_items_json
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

        print(f"Librería Excalidraw exportada exitosamente: {output_path} ({len(library_items_json)} componentes)")

    @classmethod
    def build_sketion_canonical_library(cls, output_path: str) -> str:
        """
        Genera la librería oficial Sketion con todos los componentes semánticos
        nativos renderizados con diseño editorial puro y 0 emojis.
        """
        items: List[ExcalidrawLibraryItem] = []

        # 1. Base de Datos Relacional (PostgreSQL)
        sc = ExcalidrawScene()
        sc.add_database_cylinder(0, 0, 220, 110, "PostgreSQL Aurora", "Sync Multi-AZ ACID", badge="DATABASE", stroke="#2563EB", bg="#EFF6FF")
        items.append(ExcalidrawLibraryItem(
            id="sketion_comp_postgres",
            name="Database (PostgreSQL Aurora)",
            elements=sc.elements,
            metadata={"domain": ["software", "database"], "roles": ["storage", "persistence"], "shape": "DATABASE_CYLINDER"}
        ))

        # 2. Redis In-Memory Cache
        sc2 = ExcalidrawScene()
        sc2.add_database_cylinder(0, 0, 200, 100, "Redis Cluster", "Sub-millisecond Cache", badge="CACHE", stroke="#DC2626", bg="#FEF2F2")
        items.append(ExcalidrawLibraryItem(
            id="sketion_comp_redis",
            name="Cache (Redis Cluster)",
            elements=sc2.elements,
            metadata={"domain": ["software", "cache"], "roles": ["cache", "session"], "shape": "DATABASE_CYLINDER"}
        ))

        # 3. Tubería de Streaming (Kafka)
        sc3 = ExcalidrawScene()
        sc3.add_streaming_pipe(0, 0, 280, 85, "Kafka Event Bus", ["orders.v1", "payments.v1"], badge="STREAMING", stroke="#4F46E5", bg="#EEF2FF")
        items.append(ExcalidrawLibraryItem(
            id="sketion_comp_kafka",
            name="Event Bus (Apache Kafka)",
            elements=sc3.elements,
            metadata={"domain": ["software", "messaging"], "roles": ["event_bus", "queue"], "shape": "STREAMING_PIPE"}
        ))

        # 4. Barrera de Seguridad Zero-Trust / WAF
        sc4 = ExcalidrawScene()
        sc4.add_security_barrier(0, 0, 260, 95, "Cloudflare Edge WAF", ["DDoS L7 Shield", "TLS 1.3 Strict", "Rate Limiter"], badge="SECURITY")
        items.append(ExcalidrawLibraryItem(
            id="sketion_comp_waf",
            name="Security Barrier (WAF / Firewall)",
            elements=sc4.elements,
            metadata={"domain": ["software", "security"], "roles": ["waf", "firewall", "ingress"], "shape": "SECURITY_BARRIER"}
        ))

        # 5. Actor / Cliente Móvil
        sc5 = ExcalidrawScene()
        sc5.add_actor_node(0, 0, 220, 60, "Cliente Móvil (iOS/Android)", "Actor Externo", icon="mobile")
        items.append(ExcalidrawLibraryItem(
            id="sketion_comp_actor_mobile",
            name="Actor (Mobile App)",
            elements=sc5.elements,
            metadata={"domain": ["software", "ux"], "roles": ["actor", "client"], "shape": "ACTOR_PILL"}
        ))

        # 6. Hero Core Service (Payment Saga)
        sc6 = ExcalidrawScene()
        sc6.add_quad_card(0, 0, 260, 110, "Payment Saga Orchestrator", "Transaccional ACID <50ms", badge="HERO CORE", is_hero=True, icon="server")
        items.append(ExcalidrawLibraryItem(
            id="sketion_comp_hero_service",
            name="Hero Service (Orchestrator)",
            elements=sc6.elements,
            metadata={"domain": ["software", "core"], "roles": ["orchestrator", "hero"], "shape": "HERO_CARD"}
        ))

        # 7. Estación de Trabajo Industrial (Lean)
        sc7 = ExcalidrawScene()
        sc7.add_quad_card(0, 0, 230, 105, "3. Ensamblaje Final", "Cap: 1.700 u/sem · Ciclo 8.4m", badge="CUELLO BOTELLA", is_hero=True, icon="server")
        items.append(ExcalidrawLibraryItem(
            id="sketion_comp_lean_station",
            name="Lean Station (Estación de Proceso)",
            elements=sc7.elements,
            metadata={"domain": ["process", "lean"], "roles": ["station", "bottleneck"], "shape": "STANDARD_CARD"}
        ))

        # 8. Buffer de Inventario WIP
        sc8 = ExcalidrawScene()
        sc8.add_rect(0, 0, 130, 70, bg="#FEE2E2", stroke="#DC2626", stroke_w=1.5, roundness_type=3)
        sc8.add_text(12, 12, "[WIP 1]", font_size=11, font_family=2, color="#991B1B")
        sc8.add_text(12, 38, "1.600 u acum.", font_size=10, font_family=1, color="#7F1D1D")
        items.append(ExcalidrawLibraryItem(
            id="sketion_comp_wip_buffer",
            name="WIP Buffer (Inventario en Proceso)",
            elements=sc8.elements,
            metadata={"domain": ["process", "lean"], "roles": ["inventory", "waste"], "shape": "METRIC_CARD"}
        ))

        # Exportar
        cls.export_library(items, output_path, name="Sketion Official Component Library v11.0")
        return output_path

    @classmethod
    def build_domain_libraries(cls, output_dir: str) -> Dict[str, str]:
        """
        Genera 3 librerías oficiales `.excalidrawlib` v2 por dominio usando las formas
        polimórficas v12.0 y logos vectoriales embebidos.
        """
        os.makedirs(output_dir, exist_ok=True)
        generated: Dict[str, str] = {}

        def _make_item(item_id: str, name: str, domain: List[str], shape_tag: str, build_fn) -> ExcalidrawLibraryItem:
            sc = ExcalidrawScene()
            build_fn(sc)
            return ExcalidrawLibraryItem(
                id=item_id,
                name=name,
                elements=sc.elements,
                metadata={"domain": domain, "shape": shape_tag},
            )

        # 1. Pack Cloud & IA
        cloud_items = [
            _make_item("cloud_edge", "Cloud Edge (Cloudflare)", ["cloud", "security"], "CLOUD_EXTERNAL",
                       lambda s: s.add_cloud_node(0, 0, 240, 128, "Cloudflare Edge", "CDN & Zero-Trust", icon="brand:cloudflare")),
            _make_item("ai_agent_hex", "AI Agent Microservice (OpenAI)", ["ai", "microservice"], "HEXAGON_SERVICE",
                       lambda s: s.add_hexagon_node(0, 0, 240, 114, "OpenAI Agent Worker", "Tool Routing LLM", badge="AI AGENT", icon="brand:openai", is_hero=True)),
            _make_item("api_hex", "FastAPI Microservice", ["backend", "api"], "HEXAGON_SERVICE",
                       lambda s: s.add_hexagon_node(0, 0, 230, 110, "FastAPI Service", "Async Endpoints", badge="SERVICE", icon="brand:fastapi")),
            _make_item("pg_db", "PostgreSQL ACID Cylinder", ["database"], "DATABASE_CYLINDER",
                       lambda s: s.add_database_cylinder(0, 0, 230, 110, "PostgreSQL 16", "ACID + pgvector", badge="DATABASE", icon="brand:postgresql")),
            _make_item("kafka_pipe", "Kafka Event Stream", ["streaming"], "STREAMING_PIPE",
                       lambda s: s.add_streaming_pipe(0, 0, 260, 100, "Apache Kafka", ["events.v1", "audit.v1"], icon="brand:kafka")),
            _make_item("sdk_folder", "Core SDK Monorepo", ["code", "package"], "FOLDER_PACKAGE",
                       lambda s: s.add_folder_node(0, 0, 230, 110, "sketion-core", "Packages & Adapters", badge="PACKAGE", icon="brand:python")),
        ]
        p_cloud = os.path.join(output_dir, "sketion_cloud_ai.excalidrawlib")
        cls.export_library(cloud_items, p_cloud, name="Sketion Cloud & AI Pack v12.0")
        generated["cloud_ai"] = p_cloud

        # 2. Pack Fintech & Seguridad
        fintech_items = [
            _make_item("waf_gate", "Security Barrier WAF", ["fintech", "security"], "SECURITY_BARRIER",
                       lambda s: s.add_security_barrier(0, 0, 250, 110, "Cloudflare WAF", ["mTLS 1.3", "Rate Limit", "DDoS L7"], icon="brand:cloudflare")),
            _make_item("stripe_hex", "Payment Processor (Stripe)", ["fintech", "payments"], "HEXAGON_SERVICE",
                       lambda s: s.add_hexagon_node(0, 0, 240, 114, "Stripe Connect", "Split Settlement", badge="PAYMENTS", icon="brand:stripe", is_hero=True)),
            _make_item("policy_doc", "Cumplimiento PCI / Ley 1581", ["compliance", "legal"], "DOCUMENT_ARTIFACT",
                       lambda s: s.add_document_node(0, 0, 225, 110, "Política PCI-DSS", "Auditoría y Privacidad", badge="POLICY")),
            _make_item("sla_kpi", "SLA Autorización Fintech", ["kpi", "metrics"], "KPI_SPARKLINE",
                       lambda s: s.add_kpi_sparkline_card(0, 0, 240, 120, "Tasa Autorización", "99.42%", delta="+1.8%", trend=[94, 96, 95, 98, 99, 99.4])),
            _make_item("ledger_db", "Ledger Aurora DB", ["fintech", "database"], "DATABASE_CYLINDER",
                       lambda s: s.add_database_cylinder(0, 0, 230, 110, "Aurora Ledger DB", "Double-Entry ACID", badge="LEDGER", icon="brand:aurora")),
        ]
        p_fintech = os.path.join(output_dir, "sketion_fintech_latam.excalidrawlib")
        cls.export_library(fintech_items, p_fintech, name="Sketion Fintech & Security Pack v12.0")
        generated["fintech_latam"] = p_fintech

        # 3. Pack Producto, UX & Operaciones
        ops_items = [
            _make_item("web_mockup", "Web App Browser Mockup", ["product", "ux"], "DEVICE_MOCKUP",
                       lambda s: s.add_device_mockup(0, 0, 240, 145, "Portal Web Cliente", "Next.js App Router", device="browser", icon="brand:nextjs")),
            _make_item("mobile_mockup", "App Móvil Bezel Mockup", ["product", "ux"], "DEVICE_MOCKUP",
                       lambda s: s.add_device_mockup(0, 0, 210, 155, "App Móvil Nativa", "Biometría & Pagos", device="mobile", icon="iconoir:shield-check")),
            _make_item("sop_doc", "Manual Operativo SOP", ["operations", "docs"], "DOCUMENT_ARTIFACT",
                       lambda s: s.add_document_node(0, 0, 225, 110, "SOP Operaciones", "Checklist QA", badge="DOCUMENT", icon="iconoir:check-circle")),
            _make_item("ops_kpi", "NPS & Retención", ["operations", "metrics"], "KPI_SPARKLINE",
                       lambda s: s.add_kpi_sparkline_card(0, 0, 240, 120, "NPS Trimestral", "74 pts", delta="+6 pts", trend=[61, 64, 66, 69, 71, 74])),
            _make_item("callout_step", "Pin Numerado de Flujo", ["annotations"], "CALLOUT_PIN",
                       lambda s: s.add_callout_pin(0, 0, 1, "Punto crítico de verificación")),
        ]
        p_ops = os.path.join(output_dir, "sketion_product_ops.excalidrawlib")
        cls.export_library(ops_items, p_ops, name="Sketion Product & Ops Pack v12.0")
        generated["product_ops"] = p_ops

        return generated
