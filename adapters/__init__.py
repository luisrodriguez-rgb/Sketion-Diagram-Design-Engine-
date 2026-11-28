"""
Sketion Real Input Adapters Facade (v12.1 — "Trae tus Datos")

Convierte artefactos reales de ingeniería y negocio directamente en diagramas Sketion:
  - SQL DDL (.sql) -> ER_DATA_MODEL
  - Prisma Schema (.prisma) -> ER_DATA_MODEL
  - Docker Compose (docker-compose.yml) -> Topología polimórfica LayoutSolver
  - Kubernetes Manifests (.yaml multi-doc) -> Topología K8s
  - OpenAPI 3.x / Swagger 2.0 (.json / .yaml) -> Topología de API
  - Markdown (.md tablas o esquemas # / bullets) -> Tree / Gantt / Quadrant / Radar / Value Chain
  - CSV (.csv tabular) -> Gantt / Quadrant / Radar / Value Chain / Tree
  - Repositorio local (directorio) -> Mapa AST de paquetes y dependencias Python
"""

import os
import re
import textwrap
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union

from design.consistency import VisualConsistencyEngine
from design.theme_engine import ThemeEngine, VisualStyleType
from export import export_scene
from layout.layout_solver import LayoutAlgorithm, LayoutSolver
from render.excalidraw_builder import ExcalidrawScene
from visual_intelligence.brand_registry import BrandRegistry

from .infra_adapter import parse_docker_compose, parse_kubernetes_yaml, parse_openapi
from .notes_adapter import parse_meeting_notes
from .repo_scanner_adapter import scan_repository
from .sql_prisma_adapter import parse_prisma_schema, parse_sql_ddl
from .tabular_markdown_adapter import parse_csv, parse_markdown
from .terraform_adapter import parse_terraform_hcl


_STYLE_LOOKUP: Dict[str, VisualStyleType] = {
    "neutral": VisualStyleType.NEUTRAL,
    "editorial": VisualStyleType.EDITORIAL,
    "institutional": VisualStyleType.INSTITUTIONAL,
    "executive": VisualStyleType.EXECUTIVE,
    "tech": VisualStyleType.TECH,
    "technical": VisualStyleType.TECHNICAL,
    "engineering": VisualStyleType.ENGINEERING,
    "education": VisualStyleType.EDUCATION,
    "academic": VisualStyleType.ACADEMIC,
    "mono": VisualStyleType.MONO,
    "minimal": VisualStyleType.MINIMAL,
    "blueprint": VisualStyleType.BLUEPRINT,
    "obsidian": VisualStyleType.OBSIDIAN,
    "noir": VisualStyleType.OBSIDIAN,
    "dark": VisualStyleType.OBSIDIAN,
}


@dataclass
class AdapterResult:
    """Resultado normalizado de un adaptador de entrada real."""
    source_type: str
    title: str
    archetype: str
    payload: Dict[str, Any] = field(default_factory=dict)
    nodes: List[Dict[str, Any]] = field(default_factory=list)
    edges: List[Dict[str, Any]] = field(default_factory=list)
    summary: str = ""


def _resolve_style(style: Union[str, VisualStyleType]) -> VisualStyleType:
    if isinstance(style, VisualStyleType):
        return style
    key = str(style or "tech").strip().lower()
    if key in _STYLE_LOOKUP:
        return _STYLE_LOOKUP[key]
    try:
        return VisualStyleType(key)
    except ValueError:
        return VisualStyleType.TECH


def detect_source_type(content: str, is_dir: bool = False, filename: str = "") -> str:
    """Detecta automáticamente el formato de entrada desde ruta, extensión o contenido."""
    if is_dir:
        return "repo"

    fname_low = os.path.basename(filename or "").lower()
    ext = os.path.splitext(fname_low)[1]
    txt = (content or "").strip()

    if ext == ".tf" or re.search(r'(?m)^\s*(?:resource|data)\s+"[^"]+"\s+"[^"]+"\s*\{', txt) or re.search(r'(?m)^\s*module\s+"[^"]+"\s*\{', txt):
        return "terraform"
    if ext == ".sql" or re.search(r"\bCREATE\s+(?:TEMP(?:ORARY)?\s+)?TABLE\b", txt, flags=re.IGNORECASE):
        return "sql"
    if ext == ".prisma" or re.search(r"(?m)^\s*model\s+[A-Za-z_]\w*\s*\{", txt):
        return "prisma"
    if "docker-compose" in fname_low or "compose.y" in fname_low:
        return "docker_compose"
    if re.search(r'"(?:openapi|swagger)"\s*:', txt) or re.search(r"(?m)^\s*(?:openapi|swagger)\s*:", txt):
        return "openapi"
    if re.search(r"(?m)^\s*apiVersion\s*:", txt) and re.search(r"(?m)^\s*kind\s*:", txt):
        return "kubernetes"
    if re.search(r"(?m)^\s*services\s*:", txt) and ("image:" in txt or "build:" in txt or "ports:" in txt):
        return "docker_compose"
    if ext == ".csv":
        return "csv"
    if ext in (".md", ".markdown"):
        return "markdown"

    # Heurística de texto sin extensión
    lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
    if ext == ".txt" or re.search(r"(?im)^(?:reuni[oó]n|acta|minuta|meeting|semana\s+\d|fase\s+\d)\s*[:\-]", txt):
        return "notes"
    role_hits = sum(1 for ln in lines if re.match(r"^(?:[-*•]\s*|\d+[.)]\s*)?[A-Za-zÁÉÍÓÚÑáéíóúñ][A-Za-zÁÉÍÓÚÑáéíóúñ0-9 /&\-]{1,22}\s*:\s*\S+", ln))
    if role_hits >= 3 and not any(ln.startswith("|") for ln in lines):
        return "notes"
    if len(lines) >= 2 and "," in lines[0] and "," in lines[1] and not lines[0].startswith(("#", "|", "{")):
        return "csv"
    return "markdown"


def parse_source(source: str, source_type: str = "auto", title: Optional[str] = None) -> AdapterResult:
    """
    Parsea una ruta (archivo o carpeta) o texto crudo en un `AdapterResult` estructurado.
    """
    raw_src = str(source or "")
    src = raw_src.strip()
    is_dir = os.path.isdir(src)
    is_file = (not is_dir) and os.path.isfile(src)
    content = ""
    filename = src if (is_file or is_dir) else ""

    if is_file:
        with open(src, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
    elif not is_dir:
        content = textwrap.dedent(raw_src).strip()

    resolved_type = source_type.lower().strip() if source_type and source_type.lower() != "auto" else detect_source_type(content, is_dir=is_dir, filename=filename)

    if resolved_type == "repo":
        repo_target = src if is_dir else "."
        data = scan_repository(repo_target, title=title)
        return AdapterResult(
            source_type="repo",
            title=data["title"],
            archetype="repo_ast_map",
            nodes=data["nodes"],
            edges=data["edges"],
            summary=data["summary"],
        )

    if resolved_type == "sql":
        payload = parse_sql_ddl(content, title=title)
        return AdapterResult(
            source_type="sql",
            title=payload["title"],
            archetype="er_data_model",
            payload=payload,
            summary=f"{len(payload['entities'])} tablas y {len(payload['relationships'])} relaciones FK extraídas de SQL DDL.",
        )

    if resolved_type == "prisma":
        payload = parse_prisma_schema(content, title=title)
        return AdapterResult(
            source_type="prisma",
            title=payload["title"],
            archetype="er_data_model",
            payload=payload,
            summary=f"{len(payload['entities'])} modelos y {len(payload['relationships'])} relaciones extraídas de Prisma.",
        )

    if resolved_type == "docker_compose":
        data = parse_docker_compose(content, title=title)
        return AdapterResult(
            source_type="docker_compose",
            title=data["title"],
            archetype="docker_compose_topology",
            nodes=data["nodes"],
            edges=data["edges"],
            summary=data["summary"],
        )

    if resolved_type == "kubernetes":
        data = parse_kubernetes_yaml(content, title=title)
        return AdapterResult(
            source_type="kubernetes",
            title=data["title"],
            archetype="kubernetes_topology",
            nodes=data["nodes"],
            edges=data["edges"],
            summary=data["summary"],
        )

    if resolved_type == "terraform":
        data = parse_terraform_hcl(content, title=title)
        return AdapterResult(
            source_type="terraform",
            title=data["title"],
            archetype="terraform_topology",
            nodes=data["nodes"],
            edges=data["edges"],
            summary=data["summary"],
        )

    if resolved_type == "openapi":
        data = parse_openapi(content, title=title)
        return AdapterResult(
            source_type="openapi",
            title=data["title"],
            archetype="openapi_topology",
            nodes=data["nodes"],
            edges=data["edges"],
            summary=data["summary"],
        )

    if resolved_type == "notes":
        arch, payload, nds, eds = parse_meeting_notes(content, title=title)
        return AdapterResult(
            source_type="notes",
            title=payload.get("title", "MEETING NOTES DIAGRAM"),
            archetype=arch,
            payload=payload,
            nodes=nds,
            edges=eds,
            summary=f"Minuta/notas de negocio compiladas automáticamente en '{arch}'.",
        )

    if resolved_type == "csv":
        arch, payload = parse_csv(content, title=title)
        return AdapterResult(
            source_type="csv",
            title=payload.get("title", "CSV DIAGRAM"),
            archetype=arch,
            payload=payload,
            summary=f"Tabla CSV mapeada automáticamente a arquetipo '{arch}'.",
        )

    arch, payload = parse_markdown(content, title=title)
    return AdapterResult(
        source_type="markdown",
        title=payload.get("title", "MARKDOWN DIAGRAM"),
        archetype=arch,
        payload=payload,
        summary=f"Documento Markdown mapeado automáticamente a arquetipo '{arch}'.",
    )


def render_from_source(source: str,
                       source_type: str = "auto",
                       style: Union[str, VisualStyleType] = VisualStyleType.TECH,
                       title: Optional[str] = None,
                       output: Optional[str] = None):
    """
    Pipeline end-to-end "Trae tus Datos": parsea SQL/Prisma/Docker/K8s/OpenAPI/MD/CSV/Repo,
    construye la escena Sketion certificada y exporta opcionalmente a `.svg` o `.excalidraw`.
    """
    import sketion
    from sketion.explainability import DesignDecisionTrace

    parsed = parse_source(source, source_type=source_type, title=title)

    # 1. Adaptadores basados en tipos canónicos VisualTypes27 o Arquetipos v12.2 (SQL, Prisma, Markdown, CSV, Notes)
    if not parsed.nodes:
        return sketion.render(
            payload=parsed.payload,
            archetype=parsed.archetype,
            title=parsed.title,
            style=_resolve_style(style),
            output=output,
        )

    # 2. Adaptadores de topología de grafo (Docker Compose, Kubernetes, OpenAPI, Repo AST)
    st_enum = _resolve_style(style)
    palette = ThemeEngine.get_palette(st_enum)
    scene = ExcalidrawScene(roughness=0, bg_color=palette.background)
    scene.monochrome = (st_enum == VisualStyleType.MONO)
    fid = scene.add_frame(parsed.title.upper(), 20.0, 20.0, 1520.0, 740.0)

    solver = LayoutSolver(
        algorithm=LayoutAlgorithm.HIERARCHICAL,
        direction="LR",
        origin_x=60.0,
        origin_y=90.0,
        spacing_x=135.0,
        spacing_y=115.0,
    )
    hero_label = parsed.nodes[0]["label"]
    recognized_brands: List[str] = []
    for nd in parsed.nodes:
        if nd.get("is_hero"):
            hero_label = nd["label"]
        br = BrandRegistry.match_brand(nd["label"]) or BrandRegistry.match_brand(nd.get("description", ""))
        if br and br.display_name not in recognized_brands:
            recognized_brands.append(br.display_name)
        solver.add_node(
            node_id=nd["id"],
            label=nd["label"],
            role=nd.get("role", "service"),
            shape=nd.get("shape", "card"),
            width=float(nd.get("width", 230.0)),
            height=float(nd.get("height", 112.0)),
            layer_index=int(nd.get("layer_index", 0)),
            is_hero=bool(nd.get("is_hero", False)),
            badge=nd.get("badge"),
            description=nd.get("description", ""),
            icon=nd.get("icon"),
            image=nd.get("image"),
            properties=nd.get("properties"),
        )
    for ed in parsed.edges:
        solver.connect(
            ed["source"],
            ed["target"],
            relation_type=ed.get("relation_type", "sync"),
            label=ed.get("label"),
        )

    solver.render_to_scene(scene, frame_id=fid, theme=palette)
    max_bot = max((n.y + n.height for n in solver.nodes.values()), default=460.0)
    max_right = max((n.x + n.width for n in solver.nodes.values()), default=1360.0)
    for el in scene.elements:
        if el.get("type") == "frame" or el.get("id") == fid:
            continue
        ey = float(el.get("y", 0.0))
        ex = float(el.get("x", 0.0))
        pts = el.get("points")
        if pts and isinstance(pts, list):
            for p in pts:
                max_bot = max(max_bot, ey + float(p[1]))
                max_right = max(max_right, ex + float(p[0]))
        else:
            max_bot = max(max_bot, ey + float(el.get("height", 0.0)))
            max_right = max(max_right, ex + float(el.get("width", 0.0)))
    scene.add_legend_footer(
        60.0,
        max_bot + 44.0,
        max(1100.0, max_right - 60.0),
        swatches=[
            {"label": "Componente / Modulo", "bg": palette.surface, "stroke": palette.border},
            {"label": "Nucleo Hero", "bg": palette.surface_elevated, "stroke": palette.accent},
            {"label": "Dependencia Critica", "bg": palette.surface, "stroke": palette.accent, "is_arrow": True},
        ],
        note=f"Sketion Adapter ({parsed.source_type}): {parsed.summary}",
        mono=(st_enum == VisualStyleType.MONO),
        frame_id=fid,
    )
    scene.auto_fit_frame(fid, padding=42.0)

    if output:
        ext = os.path.splitext(output)[1].lower()
        if "miro" in output.lower() or ext == ".miro":
            fmt = "miro"
        elif ext in (".svg", ".png", ".pdf", ".pptx", ".mmd", ".mermaid"):
            fmt = ext.lstrip(".")
        else:
            fmt = "excalidraw"
        export_scene(scene, output, format=fmt)

    consistency_rep = VisualConsistencyEngine.evaluate_scene(scene.to_dict())
    trace = DesignDecisionTrace(
        title=parsed.title,
        target_audience="ENGINEER",
        primary_objective=f"Compilación directa desde fuente real ({parsed.source_type}): {parsed.summary}",
        selected_archetype=parsed.archetype,
        archetype_rationale=f"Adaptador '{parsed.source_type}' seleccionado automáticamente.",
        hero_component=hero_label,
        hero_rationale="Nodo con mayor centralidad estructural en el artefacto fuente.",
        visual_language=st_enum.value,
        aspect_ratio="AUTO",
        entity_count=len(parsed.nodes),
        recognized_brands=recognized_brands,
        vcs_score=consistency_rep.vcs_score,
        repair_dependency=0.0,
    )
    return sketion.SketionResult(
        scene=scene,
        title=parsed.title,
        trace=trace,
        consistency=consistency_rep,
        output_path=output,
    )


__all__ = [
    "AdapterResult",
    "detect_source_type",
    "parse_source",
    "render_from_source",
    "parse_sql_ddl",
    "parse_prisma_schema",
    "parse_docker_compose",
    "parse_kubernetes_yaml",
    "parse_openapi",
    "parse_markdown",
    "parse_csv",
    "parse_meeting_notes",
    "parse_terraform_hcl",
    "scan_repository",
]
