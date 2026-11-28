"""
Sketion 11.0 GA — Composition Intelligence & Canonical Archetype Decision Engine
Analiza la intención semántica de cualquier prompt y clasifica autónomamente entre los 9 Arquetipos Canónicos:
1. MATRIZ: SWOT / FODA, Lean Canvas, RICE Matrix, Matriz Eisenhower, Priorización 2x2.
2. BOARD: Tableros Kanban, Scrum Sprint Backlogs, Pipeline de Ventas.
3. FLUJO: User Journey Maps, SOPs Operativos, Procesos secuenciales paso a paso.
4. TIMELINE: Roadmaps de Producto, Cronogramas de entrega, Diagramas Gantt.
5. RED: Arquitecturas Cloud, Mallas de Microservicios, Sistemas RAG de IA, VPCs.
6. DASHBOARD: Cockpit de KPIs, Métricas Financieras, Panel de Operaciones en Tiempo Real.
7. CEREBRO: Mind Maps radiales, Mapas de Empatía, Hub & Spoke Centralizado.
8. ARBOL: Organigramas corporativos, Jerarquías de decisión descendentes, Desglose WBS.
9. STORYBOARD: Marcos de presentación secuenciales tipo Slides / Pitch Deck.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from visual_intelligence.visual_matrix import SpatialArchetype


@dataclass
class ArchetypeRecommendation:
    archetype: SpatialArchetype
    name: str
    confidence: int  # 0 - 100
    rationale: str
    is_primary: bool = False

    @property
    def code(self) -> str:
        return self.archetype.value


class CompositionIntelligenceEngine:
    """Motor de clasificación y selección autónoma de los 9 Arquetipos Canónicos."""

    CANONICAL_RULES = [
        {
            "archetype": SpatialArchetype.MATRIZ,
            "name": "Matriz Estratégica (SWOT / Lean Canvas / 2x2 / RICE / Eisenhower)",
            "keywords": ["swot", "foda", "lean canvas", "canvas", "rice", "eisenhower", "matriz", "matrix", "cuadrante", "2x2", "priorizacion", "impacto vs esfuerzo", "fortalezas", "debilidades", "oportunidades", "amenazas", "urgente vs importante"],
            "base_score": 20,
            "weight": 14
        },
        {
            "archetype": SpatialArchetype.BOARD,
            "name": "Tablero de Flujo (Kanban / Scrum / Pipeline de Ventas)",
            "keywords": ["kanban", "scrum", "board", "tablero", "backlog", "sprint", "wip", "pipeline de ventas", "leads", "cards", "tareas", "work in progress", "to do", "en progreso", "done", "qa", "review"],
            "base_score": 20,
            "weight": 14
        },
        {
            "archetype": SpatialArchetype.FLUJO,
            "name": "Flujo de Proceso (User Journey / SOP / Swimlanes Paso a Paso)",
            "keywords": ["user journey", "journey", "sop", "swimlane", "paso a paso", "proceso", "carriles", "cliente", "experiencia", "onboarding", "checkout flow", "etapas", "comensal", "sala", "roles", "secuencial"],
            "base_score": 20,
            "weight": 14
        },
        {
            "archetype": SpatialArchetype.TIMELINE,
            "name": "Línea Temporal (Roadmaps / Cronogramas / Gantt / Milestones)",
            "keywords": ["timeline", "roadmap", "cronograma", "gantt", "hitos", "q1", "q2", "q3", "q4", "fases", "fechas", "calendario", "milestones", "entregables", "trimestre", "largo plazo", "evolucion temporal"],
            "base_score": 20,
            "weight": 14
        },
        {
            "archetype": SpatialArchetype.RED,
            "name": "Red de Infraestructura (Cloud / Microservicios / Sistemas RAG / Malla)",
            "keywords": ["arquitectura", "cloud", "microservicios", "rag", "malla", "mesh", "vpc", "aws", "k8s", "servidores", "red", "infraestructura", "database", "postgres", "kafka", "ingress", "waf", "zero trust", "saga"],
            "base_score": 25,
            "weight": 12
        },
        {
            "archetype": SpatialArchetype.DASHBOARD,
            "name": "Dashboard Ejecutivo (KPIs / Métricas Financieras / Cockpit Operativo)",
            "keywords": ["dashboard", "kpis", "metricas", "financieras", "cockpit", "rendimiento", "sla", "qps", "latencia", "panel de control", "mrr", "churn", "ingresos", "monitoreo", "analytics"],
            "base_score": 20,
            "weight": 14
        },
        {
            "archetype": SpatialArchetype.CEREBRO,
            "name": "Cerebro Central (Mind Maps Radiales / Hub & Spoke / Mapas de Empatía)",
            "keywords": ["cerebro", "mind map", "mapa mental", "mapa de empatia", "empatia", "radial", "hub and spoke", "hub & spoke", "nucleo central", "satelites", "ecosistema central", "brain", "ideas radiales"],
            "base_score": 20,
            "weight": 14
        },
        {
            "archetype": SpatialArchetype.ARBOL,
            "name": "Árbol Jerárquico (Organigramas / Taxonomías / Desglose WBS)",
            "keywords": ["arbol", "tree", "organigrama", "jerarquia", "taxonomia", "wbs", "desglose", "ceo", "directorio", "estructura piramidal", "decision tree", "niveles descendentes", "departamentos"],
            "base_score": 20,
            "weight": 14
        },
        {
            "archetype": SpatialArchetype.STORYBOARD,
            "name": "Storyboard Narrativo (Presentaciones tipo Slides / Pitch Deck)",
            "keywords": ["storyboard", "slides", "presentacion", "pitch", "deck", "marcos", "diapositivas", "narrativa", "historia tecnica", "pitch deck", "diapositiva", "executive story", "takeaways"],
            "base_score": 20,
            "weight": 14
        }
    ]

    @classmethod
    def classify_prompt(cls, prompt: str) -> SpatialArchetype:
        """Clasifica de manera determinista un prompt en el Arquetipo Canónico más adecuado."""
        recs = cls.rank_archetypes(prompt)
        return recs[0].archetype if recs else SpatialArchetype.RED

    @classmethod
    def rank_archetypes(cls, unstructured_prompt: str) -> List[ArchetypeRecommendation]:
        """Evalúa un prompt arbitrario y clasifica los 9 arquetipos por relevancia y confianza."""
        p_low = unstructured_prompt.lower()
        results = []

        for rule in cls.CANONICAL_RULES:
            match_count = sum(1 for kw in rule["keywords"] if kw in p_low)
            confidence = min(99, rule["base_score"] + match_count * rule["weight"]) if match_count > 0 else max(10, rule["base_score"] - 10)
            
            rationale_parts = [kw for kw in rule["keywords"] if kw in p_low]
            rationale = f"Detectado por presencia de: {', '.join(rationale_parts[:4])}" if rationale_parts else "Clasificación base de dominio"

            results.append(ArchetypeRecommendation(
                archetype=rule["archetype"],
                name=rule["name"],
                confidence=confidence,
                rationale=rationale
            ))

        results.sort(key=lambda r: r.confidence, reverse=True)
        if results:
            results[0].is_primary = True
        return results
