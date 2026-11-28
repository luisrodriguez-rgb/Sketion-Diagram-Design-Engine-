"""
Sketion Semantic Shapes Classifier (v8.1)
Clasifica cualquier entidad conceptual en su representación morfológica óptima:
- DATABASE_CYLINDER: Bases de datos relacionales, columnares, caches (PostgreSQL, ClickHouse, Redis).
- STREAMING_PIPE: Tuberías de streaming y colas de mensajes (Kafka, RabbitMQ, SQS, Flink).
- SECURITY_BARRIER: Barreras Zero-Trust, WAF, Firewalls perimetrales y Bóvedas HSM.
- DECISION_DIAMOND: Puntos de bifurcación condicional, filtros y enrutadores lógicos.
- ACTOR_PILL: Clientes web, SDKs móviles, usuarios, administradores.
- METRIC_CARD: Indicadores clave de rendimiento, SLAs y gauges.
- ACTION_AFFORDANCE: Controles visuales [Authorize], [Capture], [GET /payments].
- EXTERNAL_BOUNDARY: Sistemas externos o bancos con límite discontinuo.
- DATA_VIZ_KPI: Bloques de visualización de datos cuantitativos.
- STANDARD_CARD: Servicios y componentes de lógica general.
"""

from enum import Enum
from dataclasses import dataclass
from typing import Dict, Any, Optional, List


class SemanticShapeType(Enum):
    DATABASE_CYLINDER = "DATABASE_CYLINDER"
    STREAMING_PIPE = "STREAMING_PIPE"
    SECURITY_BARRIER = "SECURITY_BARRIER"
    DECISION_DIAMOND = "DECISION_DIAMOND"
    ACTOR_PILL = "ACTOR_PILL"
    METRIC_CARD = "METRIC_CARD"
    ACTION_AFFORDANCE = "ACTION_AFFORDANCE"
    EXTERNAL_BOUNDARY = "EXTERNAL_BOUNDARY"
    DATA_VIZ_KPI = "DATA_VIZ_KPI"
    DATA_VIZ_FUNNEL = "DATA_VIZ_FUNNEL"
    HEXAGON_SERVICE = "HEXAGON_SERVICE"
    CLOUD_EXTERNAL = "CLOUD_EXTERNAL"
    DOCUMENT_ARTIFACT = "DOCUMENT_ARTIFACT"
    FOLDER_PACKAGE = "FOLDER_PACKAGE"
    DEVICE_MOCKUP = "DEVICE_MOCKUP"
    STANDARD_CARD = "STANDARD_CARD"


@dataclass
class SemanticShapeSpec:
    shape_type: SemanticShapeType
    primary_icon: str
    accent_color: str
    bg_color: str
    border_style: str  # "solid", "dashed", "double"
    has_affordances: bool = False
    affordance_labels: Optional[List[str]] = None


class SemanticShapeClassifier:
    """Clasificador semántico que asigna la forma visual óptima a cada entidad."""

    @classmethod
    def classify_entity(cls, label: str, domain: Optional[str] = None, is_hero: bool = False) -> SemanticShapeSpec:
        import re
        lbl = label.lower().strip()
        dom = (domain or "").lower().strip()

        def _has(words: List[str], txt: str) -> bool:
            return any(re.search(rf"(?<![\w]){re.escape(w)}(?![\w])", txt) for w in words)

        # 1. Base de Datos / Storage -> DATABASE_CYLINDER
        db_keywords = ["postgres", "aurora", "mysql", "database", "clickhouse", "s3", "minio", "dynamo", "redis", "db", "warehouse", "storage", "lakehouse"]
        if _has(db_keywords, lbl) or dom == "database":
            return SemanticShapeSpec(
                shape_type=SemanticShapeType.DATABASE_CYLINDER,
                primary_icon="database",
                accent_color="#B91C1C" if is_hero else "#2563EB",
                bg_color="#FFF5F2" if is_hero else "#EFF6FF",
                border_style="solid"
            )

        # 2. Streaming / Queues -> STREAMING_PIPE
        if _has(["kafka", "stream", "flink", "rabbitmq", "queue", "event bus", "sqs", "pulsar"], lbl) or dom in ("stream", "queue"):
            return SemanticShapeSpec(
                shape_type=SemanticShapeType.STREAMING_PIPE,
                primary_icon="terminal",
                accent_color="#B91C1C" if is_hero else "#4F46E5",
                bg_color="#FFF5F2" if is_hero else "#EEF2FF",
                border_style="solid"
            )

        # 3. Seguridad / WAF / Firewalls -> SECURITY_BARRIER
        if _has(["waf", "ddos", "firewall", "cloudflare", "mtls", "tokenizer vault", "hsm", "secret vault", "zero-trust"], lbl) or dom in ("security", "security_gate"):
            return SemanticShapeSpec(
                shape_type=SemanticShapeType.SECURITY_BARRIER,
                primary_icon="shield",
                accent_color="#B91C1C" if is_hero else "#475569",
                bg_color="#FFF5F2" if is_hero else "#F8FAFC",
                border_style="dashed"
            )

        # 4. Actores / Clientes -> ACTOR_PILL
        if _has(["web client", "ios", "android", "pos", "whatsapp", "user", "customer", "admin dashboard", "dispute desk", "cliente", "usuario", "paciente", "tienda directa"], lbl) or dom == "actor":
            return SemanticShapeSpec(
                shape_type=SemanticShapeType.ACTOR_PILL,
                primary_icon="users" if ("desk" in lbl or "whatsapp" in lbl) else ("card" if _has(["pos"], lbl) else "laptop"),
                accent_color="#B91C1C" if is_hero else "#2563EB",
                bg_color="#FFF5F2" if is_hero else "#FFFFFF",
                border_style="solid"
            )

        # 5. Métricas & SLAs -> METRIC_CARD / DATA_VIZ_KPI
        if _has(["sla", "latencia", "throughput", "volumen", "uptime", "tps", "p99", "kpi"], lbl):
            return SemanticShapeSpec(
                shape_type=SemanticShapeType.DATA_VIZ_KPI,
                primary_icon="laptop" if "latencia" in lbl else ("server" if "sla" in lbl else "database"),
                accent_color="#059669" if "sla" in lbl else ("#2563EB" if "latencia" in lbl else "#D97706"),
                bg_color="#F0FDF4" if "sla" in lbl else ("#EFF6FF" if "latencia" in lbl else "#FEF3C7"),
                border_style="solid"
            )

        # 6. Sistemas Externos & Redes Bancarias -> EXTERNAL_BOUNDARY
        if _has(["visa", "mastercard", "ach", "sepa", "pix", "pse", "sap erp", "dian", "pagerduty"], lbl):
            return SemanticShapeSpec(
                shape_type=SemanticShapeType.EXTERNAL_BOUNDARY,
                primary_icon="card" if ("visa" in lbl or "pix" in lbl) else "server",
                accent_color="#B91C1C" if is_hero else "#475569",
                bg_color="#FFF5F2" if is_hero else "#F8FAFC",
                border_style="dashed"
            )

        # 7. Formas Polimórficas v12.0 (Documentos, Paquetes, Microservicios, Nubes, Mockups)
        if _has(["contrato", "política", "politica", "policy", "normativa", "ley 1581", "manual", "reporte", "spec", "pdf"], lbl) or dom in ("document", "doc"):
            return SemanticShapeSpec(
                shape_type=SemanticShapeType.DOCUMENT_ARTIFACT,
                primary_icon="file",
                accent_color="#B91C1C" if is_hero else "#D97706",
                bg_color="#FFF5F2" if is_hero else "#FFFBEB",
                border_style="solid"
            )

        if _has(["repositorio", "monorepo", "paquete", "package", "sdk repo", "carpeta"], lbl) or dom in ("folder", "package"):
            return SemanticShapeSpec(
                shape_type=SemanticShapeType.FOLDER_PACKAGE,
                primary_icon="terminal",
                accent_color="#B91C1C" if is_hero else "#475569",
                bg_color="#FFF5F2" if is_hero else "#F8FAFC",
                border_style="solid"
            )

        if _has(["microservice", "microservicio", "lambda", "worker", "serverless", "agent"], lbl) or dom in ("hexagon", "microservice"):
            return SemanticShapeSpec(
                shape_type=SemanticShapeType.HEXAGON_SERVICE,
                primary_icon="service",
                accent_color="#B91C1C" if is_hero else "#2563EB",
                bg_color="#FFF5F2" if is_hero else "#EFF6FF",
                border_style="solid"
            )

        if _has(["saas", "cloud externo", "nube pública", "nube publica", "cdn externo"], lbl) or dom == "cloud":
            return SemanticShapeSpec(
                shape_type=SemanticShapeType.CLOUD_EXTERNAL,
                primary_icon="cloud",
                accent_color="#B91C1C" if is_hero else "#0284C7",
                bg_color="#FFF5F2" if is_hero else "#F0F9FF",
                border_style="solid"
            )

        if _has(["app móvil", "app movil", "mobile app", "browser app", "pantalla web"], lbl) or dom in ("mockup", "browser", "mobile"):
            return SemanticShapeSpec(
                shape_type=SemanticShapeType.DEVICE_MOCKUP,
                primary_icon="mobile" if ("móvil" in lbl or "movil" in lbl or "mobile" in lbl or dom == "mobile") else "browser",
                accent_color="#B91C1C" if is_hero else "#334155",
                bg_color="#FFF5F2" if is_hero else "#FFFFFF",
                border_style="solid"
            )

        # 8. Fallback General -> STANDARD_CARD
        return SemanticShapeSpec(
            shape_type=SemanticShapeType.STANDARD_CARD,
            primary_icon="server",
            accent_color="#B91C1C" if is_hero else "#2563EB",
            bg_color="#FFF5F2" if is_hero else "#FFFFFF",
            border_style="solid"
        )
