"""
Sketion — Unified Diagram Design Engine (Production SDK v10.0 GA)
API unificada de nivel de producto para generación autónoma de diagramas de arquitectura.

Uso rápido:
    import sketion

    # 1. Renderizar con inteligencia autónoma
    result = sketion.render(
        payload={
            "title": "Fintech Settlement Platform",
            "layers": [
                {"name": "Adquisición", "entities": [{"label": "Cloudflare WAF", "role": "security"}]},
                {"name": "Core", "entities": [{"label": "Payment Orchestrator", "role": "service", "is_hero": True}]}
            ]
        },
        audience="engineer",
        archetype="layered",
        aspect_ratio="16:9"
    )

    # 2. Explicabilidad y métricas
    print(result.explain())

    # 3. Exportación multiformato
    result.export("diagram.excalidraw")
    result.export("diagram.svg", format="svg")
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional, List, Union
import os

from visual_intelligence.visual_matrix import VisualMatrixEngine, SpatialArchetype
from visual_intelligence.visual_types_27 import VisualTypes27Engine, VisualType27
from visual_intelligence.archetypes_v12 import AdvancedArchetypesV12Engine
from visual_intelligence.visual_composition import VisualCompositionEngine, VisualEntitySpec
from visual_intelligence.brand_registry import BrandRegistry
from visual_intelligence.iconography import SemanticIconRegistry
from visual_intelligence.visual_language import VisualLanguageEngine, VisualLanguageDialect
from render.aspect_ratio import AspectRatioAdapter, AspectRatioType
from render.excalidraw_builder import ExcalidrawScene, place_reset, place
from render.excalidraw_library import ExcalidrawLibraryManager, ExcalidrawLibraryItem
from render.remote_assets import RemoteAssetResolver
from design.consistency import VisualConsistencyEngine, ConsistencyReport
from validation.validator import validate_scene
from validation.failure_taxonomy import FailureMode, FailureAuditor, DesignAdvantageScore
from validation.human_eval_viewer import generate_viewer_html
from export import export_scene, MermaidExporter, PNGExporter, PPTXExporter, VectorPDFExporter, export_dual_theme
from .explainability import DesignDecisionTrace

from layout.ports import PortManager, PortPosition, PortDirection, NodeBoundary, PortSpec
from layout.manhattan_router import ManhattanRouter, RoutingContext, RoutedPath
from layout.layout_solver import LayoutSolver, LayoutAlgorithm, LayoutNode, LayoutEdge
from semantic.content_model import ContentModel, SystemNodeType, RelationshipType, ActorSpec, SystemNodeSpec, RelationshipSpec, MetricSpec
from semantic.reference_compositions import REFERENCE_COMPOSITIONS, ReferenceComposition
from semantic.retrieval import SemanticRetrievalEngine, RetrievalResult, extract_prompt_entities
from composition.composition_patterns import CompositionPattern, CompositionPatternRegistry
from composition.diversity_judge import DiversityJudge, DiversityScoreReport
from composition.narrative_composer import NarrativeComposer, NarrativeBoard, NarrativeSection
from composition.storyboard_composer import StoryboardComposer, StoryboardDeck, StoryboardPage
from composition.archetype_fitness import CompositionIntelligenceEngine, ArchetypeRecommendation
from design.theme_engine import ThemeEngine, VisualStyleType, StyleIntent, SemanticColorRole, VisualDensity, VisualPersonality, StyleDefinition
from adapters import AdapterResult, parse_source, render_from_source as from_source

__version__ = "13.0.0"
__all__ = [
    "render",
    "validate",
    "export",
    "SketionResult",
    "ExcalidrawScene",
    "SpatialArchetype",
    "VisualType27",
    "AspectRatioType",
    "VisualLanguageDialect",
    "BrandRegistry",
    "SemanticIconRegistry",
    "VisualCompositionEngine",
    "VisualMatrixEngine",
    "VisualTypes27Engine",
    "DesignDecisionTrace",
    # ── Sketion 11.0 Exports ──
    "compose",
    "SketionCompositionResult",
    "ContentModel",
    "SystemNodeType",
    "RelationshipType",
    "LayoutSolver",
    "LayoutAlgorithm",
    "ManhattanRouter",
    "PortManager",
    "PortPosition",
    "CompositionPattern",
    "CompositionPatternRegistry",
    "DiversityJudge",
    "DiversityScoreReport",
    "SemanticCompositionEvaluator",
    "SemanticCompositionReport",
    "PatternAuthenticityEvaluator",
    "AuthenticityReport",
    "ThemeEngine",
    "VisualStyleType",
    "StyleIntent",
    "SemanticRetrievalEngine",
    "REFERENCE_COMPOSITIONS",
    "NarrativeComposer",
    "NarrativeBoard",
    "RemoteAssetResolver",
    "from_source",
    "parse_source",
    "AdapterResult",
    "AdvancedArchetypesV12Engine",
    "StoryboardComposer",
    "StoryboardDeck",
    "StoryboardPage",
    "MermaidExporter",
    "VectorPDFExporter",
    "PNGExporter",
    "PPTXExporter",
    "export_dual_theme",
    "FailureMode",
    "FailureAuditor",
    "DesignAdvantageScore",
    "generate_viewer_html",
]


@dataclass
class SketionResult:
    """Objeto de resultado estructurado del motor de Sketion."""
    scene: ExcalidrawScene
    title: str
    trace: DesignDecisionTrace
    consistency: ConsistencyReport
    output_path: Optional[str] = None

    @property
    def vcs_score(self) -> float:
        return self.consistency.vcs_score

    @property
    def elements(self) -> List[Dict[str, Any]]:
        """Acceso directo a la lista de elementos vectoriales de la escena."""
        return self.scene.elements

    @property
    def elements_count(self) -> int:
        """Cantidad total de elementos en la escena."""
        return len(self.scene.elements)

    def to_dict(self) -> Dict[str, Any]:
        return self.scene.to_dict()

    def explain(self) -> str:
        """Devuelve el reporte estructurado de explicabilidad de decisiones de diseño."""
        return self.trace.to_markdown()

    def export(self, path: str, format: str = "auto") -> str:
        """Exporta el diagrama a .excalidraw, .svg, .miro.json, .png, .pdf o .mmd (Mermaid)."""
        if format == "auto":
            ext = os.path.splitext(path)[1].lower()
            if "miro" in path.lower() or ext == ".miro":
                fmt = "miro"
            elif ext in (".svg", ".png", ".pdf", ".pptx", ".mmd", ".mermaid"):
                fmt = ext.lstrip(".")
            else:
                fmt = "excalidraw"
        else:
            fmt = format
        return export_scene(self.scene, path, format=fmt)

    def export_to(self, path: str, format: str = "auto") -> str:
        """Alias para export()."""
        return self.export(path, format=format)

    def to_json(self) -> str:
        """Serializa la escena a JSON string."""
        import json
        return json.dumps(self.scene.to_dict(), indent=2)


def render(payload: Optional[Dict[str, Any]] = None,
           archetype: Union[str, SpatialArchetype] = "auto",
           aspect_ratio: Union[str, AspectRatioType] = AspectRatioType.WIDESCREEN_16_9,
           audience: str = "engineer",
           title: Optional[str] = None,
           diagram_title: Optional[str] = None,
           output: Optional[str] = None,
           roughness: int = 0,
           bg_color: Optional[str] = None,
           **kwargs) -> SketionResult:
    """
    Función de renderizado principal del SDK de Sketion v11.0:
    - Resuelve autónomamente el arquetipo espacial (los 9 canónicos: matriz, board, flujo, timeline, red, dashboard, cerebro, arbol, storyboard).
    - Aplica el lenguaje visual contextual según la audiencia.
    - Ajusta la proporción geométrica (16:9, 4:3, 1:1, 3:4, AUTO).
    - Aplica tokens de diseño formales, marcas e iconografía vectorial pura.
    - Devuelve un SketionResult con escena, explicabilidad y exportador.
    """
    p = payload or {}
    raw_prompt = str(p.get("prompt", "") or "").strip() if isinstance(p, dict) else ""
    derived_title = ""
    if raw_prompt:
        words = raw_prompt.replace("\n", " ").split()
        derived_title = " ".join(words[:7]).strip(" .,:;-")
        if len(derived_title) > 52:
            derived_title = derived_title[:49].rstrip(" ,.;:-") + "..."
        derived_title = derived_title.upper()
    effective_title = (
        title
        or diagram_title
        or (p.get("title") if isinstance(p, dict) else None)
        or derived_title
        or "SYSTEM ARCHITECTURE"
    )

    # 1. Resolver Lenguaje Visual & Tema
    theme = VisualLanguageEngine.resolve_theme(audience=audience, domain_hint=effective_title)
    final_bg = bg_color or theme.canvas_bg

    # 2. Selección Autónoma o Explícita del Tipo Visual
    is_27_type = False
    v27_enum = None
    v12_arch = None
    req_style = kwargs.get("style")

    if isinstance(archetype, str) and AdvancedArchetypesV12Engine.resolve_archetype_name(archetype):
        v12_arch = AdvancedArchetypesV12Engine.resolve_archetype_name(archetype)
        arch_rat = f"Arquetipo v12.2 '{v12_arch}' seleccionado explícitamente."
    elif isinstance(archetype, VisualType27):
        is_27_type = True
        v27_enum = archetype
        arch_rat = f"Tipo Canónico {v27_enum.value} seleccionado explícitamente."
    elif isinstance(archetype, str) and archetype.lower() != "auto":
        arch_clean = archetype.lower().strip().replace("-", "_").replace(" ", "_")
        # Priorizar los 9 arquetipos canónicos y sus alias matriciales explícitos,
        # pero permitir alcanzar VisualType27 (er_data_model, flowchart, architecture, etc.) antes del fallback genérico.
        canonical_priority = {
            "matriz", "board", "flujo", "red", "dashboard", "cerebro", "arbol", "storyboard",
            "layered", "pipeline", "radial_hub", "split_duel", "lean_canvas", "swot", "kanban", "scrum",
            "roadmap", "mind_map", "mindmap", "hub_spoke", "organigrama", "matrix", "flow", "network", "cloud"
        }
        if not (isinstance(p, dict) and (p.get("events") or p.get("milestones"))):
            canonical_priority.add("timeline")
        if arch_clean in canonical_priority:
            arch_enum = SpatialArchetype.resolve(arch_clean)
            is_27_type = False
            arch_rat = f"Arquetipo Canónico '{arch_enum.value}' seleccionado explícitamente."
        else:
            try:
                v27_enum = VisualType27(arch_clean)
                is_27_type = True
                arch_rat = f"Tipo Canónico {v27_enum.value} seleccionado explícitamente."
            except ValueError:
                if arch_clean.upper() in SpatialArchetype.__members__:
                    arch_enum = SpatialArchetype.resolve(arch_clean)
                    is_27_type = False
                    arch_rat = f"Arquetipo Canónico '{arch_enum.value}' seleccionado explícitamente."
                else:
                    v27_enum = VisualTypes27Engine.classify_intent(archetype)
                    is_27_type = True
                    arch_rat = f"Arquetipo clasificado en tipo canónico {v27_enum.value}."
    elif isinstance(archetype, SpatialArchetype):
        arch_enum = SpatialArchetype.resolve(archetype)
        is_27_type = False
        arch_rat = f"Arquetipo Canónico '{arch_enum.value}' seleccionado explícitamente."
    else:
        # Modo 'auto': Clasificación autónoma inteligente entre los 9 Arquetipos Canónicos
        txt = f"{effective_title} {p}".lower()
        rec = CompositionIntelligenceEngine.rank_archetypes(txt)
        top_rec = rec[0] if rec else None
        arch_enum = top_rec.archetype if top_rec else SpatialArchetype.RED
        is_27_type = False
        arch_rat = f"Clasificación autónoma: Arquetipo '{arch_enum.value.upper()}' ({top_rec.confidence}% confianza - {top_rec.rationale})."

    # 3. Resolver Proporción
    if isinstance(aspect_ratio, str):
        ratio_str = aspect_ratio.replace(":", "_").upper()
        if "16_9" in ratio_str:
            ratio_enum = AspectRatioType.WIDESCREEN_16_9
        elif "4_3" in ratio_str:
            ratio_enum = AspectRatioType.STANDARD_4_3
        elif "1_1" in ratio_str:
            ratio_enum = AspectRatioType.SQUARE_1_1
        elif "3_4" in ratio_str or "DOC" in ratio_str or "PORTRAIT" in ratio_str:
            ratio_enum = AspectRatioType.PORTRAIT_DOCUMENT
        else:
            ratio_enum = AspectRatioType.AUTO_CONTENT
    else:
        ratio_enum = aspect_ratio

    ratio_spec = AspectRatioAdapter.get_spec(ratio_enum)

    # 4. Construir Escena Excalidraw
    v12_palette = None
    if v12_arch is not None:
        if isinstance(req_style, VisualStyleType):
            st_v12 = req_style
        elif isinstance(req_style, str) and req_style.strip():
            st_map = {
                "blueprint": VisualStyleType.BLUEPRINT,
                "obsidian": VisualStyleType.OBSIDIAN, "noir": VisualStyleType.OBSIDIAN, "dark": VisualStyleType.OBSIDIAN,
                "mono": VisualStyleType.MONO, "minimal": VisualStyleType.MONO,
                "institutional": VisualStyleType.INSTITUTIONAL, "executive": VisualStyleType.INSTITUTIONAL,
                "tech": VisualStyleType.TECH, "engineering": VisualStyleType.ENGINEERING,
                "education": VisualStyleType.EDUCATION, "neutral": VisualStyleType.NEUTRAL,
            }
            st_v12 = st_map.get(req_style.strip().lower(), VisualStyleType.TECH)
        else:
            st_v12 = VisualStyleType.TECH
        v12_palette = ThemeEngine.get_palette(st_v12)
        final_bg = bg_color or v12_palette.background

    scene = ExcalidrawScene(roughness=roughness, bg_color=final_bg)
    if v12_arch is not None and st_v12 == VisualStyleType.MONO:
        scene.monochrome = True
    place_reset(max_row_w=3800, gap=140)

    fx, fy = place(ratio_spec.base_w, ratio_spec.base_h)
    
    if v12_arch is not None:
        fid = scene.add_frame(effective_title.upper(), fx, fy, ratio_spec.base_w, ratio_spec.base_h)
        AdvancedArchetypesV12Engine.render(
            scene, v12_arch, fx, fy, ratio_spec.base_w, ratio_spec.base_h,
            frame_id=fid, payload=p, title=effective_title, theme=v12_palette,
        )
        scene.auto_fit_frame(fid, padding=38.0)
    elif is_27_type and v27_enum:
        if v27_enum == VisualType27.ARCHITECTURE and (p.get("layers") or p.get("entities") or p.get("nodes")):
            VisualMatrixEngine.render_archetype(
                scene,
                archetype=SpatialArchetype.RED,
                title=effective_title,
                payload=p,
                fx=fx,
                fy=fy,
                target_w=ratio_spec.base_w,
                target_h=ratio_spec.base_h,
                theme=theme
            )
        else:
            fid = scene.add_frame(effective_title.upper(), fx, fy, ratio_spec.base_w, ratio_spec.base_h)
            VisualTypes27Engine.render_by_type(
                scene, v27_enum, fx, fy, ratio_spec.base_w, ratio_spec.base_h,
                frame_id=fid, payload=p, title=effective_title,
            )
            scene.auto_fit_frame(fid, padding=35.0)
    else:
        VisualMatrixEngine.render_archetype(
            scene,
            archetype=arch_enum,
            title=effective_title,
            payload=p,
            fx=fx,
            fy=fy,
            target_w=ratio_spec.base_w,
            target_h=ratio_spec.base_h,
            theme=theme
        )

    # 5. Exportar si se especificó ruta
    if output:
        ext = os.path.splitext(output)[1].lower()
        if "miro" in output.lower() or ext == ".miro":
            fmt = "miro"
        elif ext in (".svg", ".png", ".pdf", ".pptx", ".mmd", ".mermaid"):
            fmt = ext.lstrip(".")
        else:
            fmt = "excalidraw"
        export_scene(scene, output, format=fmt)

    # 6. Evaluar Consistencia
    consistency_rep = VisualConsistencyEngine.evaluate_scene(scene.to_dict())

    # 7. Identificar Marcas y Componente Hero
    all_labels = []
    hero_label = "Orchestrator Core"
    if "layers" in p and isinstance(p["layers"], list):
        for l in p["layers"]:
            if not isinstance(l, dict):
                continue
            for e in (l.get("entities") or l.get("nodes") or l.get("items") or []):
                lbl = e if isinstance(e, str) else str(e.get("label", e.get("name", "")))
                all_labels.append(lbl)
                if isinstance(e, dict) and e.get("is_hero"):
                    hero_label = lbl
    for list_key in ("steps", "entities", "tables", "actors", "states", "events", "milestones", "satellites"):
        items = p.get(list_key)
        if isinstance(items, list):
            for s in items:
                lbl = s if isinstance(s, str) else str(s.get("label") or s.get("name") or s.get("title") or "")
                if lbl and lbl not in all_labels:
                    all_labels.append(lbl)
                if isinstance(s, dict) and s.get("is_hero"):
                    hero_label = lbl
    for side_key in ("left", "right"):
        side = p.get(side_key)
        if isinstance(side, dict) and isinstance(side.get("items"), list):
            for s in side["items"]:
                lbl = s if isinstance(s, str) else str(s.get("label") or s.get("name") or s.get("title") or "")
                if lbl and lbl not in all_labels:
                    all_labels.append(lbl)

    matched_brands = []
    for lbl in all_labels:
        b = BrandRegistry.match_brand(lbl)
        if b and b.display_name not in matched_brands:
            matched_brands.append(b.display_name)

    selected_arch_str = v12_arch or (v27_enum.value if (is_27_type and v27_enum) else (arch_enum.value if 'arch_enum' in locals() else "layered"))

    # Medición real de colisiones espaciales para RDS en lugar de 0.0 fijo
    import copy
    from repair.spatial_repair import repair_spatial_collisions
    collision_repairs = repair_spatial_collisions(copy.deepcopy(scene.to_dict()))
    real_rds = round(float(len(collision_repairs)) * 2.0, 2)
    shape_count = sum(1 for e in scene.elements if e.get("type") in ("rectangle", "ellipse", "diamond"))

    trace = DesignDecisionTrace(
        title=effective_title,
        target_audience=audience.upper(),
        primary_objective=f"Representar arquitectura {selected_arch_str} con alta fidelidad y consistencia.",
        selected_archetype=selected_arch_str,
        archetype_rationale=arch_rat,
        hero_component=hero_label,
        hero_rationale="Componente central de orquestación transaccional con mayor relevancia de negocio.",
        visual_language=theme.dialect.value,
        aspect_ratio=ratio_enum.value,
        entity_count=len(all_labels) or shape_count,
        recognized_brands=matched_brands,
        vcs_score=consistency_rep.vcs_score,
        repair_dependency=real_rds
    )

    return SketionResult(
        scene=scene,
        title=effective_title,
        trace=trace,
        consistency=consistency_rep,
        output_path=output
    )


def validate(filepath: str):
    """Valida un diagrama generado contra las métricas de calidad de Sketion."""
    return validate_scene(filepath)


def export(scene_input: Union[Dict[str, Any], Any], output_path: str, format: str = "auto") -> str:
    """Exporta directamente una escena al formato indicado (.excalidraw, .svg, .miro.json, .png, .pdf, .mmd)."""
    if format == "auto":
        ext = os.path.splitext(output_path)[1].lower()
        if "miro" in output_path.lower() or ext == ".miro":
            fmt = "miro"
        elif ext in (".svg", ".png", ".pdf", ".pptx", ".mmd", ".mermaid"):
            fmt = ext.lstrip(".")
        else:
            fmt = "excalidraw"
    else:
        fmt = format
    return export_scene(scene_input, output_path, format=fmt)


from composition.pattern_authenticity import PatternAuthenticityEvaluator, AuthenticityReport
from composition.semantic_composition_score import SemanticCompositionEvaluator, SemanticCompositionReport
from repair.closed_loop import ClosedLoopRepairEngine, ClosedLoopReport


@dataclass
class SketionCompositionResult:
    """Resultado de la composición autónoma end-to-end de Sketion 11.0."""
    scene: ExcalidrawScene
    title: str
    pattern: CompositionPattern
    style: VisualStyleType
    content_model: ContentModel
    vcs_score: float
    scs_score: float
    vds_score: float
    pas_score: float
    scs_report: SemanticCompositionReport
    pas_report: AuthenticityReport
    loop_report: ClosedLoopReport

    def explain(self) -> str:
        """Reporte unificado de explicabilidad técnica y métricas de calidad."""
        lines = [
            f"# EXPLICABILIDAD DE COMPOSICIÓN: {self.title}",
            f"* **Patrón Seleccionado:** `{self.pattern.value}`",
            f"* **Estilo Visual:** `{self.style.value}`",
            f"* **VCS (Consistencia Visual):** {self.vcs_score:.1f} / 100",
            f"* **SCS (Ajuste Semántico):** {self.scs_score:.1f} / 100",
            f"* **VDS (Diversidad Visual):** {self.vds_score:.1f} / 100",
            f"* **PAS (Autenticidad Estructural):** {self.pas_score:.1f} / 100",
            "\n---\n",
            self.scs_report.to_markdown(),
            "\n---\n",
            self.pas_report.to_markdown(),
            "\n---\n",
            self.loop_report.to_markdown()
        ]
        return "\n".join(lines)

    def export(self, filepath: str, format: str = "auto") -> str:
        if format == "auto":
            ext = os.path.splitext(filepath)[1].lower()
            fmt = "svg" if ext == ".svg" else "excalidraw"
        else:
            fmt = format
        return export_scene(self.scene, filepath, format=fmt)


def compose(prompt: str,
            domain_hint: Optional[str] = None,
            style: Union[str, VisualStyleType] = VisualStyleType.EDITORIAL,
            frame_width: float = 1440.0,
            frame_height: float = 900.0) -> SketionCompositionResult:
    """
    Pipeline autónomo de composición visual de Sketion 11.0 GA:
    1. Retrieval Semántico Estructural (Bajo consumo de tokens)
    2. Construcción del ContentModel desacoplado
    3. Selección del Patrón Estructural Óptimo
    4. Evaluación de Adecuación Conceptual (SCS)
    5. Renderizado mediante la Firma Geométrica Auténtica del Patrón
    6. Closed-Loop Validation & Autonomous Repair (VCS >= 95.0)
    7. Verificación de Autenticidad de Patrón (PAS)
    """
    # 1. Recuperador Semántico
    retrieval = SemanticRetrievalEngine.match(prompt, domain_hint=domain_hint)
    pat = retrieval.recommended_pattern

    # 2. Resolver Estilo
    if isinstance(style, str):
        try:
            st_enum = VisualStyleType(style.lower())
        except ValueError:
            st_enum = VisualStyleType.EDITORIAL
    else:
        st_enum = style

    # 3. Construir ContentModel con extracción real de entidades y relaciones del prompt
    dom = domain_hint or (retrieval.matched_references[0].domain if retrieval.matched_references else "software")
    clean_title = prompt.strip().splitlines()[0][:72] if prompt.strip() else "Sketion Diagram"
    cm = ContentModel(title=clean_title, goal=prompt, domain=dom, composition_pattern_hint=pat.value)

    extracted = extract_prompt_entities(prompt, max_entities=16)
    role_to_node_type = {
        "database": SystemNodeType.DATABASE,
        "stream": SystemNodeType.QUEUE,
        "security": SystemNodeType.SECURITY_GATE,
        "actor": SystemNodeType.ACTOR,
        "service": SystemNodeType.SERVICE,
    }
    if len(extracted) >= 2:
        for i, ent in enumerate(extracted):
            nt = role_to_node_type.get(ent["role"], SystemNodeType.SERVICE)
            cm.systems.append(SystemNodeSpec(
                id=f"node_{i}",
                label=ent["label"],
                node_type=nt,
                description=ent["description"],
                layer_index=i,
                is_hero=bool(ent.get("is_hero", False)),
            ))
        for i in range(len(cm.systems) - 1):
            cm.relationships.append(RelationshipSpec(
                source_id=cm.systems[i].id,
                target_id=cm.systems[i + 1].id,
                label="flow",
                relation_type=RelationshipType.SYNC,
            ))
    else:
        sample_nodes = retrieval.suggested_primitives or ["Cliente / Usuario", "API Gateway", "Core Orchestrator", "Storage Database"]
        for i, s_label in enumerate(sample_nodes):
            cm.systems.append(SystemNodeSpec(id=f"node_{i}", label=s_label, layer_index=i, is_hero=(i == 1 or i == 2)))
        for i in range(len(cm.systems) - 1):
            cm.relationships.append(RelationshipSpec(
                source_id=cm.systems[i].id,
                target_id=cm.systems[i + 1].id,
                label="flow",
                relation_type=RelationshipType.SYNC,
            ))

    # 4. Evaluar SCS
    scs_rep = SemanticCompositionEvaluator.evaluate(pat, cm)

    # 5. Renderizar Escena
    palette = ThemeEngine.get_palette(st_enum)
    scene = ExcalidrawScene(bg_color=palette.background)
    scene.monochrome = (st_enum == VisualStyleType.MONO)
    fid = scene.add_frame(cm.title, 0.0, 0.0, frame_width, frame_height)
    CompositionPatternRegistry.render_pattern(pat, cm, scene, frame_id=fid, style=st_enum)

    # 6. Closed Loop Repair & Certification
    cert_scene, loop_rep = ClosedLoopRepairEngine.execute_closed_loop(scene)

    # 7. Evaluar PAS y VDS con métricas reales de la escena
    scene_dict = cert_scene.to_dict()
    pas_rep = PatternAuthenticityEvaluator.evaluate(pat, scene_dict)
    elems = scene_dict.get("elements", [])
    real_rects = [e for e in elems if e.get("type") == "rectangle" and float(e.get("height", 0)) > 25.0]
    real_ellipses = [e for e in elems if e.get("type") == "ellipse"]
    real_diamonds = [e for e in elems if e.get("type") == "diamond"]
    real_images = [e for e in elems if e.get("type") == "image"]
    real_connectors = [e for e in elems if e.get("type") in ("arrow", "line")]
    total_shapes = max(1, len(real_rects) + len(real_ellipses) + len(real_diamonds))
    prim_types = sum([
        1 if real_rects else 0,
        1 if real_ellipses else 0,
        1 if real_diamonds else 0,
        1 if real_images else 0,
        1 if real_connectors else 0,
    ])
    vds_rep = DiversityJudge.evaluate(pat, cm, cert_scene, len(real_rects), total_shapes, len(real_connectors), max(1, prim_types))

    return SketionCompositionResult(
        scene=cert_scene,
        title=cm.title,
        pattern=pat,
        style=st_enum,
        content_model=cm,
        vcs_score=loop_rep.final_vcs,
        scs_score=scs_rep.scs_score,
        vds_score=vds_rep.vds_overall,
        pas_score=pas_rep.authenticity_score,
        scs_report=scs_rep,
        pas_report=pas_rep,
        loop_report=loop_rep
    )
