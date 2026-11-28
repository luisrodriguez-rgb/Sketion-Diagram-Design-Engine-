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
