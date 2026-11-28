"""
Sketion Semantic Structural Retrieval Engine (v11.0)
Recupera las composiciones de referencia más afines a partir de un prompt o ContentModel,
y extrae entidades y relaciones reales de prompts en lenguaje natural sin falsos matches de subcadenas.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple
import re

from .reference_compositions import REFERENCE_COMPOSITIONS, ReferenceComposition
from .content_model import ContentModel
from composition.composition_patterns import CompositionPattern, CompositionPatternRegistry


_STOPWORDS = {
    "de", "del", "la", "las", "el", "los", "y", "e", "o", "u", "en", "con", "para",
    "por", "un", "una", "unos", "unas", "al", "se", "su", "sus", "que", "como",
    "sin", "sobre", "entre", "hacia", "desde", "hasta", "mas", "pero", "este", "esta",
    "the", "and", "of", "to", "a", "an", "in", "on", "for", "with", "by", "from",
    "as", "is", "are", "or", "into", "via", "app", "sistema", "plataforma", "diagrama",
    "arquitectura", "flujo", "disenar", "diseñar", "crear", "generar", "integral"
}


def extract_prompt_entities(prompt: str, max_entities: int = 12) -> List[Dict[str, Any]]:
    """
    Extrae entidades técnicas o de negocio reales desde un prompt en lenguaje natural,
    infiriendo su rol semántico (actor, security, database, stream, service).
    """
    if not prompt or not isinstance(prompt, str):
        return []

    clean = prompt.strip()
    # Si hay un encabezado descriptivo previo a ": " (sin comas antes), extraer directamente la enumeración posterior
    head_body = clean.split(": ", 1)
    if len(head_body) == 2 and "," not in head_body[0] and "://" not in head_body[0] and len(head_body[1].strip()) >= 4:
        clean = head_body[1].strip()
    # Normalizar conectores de flujo y viñetas en separadores claros
    normalized = re.sub(r"\s*(?:->|➔|=>|—|\||;|\n)+\s*", " | ", clean)
    # Separar comas y conjunciones cuando actúan como enumeración (incl. "vs")
    parts = re.split(r"\s*\|\s*|,\s*|\s+\bvs\.?\b\s+|\s+\by\b\s+|\s+\be\b\s+|\s+\band\b\s+|\s+\bcon\b\s+", normalized, flags=re.IGNORECASE)
    # Si es un prompt lineal corto ("desde X hasta Y" / "de X a Y" / "hacia Y"), dividir también sus etapas
    if len(parts) <= 2:
        expanded: List[str] = []
        for p_item in parts:
            sub_parts = re.split(r"\s+\bdesde\b\s+|\s+\bhasta\b\s+|\s+\bhacia\b\s+", p_item, flags=re.IGNORECASE)
            expanded.extend(sub_parts)
        parts = expanded

    # Prefijos verbales introductorios a limpiar en el primer fragmento
    lead_strip = re.compile(
        r"^(?:diseñar|disenar|crear|generar|construir|arquitectura|diagrama|sistema|plataforma|pipeline|embudo|organigrama|flujo)\s+(?:(?:de|del|para|sobre|un|una|el|la)\b\s*)?",
        flags=re.IGNORECASE,
    )

    def _has_kw(txt: str, kws: List[str]) -> bool:
        return any(re.search(rf"(?<![\w]){re.escape(k)}(?![\w])", txt) for k in kws)

    entities: List[Dict[str, Any]] = []
    seen = set()

    for idx, raw_part in enumerate(parts):
        part = raw_part.strip(" .:-•▸▪[]()")
        if idx == 0:
            if ":" in raw_part:
                after_colon = raw_part.split(":", 1)[1].strip(" .:-")
                if len(after_colon) >= 2:
                    part = after_colon
            part = lead_strip.sub("", part).strip(" .:-")

        if not part or len(part) < 3:
            continue
        words = [w for w in re.findall(r"[\w\-\.]+", part) if w.lower() not in _STOPWORDS]
        if not words:
            continue

        if len(part) > 46:
            cap_phrases = re.findall(r"(?:[A-ZÁÉÍÓÚÑ][a-zA-Z0-9ÁÉÍÓÚÑáéíóúñ\-\./]+(?:\s+[A-Z0-9][a-zA-Z0-9ÁÉÍÓÚÑáéíóúñ\-\./]*){0,3})", part)
            if cap_phrases:
                part = " ".join(cap_phrases[:2])[:46].strip()
            else:
                part = " ".join(words[:4])[:46].strip()

        key = part.lower()
        if key in seen or key in _STOPWORDS:
            continue
        seen.add(key)

        low = part.lower()
        role = "service"
        if _has_kw(low, ["db", "sql", "postgres", "postgresql", "aurora", "mysql", "mongo", "redis", "milvus", "vector", "almacen", "datos", "historia clinica", "historia clínica", "respaldo", "backup", "backups", "ledger", "pacs", "minio", "s3"]):
            role = "database"
        elif _has_kw(low, ["kafka", "bus", "cola", "queue", "stream", "event", "evento", "mqtt", "rabbitmq", "hl7", "mirth", "alerta"]):
            role = "stream"
        elif _has_kw(low, ["waf", "auth", "oidc", "iam", "rbac", "security", "seguridad", "firewall", "vault", "hipaa", "ley 1581", "zero-trust", "guardrail", "cifrado", "auditoria", "auditoría"]):
            role = "security"
        elif _has_kw(low, ["usuario", "cliente", "paciente", "portal", "app", "movil", "móvil", "web", "decano", "aseguradora", "comensal", "actor", "lead", "mql", "finca", "cafeteria", "cafetería", "tienda"]):
            role = "actor"

        role_desc = {
            "actor": "Canal / Actor externo",
            "security": "Perímetro y control normativo",
            "database": "Persistencia y almacenamiento",
            "stream": "Bus de mensajería y eventos",
            "service": "Módulo de lógica y operación",
        }[role]

        entities.append({
            "label": part,
            "role": role,
            "description": role_desc,
            "is_hero": False,
        })
        if len(entities) >= max_entities:
            break

    # Marcar un componente Hero (preferir core/service central)
    if entities:
        hero_idx = next((i for i, e in enumerate(entities) if e["role"] == "service"), len(entities) // 2)
        entities[hero_idx]["is_hero"] = True

    return entities


@dataclass
class RetrievalResult:
    matched_references: List[ReferenceComposition]
    recommended_pattern: CompositionPattern
    recommended_layout: str
    suggested_primitives: List[str]
    suggested_connectors: List[str]
    complexity: str
    tokens_saved_ratio: float = 0.85  # Ahorro de tokens al enviar solo esquema relevante


class SemanticRetrievalEngine:
    """Motor de búsqueda semántica estructural optimizado para bajo consumo de tokens."""

    @classmethod
    def match(cls, query_or_content: str, domain_hint: Optional[str] = None) -> RetrievalResult:
        """Encuentra los arquetipos estructurales óptimos con matching estricto por palabra completa."""
        q = query_or_content.lower()
        raw_words = re.findall(r"\w+", q)
        words = [w for w in raw_words if len(w) >= 3 and w not in _STOPWORDS]
        word_set = set(words)

        scored_candidates: List[Tuple[int, ReferenceComposition]] = []
        for ref in REFERENCE_COMPOSITIONS:
            score = 0
            # 1. Coincidencia estricta de dominio
            if domain_hint and ref.domain == domain_hint.lower():
                score += 35
            elif ref.domain in word_set:
                score += 15

            # 2. Coincidencia estricta por límite de palabra (sin subcadenas espurias como 'de'/'ia')
            for kw in ref.keywords:
                kw_low = kw.lower().strip()
                if not kw_low:
                    continue
                if re.search(rf"(?<![\w]){re.escape(kw_low)}(?![\w])", q):
                    score += 25
                else:
                    kw_tokens = [t for t in re.findall(r"\w+", kw_low) if len(t) >= 4 and t not in _STOPWORDS]
                    if any(w in kw_tokens for w in word_set):
                        score += 10

            scored_candidates.append((score, ref))

        scored_candidates.sort(key=lambda x: x[0], reverse=True)
        best_score, best_ref = scored_candidates[0]
        top_matches = [ref for _, ref in scored_candidates[:3]]

        if best_score == 0:
            if any(k in q for k in ["organigrama", "jerarquia", "jerarquía", "facultad", "rectoria", "rectoría", "arbol", "árbol", "taxonomia", "taxonomía"]):
                rec_pattern = CompositionPattern.HIERARCHICAL_TREE
                rec_layout = "tree"
            elif any(k in q for k in ["embudo", "funnel", "pipeline", "etapas", "pasos", "secuencia", "fases"]):
                rec_pattern = CompositionPattern.PIPELINE_FLOW
                rec_layout = "timeline"
            elif any(k in q for k in ["vs", "versus", "comparativa", "antes", "despues", "después", "duelo"]):
                rec_pattern = CompositionPattern.DUAL_SPLIT
                rec_layout = "hierarchical"
            elif any(k in q for k in ["matriz", "cuadrante", "bcg", "swot", "foda"]):
                rec_pattern = CompositionPattern.MATRIX_2X2
                rec_layout = "matrix"
            elif any(k in q for k in ["carril", "swimlane", "proceso", "actores"]):
                rec_pattern = CompositionPattern.SWIMLANE_PROCESS
                rec_layout = "swimlane"
            elif any(k in q for k in ["hub", "ecosistema", "radar", "satelite", "satélite"]):
                rec_pattern = CompositionPattern.RADIAL_HUB
                rec_layout = "radial"
            else:
                rec_pattern = CompositionPattern.LAYERED_ARCHITECTURE
                rec_layout = "layered"
            fallback_ref = next(
                (r for r in REFERENCE_COMPOSITIONS if r.pattern == rec_pattern.value),
                REFERENCE_COMPOSITIONS[2],
            )
            return RetrievalResult(
                matched_references=[fallback_ref],
                recommended_pattern=rec_pattern,
                recommended_layout=rec_layout,
                suggested_primitives=list(dict.fromkeys(fallback_ref.sample_nodes)),
                suggested_connectors=list(dict.fromkeys(fallback_ref.sample_connectors)),
                complexity=fallback_ref.complexity,
            )

        if not top_matches:
            top_matches = [REFERENCE_COMPOSITIONS[2]]
            best_ref = top_matches[0]
        try:
            rec_pattern = CompositionPattern(best_ref.pattern)
        except ValueError:
            rec_pattern = CompositionPattern.LAYERED_ARCHITECTURE

        # Preservar el orden determinista original en lugar de set() aleatorio
        primitives = list(dict.fromkeys(best_ref.sample_nodes))
        connectors = list(dict.fromkeys(best_ref.sample_connectors))

        return RetrievalResult(
            matched_references=top_matches,
            recommended_pattern=rec_pattern,
            recommended_layout=best_ref.layout_type,
            suggested_primitives=primitives,
            suggested_connectors=connectors,
            complexity=best_ref.complexity
        )
