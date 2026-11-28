"""
Sketion Semantic Theme & Style Engine (v11.0 GA)
Desacopla totalmente la Estructura Visual del Contenido y del Estilo Estético.
Gestiona:
- 6 Estilos Oficiales Canónicos (NEUTRAL, INSTITUTIONAL, TECH, ENGINEERING, EDUCATION, MONO)
- Densidad Visual (LOW, MEDIUM, HIGH)
- Personalidad Visual (FORMAL, PROFESSIONAL, TECHNICAL, ACADEMIC, MINIMAL, EDITORIAL, PLAYFUL)
- Sistema Cromático Semántico Desacoplado (success, warning, danger, data, ai, security, process, waste, etc.)
- Smart Defaults con prioridad de instrucción de usuario
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Union, List
from enum import Enum


class VisualStyleType(Enum):
    NEUTRAL = "sketion_neutral"              # Default: Monocromático sobrio, 1 color de acento
    INSTITUTIONAL = "sketion_institutional"  # Corporativo: Azul profundo, gris pizarra, semántica controlada
    TECH = "sketion_tech"                    # Software/IA: Colores por categoría (Data, AI, Security, Cloud)
    ENGINEERING = "sketion_engineering"      # Procesos/Lean: Value Added, Inspection, Decision, Waste
    EDUCATION = "sketion_education"          # Aprendizaje: Concept, Important, Example, Question
    MONO = "sketion_mono"                    # Escala de grises pura, 0 colores de acento
    BLUEPRINT = "sketion_blueprint"          # Oscuro técnico: Alto contraste cian/slate sobre fondo navy
    OBSIDIAN = "sketion_obsidian"            # Oscuro puro blanco y negro (alto contraste minimalista, chroma=0)
    # Alias retrocompatibles
    EDITORIAL = "sketion_neutral"
    TECHNICAL = "sketion_tech"
    EXECUTIVE = "sketion_institutional"
    ACADEMIC = "sketion_education"
    MINIMAL = "sketion_mono"
    DARK = "sketion_blueprint"
    NOIR = "sketion_obsidian"


class VisualDensity(Enum):
    LOW = "low"          # Amplio, espaciado generoso, lectura relajada
    MEDIUM = "medium"    # Balanceado estándar de producción
    HIGH = "high"        # Compacto, alta densidad de información por cm²


class VisualPersonality(Enum):
    FORMAL = "formal"
    PROFESSIONAL = "professional"
    TECHNICAL = "technical"
    ACADEMIC = "academic"
    MINIMAL = "minimal"
    EDITORIAL = "editorial"
    PLAYFUL = "playful"


@dataclass
class StyleIntent:
    """Parámetros de intención estilística del usuario o de la IA."""
    density: str = "medium"          # low, medium, high, very_high
    contrast: str = "high"           # low, medium, high
    hierarchy: str = "strong"        # subtle, balanced, strong
    ornamentation: str = "minimal"   # clean, minimal, rich
    colorfulness: str = "selective"  # monochrome, selective, vibrant
    formality: str = "high"          # casual, workshop, formal, high
    style_id: Optional[str] = None


@dataclass
class SemanticColorRole:
    """Paleta semántica desacoplada de la estructura geométrica."""
    background: str
    surface: str
    surface_elevated: str
    border: str
    primary: str
    secondary: str
    accent: str
    # Semántica transversal
    success: str
    warning: str
    danger: str
    neutral: str
    connector: str
    text_main: str
    text_muted: str
    # Categorías específicas por dominio
    data: str = "#0891B2"
    ai: str = "#7C3AED"
    security: str = "#DC2626"
    process_val_added: str = "#16A34A"
    process_waste: str = "#DC2626"
    font_family: int = 2  # Inter por defecto

    @property
    def primary_hero(self) -> str:
        """Alias retrocompatible hacia el color de acento principal."""
        return self.accent

    @property
    def secondary_accent(self) -> str:
        """Alias retrocompatible hacia el acento secundario."""
        return self.secondary


@dataclass
class DensityConfig:
    """Configuración de espaciados, paddings y escalas según la densidad visual."""
    node_gap_x: float
    node_gap_y: float
    card_padding_x: float
    card_padding_y: float
    font_scale: float
    max_line_chars: int


@dataclass
class StyleDefinition:
    """Objeto independiente y serializable de Estilo Visual Sketion."""
    style_id: str
    theme: str = "light"  # light, dark
    density: VisualDensity = VisualDensity.MEDIUM
    personality: VisualPersonality = VisualPersonality.PROFESSIONAL
    palette: SemanticColorRole = field(default_factory=lambda: ThemeEngine.get_palette(VisualStyleType.NEUTRAL))
    border_radius: int = 6
    border_width: float = 1.5
    max_colors: int = 3
    avoid_gradients: bool = True
    avoid_shadows: bool = True


class ThemeEngine:
    """Motor central de estilos, paletas semánticas y densidades."""

    _PALETTES: Dict[VisualStyleType, SemanticColorRole] = {
        # 1. SKETION_NEUTRAL (Default Oficial)
        VisualStyleType.NEUTRAL: SemanticColorRole(
            background="#FFFFFF", surface="#F8FAFC", surface_elevated="#FFFFFF",
            border="#D0D0D0", primary="#111111", secondary="#666666", accent="#2563EB",
            success="#16A34A", warning="#D97706", danger="#DC2626",
            neutral="#94A3B8", connector="#111111", text_main="#111111", text_muted="#666666",
            data="#0891B2", ai="#7C3AED", security="#DC2626"
        ),
        # 2. SKETION_INSTITUTIONAL
        VisualStyleType.INSTITUTIONAL: SemanticColorRole(
            background="#FFFFFF", surface="#FFFFFF", surface_elevated="#F8FAFC",
            border="#CBD5E1", primary="#1F2937", secondary="#64748B", accent="#2563EB",
            success="#16A34A", warning="#D97706", danger="#DC2626",
            neutral="#94A3B8", connector="#1F2937", text_main="#0F172A", text_muted="#64748B",
            data="#0284C7", ai="#6366F1", security="#DC2626"
        ),
        # 3. SKETION_TECH
        VisualStyleType.TECH: SemanticColorRole(
            background="#FFFFFF", surface="#F8FAFC", surface_elevated="#EFF6FF",
            border="#CBD5E1", primary="#111827", secondary="#475569", accent="#2563EB",
            success="#10B981", warning="#F59E0B", danger="#EF4444",
            neutral="#64748B", connector="#2563EB", text_main="#0F172A", text_muted="#475569",
            data="#0891B2", ai="#7C3AED", security="#DC2626"
        ),
        # 4. SKETION_ENGINEERING (Lean / VSM / Ishikawa)
        VisualStyleType.ENGINEERING: SemanticColorRole(
            background="#FFFFFF", surface="#F8FAFC", surface_elevated="#F0FDF4",
            border="#CBD5E1", primary="#334155", secondary="#64748B", accent="#16A34A",
            success="#16A34A", warning="#D97706", danger="#DC2626",
            neutral="#94A3B8", connector="#334155", text_main="#0F172A", text_muted="#475569",
            process_val_added="#16A34A", process_waste="#DC2626"
        ),
        # 5. SKETION_EDUCATION (Study / Cornell / Concept Maps)
        VisualStyleType.EDUCATION: SemanticColorRole(
            background="#FFFFFF", surface="#FFFFFF", surface_elevated="#F8FAFC",
            border="#E2E8F0", primary="#1E293B", secondary="#64748B", accent="#2563EB",
            success="#16A34A", warning="#D97706", danger="#7C3AED",
            neutral="#94A3B8", connector="#1E293B", text_main="#0F172A", text_muted="#475569",
            data="#0284C7", ai="#7C3AED", security="#D97706"
        ),
        # 6. SKETION_MONO (Grayscale puro)
        VisualStyleType.MONO: SemanticColorRole(
            background="#FFFFFF", surface="#F8F8F8", surface_elevated="#EEEEEE",
            border="#CCCCCC", primary="#111111", secondary="#555555", accent="#333333",
            success="#333333", warning="#555555", danger="#111111",
            neutral="#777777", connector="#111111", text_main="#111111", text_muted="#555555",
            data="#333333", ai="#333333", security="#111111",
            process_val_added="#333333", process_waste="#111111"
        ),
        # 7. SKETION_BLUEPRINT (Tema oscuro técnico / aeroespacial)
        VisualStyleType.BLUEPRINT: SemanticColorRole(
            background="#0B1120", surface="#111827", surface_elevated="#1E293B",
            border="#334155", primary="#F8FAFC", secondary="#94A3B8", accent="#38BDF8",
            success="#34D399", warning="#FBBF24", danger="#F87171",
            neutral="#64748B", connector="#38BDF8", text_main="#F8FAFC", text_muted="#94A3B8",
            data="#22D3EE", ai="#A78BFA", security="#F87171",
            process_val_added="#34D399", process_waste="#F87171"
        ),
        # 8. SKETION_OBSIDIAN (Tema oscuro puro blanco y negro — minimalista de alto contraste)
        VisualStyleType.OBSIDIAN: SemanticColorRole(
            background="#0A0A0A", surface="#141414", surface_elevated="#1F1F1F",
            border="#3A3A3A", primary="#FFFFFF", secondary="#A3A3A3", accent="#FFFFFF",
            success="#E5E5E5", warning="#D4D4D4", danger="#FFFFFF",
            neutral="#737373", connector="#E5E5E5", text_main="#FFFFFF", text_muted="#A3A3A3",
            data="#E5E5E5", ai="#E5E5E5", security="#FFFFFF",
            process_val_added="#E5E5E5", process_waste="#A3A3A3"
        ),
    }

    _DENSITIES: Dict[VisualDensity, DensityConfig] = {
        VisualDensity.LOW: DensityConfig(
            node_gap_x=120.0, node_gap_y=90.0, card_padding_x=24.0, card_padding_y=20.0,
            font_scale=1.1, max_line_chars=40
        ),
        VisualDensity.MEDIUM: DensityConfig(
            node_gap_x=80.0, node_gap_y=60.0, card_padding_x=18.0, card_padding_y=14.0,
            font_scale=1.0, max_line_chars=32
        ),
        VisualDensity.HIGH: DensityConfig(
            node_gap_x=45.0, node_gap_y=35.0, card_padding_x=12.0, card_padding_y=10.0,
            font_scale=0.9, max_line_chars=25
        )
    }

    @classmethod
    def get_theme(cls, style: Union[VisualStyleType, str]) -> SemanticColorRole:
        """Alias retrocompatible de get_palette()."""
        return cls.get_palette(style)

    @classmethod
    def get_palette(cls, style: Union[VisualStyleType, str]) -> SemanticColorRole:
        """Obtiene la paleta de colores para un estilo dado."""
        if isinstance(style, str):
            style_str = style.lower().strip()
            for k in VisualStyleType:
                if k.value == style_str or k.name.lower() == style_str:
                    return cls._PALETTES.get(k, cls._PALETTES[VisualStyleType.NEUTRAL])
            return cls._PALETTES[VisualStyleType.NEUTRAL]
        return cls._PALETTES.get(style, cls._PALETTES[VisualStyleType.NEUTRAL])

    @classmethod
    def get_density_config(cls, density: Union[VisualDensity, str]) -> DensityConfig:
        """Obtiene la configuración de espaciados según la densidad."""
        if isinstance(density, str):
            density_str = density.lower().strip()
            for d in VisualDensity:
                if d.value == density_str or d.name.lower() == density_str:
                    return cls._DENSITIES[d]
            return cls._DENSITIES[VisualDensity.MEDIUM]
        return cls._DENSITIES.get(density, cls._DENSITIES[VisualDensity.MEDIUM])

    @classmethod
    def resolve_smart_default(cls,
                              domain: str = "software",
                              user_style_intent: Optional[str] = None,
                              user_density_intent: Optional[str] = None,
                              user_personality_intent: Optional[str] = None) -> StyleDefinition:
        """
        Sistema de Smart Defaults:
        1. Si el usuario especificó estilo o colores -> instrucción del usuario gana.
        2. Si no -> fallback inteligente basado en el dominio semántico.
        """
        # 1. Resolver Estilo
        if user_style_intent:
            palette = cls.get_palette(user_style_intent)
            style_id = user_style_intent
        else:
            domain_lower = domain.lower()
            if any(k in domain_lower for k in ["lean", "vsm", "sipoc", "ishikawa", "industrial", "operaciones", "calidad", "fmea"]):
                style_enum = VisualStyleType.ENGINEERING
            elif any(k in domain_lower for k in ["software", "cloud", "ai", "rag", "database", "microservices", "devops"]):
                style_enum = VisualStyleType.TECH
            elif any(k in domain_lower for k in ["education", "study", "cornell", "estudio", "universidad", "tesis"]):
                style_enum = VisualStyleType.EDUCATION
            elif any(k in domain_lower for k in ["business", "strategy", "okr", "executive", "board", "bmc", "roadmap"]):
                style_enum = VisualStyleType.INSTITUTIONAL
            elif any(k in domain_lower for k in ["blueprint", "dark", "oscuro", "aerospace", "telemetry"]):
                style_enum = VisualStyleType.BLUEPRINT
            elif any(k in domain_lower for k in ["mono", "grayscale", "sobrio", "black_and_white"]):
                style_enum = VisualStyleType.MONO
            else:
                style_enum = VisualStyleType.NEUTRAL

            palette = cls._PALETTES[style_enum]
            style_id = style_enum.value

        theme_mode = "dark" if palette.background.upper() in ["#0B1120", "#090D16", "#0F172A"] else "light"

        # 2. Resolver Densidad
        density = VisualDensity.MEDIUM
        if user_density_intent:
            dens_str = user_density_intent.lower()
            if "low" in dens_str or "limpio" in dens_str or "espacioso" in dens_str:
                density = VisualDensity.LOW
            elif "high" in dens_str or "compacto" in dens_str or "denso" in dens_str:
                density = VisualDensity.HIGH

        # 3. Resolver Personalidad
        personality = VisualPersonality.PROFESSIONAL
        if user_personality_intent:
            for p in VisualPersonality:
                if p.value in user_personality_intent.lower():
                    personality = p
                    break

        return StyleDefinition(
            style_id=style_id,
            theme=theme_mode,
            palette=palette,
            density=density,
            personality=personality
        )
