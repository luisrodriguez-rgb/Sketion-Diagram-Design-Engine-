"""
Sketion Design System — Semantic Component Registry (v11.0 GA)
Vocabulario de Componentes Semánticos Desacoplados con metadata:
- id, name, domain, roles, compatible_with, preferred_patterns, visual dimensions.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List, Union

from visual_intelligence.semantic_shapes import SemanticShapeType, SemanticShapeClassifier
from visual_intelligence.brand_registry import BrandRegistry, BrandSpec
from visual_intelligence.iconography import SemanticIconRegistry
from design.visual_tokens import TypographyScale, SpacingScale, SemanticColorPalette


class ImportanceLevel(Enum):
    HERO = "HERO"
    PRIMARY = "PRIMARY"
    SECONDARY = "SECONDARY"
    TERTIARY = "TERTIARY"


class AudienceProfile(Enum):
    EXECUTIVE = "EXECUTIVE"
    ENGINEER = "ENGINEER"
    AUDITOR = "AUDITOR"
    OPERATOR = "OPERATOR"
    UNIVERSAL = "UNIVERSAL"


@dataclass
class SemanticComponentDefinition:
    """Definición semántica de un componente reutilizable del vocabulario."""
    id: str
    name: str
    domain: List[str]                  # software, business, process, education, ux
    roles: List[str]                   # storage, gateway, actor, process, decision, etc.
    compatible_with: List[str]         # compatibilidad con otros roles
    preferred_patterns: List[str]      # layered_architecture, sequential_flow, etc.
    default_shape: SemanticShapeType
    icon: str
    width: float = 240.0
    height: float = 110.0


@dataclass
class ResolvedComponentSpec:
    shape_type: SemanticShapeType
    title: str
    sublabel: str
    badge: str
    icon: str
    bg_color: str
    stroke_color: str
    stroke_width: float
    is_hero: bool
    font_size: int
    tech_tags: List[str]


class ComponentRegistry:
    """Registro maestro de vocabulario de componentes semánticos y reglas de resolución."""

    # Vocabulario canónico de componentes semánticos
    _VOCABULARY: Dict[str, SemanticComponentDefinition] = {
        # SOFTWARE & INFRASTRUCTURE
        "api_gateway": SemanticComponentDefinition(
            id="api_gateway", name="API Gateway / Ingress", domain=["software", "cloud", "security"],
            roles=["gateway", "routing", "security", "ingress"],
            compatible_with=["client", "microservice", "auth_service", "waf"],
            preferred_patterns=["layered_architecture", "decoupled_fabric", "hub_and_spoke"],
            default_shape=SemanticShapeType.SECURITY_BARRIER, icon="gateway", width=260.0, height=90.0
        ),
        "database_relational": SemanticComponentDefinition(
            id="database_relational", name="Relational Database (SQL)", domain=["software", "database", "backend"],
            roles=["storage", "relational_database", "persistence", "acid"],
            compatible_with=["microservice", "api_gateway", "orm", "lakehouse"],
            preferred_patterns=["layered_architecture", "data_flow", "system_design"],
            default_shape=SemanticShapeType.DATABASE_CYLINDER, icon="database", width=220.0, height=110.0
        ),
        "cache_in_memory": SemanticComponentDefinition(
            id="cache_in_memory", name="In-Memory Cache (Redis)", domain=["software", "database", "performance"],
            roles=["cache", "storage", "fast_lookup", "session"],
            compatible_with=["microservice", "api_gateway", "database_relational"],
            preferred_patterns=["layered_architecture", "system_design"],
            default_shape=SemanticShapeType.DATABASE_CYLINDER, icon="database", width=200.0, height=100.0
        ),
        "event_streaming_queue": SemanticComponentDefinition(
            id="event_streaming_queue", name="Event Stream / Queue (Kafka)", domain=["software", "messaging", "distributed"],
            roles=["event_bus", "queue", "streaming", "async_broker"],
            compatible_with=["microservice", "event_consumer", "lakehouse"],
            preferred_patterns=["pipeline_flow", "decoupled_fabric", "hub_and_spoke"],
            default_shape=SemanticShapeType.STREAMING_PIPE, icon="server", width=280.0, height=80.0
        ),
        "microservice_core": SemanticComponentDefinition(
            id="microservice_core", name="Microservice / Core Service", domain=["software", "backend", "domain_logic"],
            roles=["service", "orchestrator", "business_logic", "core"],
            compatible_with=["api_gateway", "database_relational", "event_streaming_queue"],
            preferred_patterns=["layered_architecture", "decoupled_fabric", "agentic_flywheel"],
            default_shape=SemanticShapeType.STANDARD_CARD, icon="server", width=240.0, height=110.0
        ),
        "security_waf_barrier": SemanticComponentDefinition(
            id="security_waf_barrier", name="Zero-Trust Barrier / WAF", domain=["software", "security", "cloud"],
            roles=["security", "firewall", "waf", "ddos_shield", "auth"],
            compatible_with=["client", "api_gateway"],
            preferred_patterns=["layered_architecture", "security_barrier"],
            default_shape=SemanticShapeType.SECURITY_BARRIER, icon="shield", width=260.0, height=95.0
        ),
        "client_actor": SemanticComponentDefinition(
            id="client_actor", name="Client / User Device", domain=["software", "ux", "frontend"],
            roles=["actor", "client", "user", "browser", "mobile"],
            compatible_with=["api_gateway", "security_waf_barrier", "cdn"],
            preferred_patterns=["layered_architecture", "sequential_flow", "swimlane_process"],
            default_shape=SemanticShapeType.ACTOR_PILL, icon="user", width=220.0, height=65.0
        ),

        # BUSINESS & STRATEGY
        "business_partner": SemanticComponentDefinition(
            id="business_partner", name="Partner / Proveedor Clave", domain=["business", "strategy", "operations"],
            roles=["partner", "supplier", "stakeholder", "external"],
            compatible_with=["process_activity", "value_proposition"],
            preferred_patterns=["matrix_2x2", "swimlane_process", "a3_report"],
            default_shape=SemanticShapeType.STANDARD_CARD, icon="user", width=240.0, height=100.0
        ),
        "value_proposition": SemanticComponentDefinition(
            id="value_proposition", name="Propuesta de Valor", domain=["business", "strategy", "product"],
            roles=["value_proposition", "hero", "solution"],
            compatible_with=["customer_segment", "channel"],
            preferred_patterns=["matrix_2x2", "layered_architecture"],
            default_shape=SemanticShapeType.STANDARD_CARD, icon="server", width=280.0, height=120.0
        ),

        # INDUSTRIAL PROCESS & LEAN
        "lean_station": SemanticComponentDefinition(
            id="lean_station", name="Estación de Trabajo (Proceso)", domain=["process", "industrial", "lean"],
            roles=["station", "process", "value_added", "bottleneck"],
            compatible_with=["wip_inventory", "rework_loop", "inspection"],
            preferred_patterns=["sequential_flow", "pipeline_flow", "a3_report"],
            default_shape=SemanticShapeType.STANDARD_CARD, icon="server", width=230.0, height=110.0
        ),
        "wip_inventory": SemanticComponentDefinition(
            id="wip_inventory", name="Inventario en Proceso (WIP)", domain=["process", "industrial", "lean"],
            roles=["inventory", "wip", "buffer", "waste"],
            compatible_with=["lean_station", "inspection"],
            preferred_patterns=["sequential_flow", "pipeline_flow"],
            default_shape=SemanticShapeType.DATABASE_CYLINDER, icon="database", width=140.0, height=75.0
        )
    }

    @classmethod
    def get_component(cls, component_id: str) -> Optional[SemanticComponentDefinition]:
        """Recupera la definición de un componente del vocabulario."""
        return cls._VOCABULARY.get(component_id.lower().strip())

    @classmethod
    def resolve(cls,
                label: str,
                role: str = "service",
                importance: ImportanceLevel = ImportanceLevel.PRIMARY,
                audience: AudienceProfile = AudienceProfile.UNIVERSAL,
                archetype: str = "LAYERED",
                description: str = "",
                status: str = "ACTIVE") -> ResolvedComponentSpec:
        """Resuelve contextual y deterministamente el componente visual del Design System."""
        lbl_clean = label.strip()
        is_hero = (importance == ImportanceLevel.HERO)

        # 1. Detección de Marca
        brand = BrandRegistry.match_brand(lbl_clean) or BrandRegistry.match_brand(description)

        # 2. Resolución de Ícono
        icon = BrandRegistry.resolve_brand_icon(brand) if brand else SemanticIconRegistry.resolve_icon(f"{lbl_clean} {role} {description}")

        # 3. Forma Semántica
        shape_spec = SemanticShapeClassifier.classify_entity(f"{lbl_clean} {description}", domain=role, is_hero=is_hero)
        shape_type = shape_spec.shape_type

        # 4. Paleta Cromática y Tokens
        if is_hero:
            bg_col = SemanticColorPalette.CARD_BG_HERO
            stroke_col = SemanticColorPalette.STROKE_HERO
            stroke_w = 2.0
            badge = "HERO CORE"
            font_size = TypographyScale.CARD_TITLE_LARGE
        elif brand:
            bg_col = brand.bg_color
            stroke_col = brand.brand_color
            stroke_w = 1.5
            badge = brand.category.replace("_", " ")
            font_size = TypographyScale.CARD_TITLE_MEDIUM
        elif shape_type == SemanticShapeType.DATABASE_CYLINDER:
            bg_col = SemanticColorPalette.CARD_BG_DATABASE
            stroke_col = SemanticColorPalette.STROKE_PRIMARY
            stroke_w = 1.5
            badge = "ACID DB"
            font_size = TypographyScale.CARD_TITLE_MEDIUM
        elif shape_type == SemanticShapeType.STREAMING_PIPE:
            bg_col = SemanticColorPalette.CARD_BG_STREAM
            stroke_col = SemanticColorPalette.STROKE_STREAM
            stroke_w = 1.8
            badge = "EVENT STREAM"
            font_size = TypographyScale.CARD_TITLE_MEDIUM
        else:
            bg_col = SemanticColorPalette.CARD_BG_DEFAULT
            stroke_col = SemanticColorPalette.STROKE_DEFAULT
            stroke_w = 1.5
            badge = role.upper()
            font_size = TypographyScale.CARD_TITLE_MEDIUM

        # 5. Adaptación según Audiencia
        if audience == AudienceProfile.EXECUTIVE:
            sublabel = description.split(".")[0] if "." in description else description
        elif audience == AudienceProfile.AUDITOR:
            badge = f"AUDIT · {badge}"
            sublabel = description
        else:
            sublabel = description

        tags = brand.tech_tags if brand else []

        return ResolvedComponentSpec(
            shape_type=shape_type,
            title=lbl_clean,
            sublabel=sublabel,
            badge=badge,
            icon=icon,
            bg_color=bg_col,
            stroke_color=stroke_col,
            stroke_width=stroke_w,
            is_hero=is_hero,
            font_size=font_size,
            tech_tags=tags
        )
