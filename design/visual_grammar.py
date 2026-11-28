"""
Sketion Visual Grammar Engine (v11.0 GA)
Define la gramática morfológica y estructural ANTES de aplicar colores o temas:
- DIAGRAMMATIC: Nodos sobrios de red/sistema, cajas compactas, conectores limpios, 0 badges.
- EDITORIAL: Tipografía jerárquica, mucho aire blanco, líneas ultrafinas, 0 fondos pastel.
- MINIMAL / WIRE: Formas alámbricas [ Node ], cajas simples de texto, máxima densidad técnica.
- BLUEPRINT: Fondo técnico, cuadrícula sutil, límites ortogonales de sistema, conectores formales.
- CARDS: Tarjetas con badge y contenedor (reservado exclusivamente para Dashboards y UIs reales).
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List


class VisualGrammarType(Enum):
    DIAGRAMMATIC = "diagrammatic"  # Nodos y conectores puros de ingeniería / arquitectura
    EDITORIAL = "editorial"        # Lámina de publicación, tipografía refinada, líneas finas
    MINIMAL = "minimal"            # Alámbrico [ Node ], 0 decoración, máxima sobriedad
    BLUEPRINT = "blueprint"        # Plano técnico de ingeniería de sistemas
    INSTITUTIONAL = "institutional"# Corporativo formal con jerarquía de contención
    CARDS = "cards"                # Formato tarjeta (solo para dashboards reales o catálogos)


class ComponentVariant(Enum):
    MINIMAL = "minimal"        # Texto simple o [ Label ]
    COMPACT = "compact"        # Rectángulo sobrio con borde fino y texto centrado (0 badges, 0 pastel)
    TECHNICAL = "technical"    # [ TIPO ] + Nombre + Metadata en 2 líneas
    NODE = "node"              # Nodo de red con puerto perimetral
    CARD = "card"              # Tarjeta completa con badge e icono (solo si se pide explícitamente)


@dataclass
class VisualGrammarSpec:
    """Especificación completa de la gramática visual."""
    grammar_type: VisualGrammarType
    default_variant: ComponentVariant
    use_pastel_fill: bool = False
    use_colored_borders: bool = False
    use_badges: bool = False
    use_corner_icons: bool = False
    use_outer_panels: bool = False
    border_radius: int = 0         # 0 = esquinas rectas técnicas, 3 = esquinas redondeadas
    border_width: float = 1.0      # 1.0 = fina sobria, 1.5 = normal, 2.0 = hero
    spacing_multiplier: float = 1.0
    accent_color_budget: float = 0.08  # Máximo 8% de acento de color en el lienzo


class VisualGrammarEngine:
    """Motor de resolución y aplicación de Gramática Visual."""

    _SPECS: Dict[VisualGrammarType, VisualGrammarSpec] = {
        # 1. DIAGRAMMATIC (El estándar ideal para Arquitectura de Sistemas)
        VisualGrammarType.DIAGRAMMATIC: VisualGrammarSpec(
            grammar_type=VisualGrammarType.DIAGRAMMATIC,
            default_variant=ComponentVariant.TECHNICAL,
            use_pastel_fill=False,
            use_colored_borders=False,
            use_badges=False,
            use_corner_icons=False,
            use_outer_panels=False,
            border_radius=0,          # Esquinas rectas de ingeniería
            border_width=1.2,
            accent_color_budget=0.10
        ),
        # 2. EDITORIAL (Láminas técnicas de alta elegancia)
        VisualGrammarType.EDITORIAL: VisualGrammarSpec(
            grammar_type=VisualGrammarType.EDITORIAL,
            default_variant=ComponentVariant.COMPACT,
            use_pastel_fill=False,
            use_colored_borders=False,
            use_badges=False,
            use_corner_icons=False,
            use_outer_panels=False,
            border_radius=0,
            border_width=1.0,
            spacing_multiplier=1.4,   # Mucho aire blanco
            accent_color_budget=0.05
        ),
        # 3. MINIMAL / WIRE
        VisualGrammarType.MINIMAL: VisualGrammarSpec(
            grammar_type=VisualGrammarType.MINIMAL,
            default_variant=ComponentVariant.MINIMAL,
            use_pastel_fill=False,
            use_colored_borders=False,
            use_badges=False,
            use_corner_icons=False,
            use_outer_panels=False,
            border_radius=0,
            border_width=1.0,
            accent_color_budget=0.02
        ),
        # 4. BLUEPRINT
        VisualGrammarType.BLUEPRINT: VisualGrammarSpec(
            grammar_type=VisualGrammarType.BLUEPRINT,
            default_variant=ComponentVariant.NODE,
            use_pastel_fill=False,
            use_colored_borders=False,
            use_badges=False,
            use_corner_icons=False,
            use_outer_panels=True,
            border_radius=0,
            border_width=1.2,
            accent_color_budget=0.15
        ),
        # 5. INSTITUTIONAL
        VisualGrammarType.INSTITUTIONAL: VisualGrammarSpec(
            grammar_type=VisualGrammarType.INSTITUTIONAL,
            default_variant=ComponentVariant.COMPACT,
            use_pastel_fill=False,
            use_colored_borders=False,
            use_badges=False,
            use_corner_icons=False,
            use_outer_panels=True,
            border_radius=3,
            border_width=1.2,
            accent_color_budget=0.10
        ),
        # 6. CARDS (Solo cuando se solicita explícitamente UI / Dashboard)
        VisualGrammarType.CARDS: VisualGrammarSpec(
            grammar_type=VisualGrammarType.CARDS,
            default_variant=ComponentVariant.CARD,
            use_pastel_fill=True,
            use_colored_borders=True,
            use_badges=True,
            use_corner_icons=True,
            use_outer_panels=True,
            border_radius=3,
            border_width=1.5,
            accent_color_budget=0.35
        )
    }

    @classmethod
    def get_grammar(cls, grammar: VisualGrammarType) -> VisualGrammarSpec:
        return cls._SPECS.get(grammar, cls._SPECS[VisualGrammarType.DIAGRAMMATIC])

    @classmethod
    def resolve_grammar(cls,
                        domain: str,
                        artifact_type: str = "architecture",
                        user_preference: Optional[str] = None) -> VisualGrammarSpec:
        """
        Anti-Dashboard Resolver:
        Si el usuario NO pidió explícitamente 'dashboard', 'ui' o 'cards',
        NUNCA asignar la gramática CARDS por defecto.
        """
        if user_preference:
            pref_lower = user_preference.lower()
            if "editorial" in pref_lower:
                return cls.get_grammar(VisualGrammarType.EDITORIAL)
            elif "minimal" in pref_lower or "wire" in pref_lower or "mono" in pref_lower:
                return cls.get_grammar(VisualGrammarType.MINIMAL)
            elif "blueprint" in pref_lower:
                return cls.get_grammar(VisualGrammarType.BLUEPRINT)
            elif "cards" in pref_lower or "dashboard" in pref_lower:
                return cls.get_grammar(VisualGrammarType.CARDS)
            elif "diagram" in pref_lower or "technical" in pref_lower:
                return cls.get_grammar(VisualGrammarType.DIAGRAMMATIC)

        art_lower = artifact_type.lower()
        if any(k in art_lower for k in ["dashboard", "monitoring", "analytics", "ui_wireframe"]):
            return cls.get_grammar(VisualGrammarType.CARDS)
        elif any(k in art_lower for k in ["editorial", "whitepaper", "executive_summary"]):
            return cls.get_grammar(VisualGrammarType.EDITORIAL)
        elif any(k in art_lower for k in ["lean", "process", "sipoc", "vsm", "ishikawa"]):
            return cls.get_grammar(VisualGrammarType.DIAGRAMMATIC)
        else:
            return cls.get_grammar(VisualGrammarType.DIAGRAMMATIC)
