"""
Sketion Multi-Board Storyboard Composer (v12.2)
Partición automática de arquitecturas grandes (>12-16 nodos) en tableros enlazados:
  - Tablero 1: Resumen Ejecutivo (macro-zonas agregadas y conteo de componentes)
  - Tablero 2: Flujo Detallado (entrada, seguridad, servicios y núcleo Hero)
  - Tablero 3: Datos, Mensajería e Infraestructura (BDs, colas, nube y observabilidad)
Cada tablero incluye barra de navegación (breadcrumb) y exportación coordinada con índice Markdown.
"""

from dataclasses import dataclass, field
import os
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from design.consistency import ConsistencyReport, VisualConsistencyEngine
from design.theme_engine import StyleDefinition, ThemeEngine, VisualStyleType
from export import export_scene
from layout.layout_solver import LayoutAlgorithm, LayoutSolver
from render.excalidraw_builder import ExcalidrawScene, _ensure_readable_fg


DATA_INFRA_ROLES = {"database", "queue", "stream", "storage", "cloud", "infra", "document", "monitoring", "observability"}
DATA_INFRA_SHAPES = {"database", "queue", "cloud", "document", "folder"}


@dataclass
class StoryboardPage:
    """Un tablero individual dentro de un Storyboard multi-vista."""
    index: int
    total: int
    slug: str
    title: str
    subtitle: str
    scene: ExcalidrawScene
    consistency: ConsistencyReport
    node_count: int
    edge_count: int

    @property
    def vcs_score(self) -> float:
        return self.consistency.vcs_score


@dataclass
class StoryboardDeck:
    """Colección de tableros enlazados generados por StoryboardComposer."""
    title: str
    style: VisualStyleType
    pages: List[StoryboardPage] = field(default_factory=list)
    source_node_count: int = 0
    source_edge_count: int = 0

    @property
    def page_count(self) -> int:
        return len(self.pages)

    def export_all(self, output_dir: str, formats: Sequence[str] = ("svg", "excalidraw")) -> Dict[str, Any]:
        """Exporta todos los tableros en `output_dir` y crea un índice navegable STORYBOARD.md."""
        os.makedirs(output_dir, exist_ok=True)
        exported_files: List[str] = []
        md_lines = [
            f"# {self.title} — Storyboard Multi-Tablero ({self.page_count} vistas)",
            "",
            f"*Partición automática generada por Sketion v12.2 desde {self.source_node_count} nodos y {self.source_edge_count} enlaces.*",
            "",
            "| # | Tablero | Nodos | Enlaces | VCS | Artefactos |",
            "| :---: | :--- | :---: | :---: | :---: | :--- |",
        ]
        for pg in self.pages:
            links: List[str] = []
            for fmt in formats:
                ext = fmt.lstrip(".").lower()
                fname = f"{pg.index:02d}_{pg.slug}.{ext}"
                fpath = os.path.join(output_dir, fname)
                export_scene(pg.scene, fpath, format=ext)
                exported_files.append(fpath)
                links.append(f"[{ext.upper()}]({fname})")
            md_lines.append(
                f"| **{pg.index:02d}** | **{pg.title}** — {pg.subtitle} | `{pg.node_count}` | `{pg.edge_count}` | `{pg.vcs_score:.1f}` | {' · '.join(links)} |"
            )
            if "svg" in [f.lstrip(".").lower() for f in formats]:
                md_lines.append("")
                md_lines.append(f"### {pg.index:02d}. {pg.title}")
                md_lines.append(f"![{pg.title}]({pg.index:02d}_{pg.slug}.svg)")
                md_lines.append("")

        index_path = os.path.join(output_dir, "STORYBOARD.md")
        with open(index_path, "w", encoding="utf-8") as f:
            f.write("\n".join(md_lines) + "\n")
        exported_files.append(index_path)
        return {"index": index_path, "files": exported_files, "page_count": self.page_count}


class StoryboardComposer:
    """Divide grafos densos (> max_nodes_per_board) en vistas enlazadas Executive -> Core Flow -> Data/Infra."""

    @staticmethod
    def _is_data_or_infra(node: Dict[str, Any]) -> bool:
        role = str(node.get("role") or "").lower()
        shape = str(node.get("shape") or "").lower()
        lbl = str(node.get("label") or "").lower()
        if role in DATA_INFRA_ROLES or shape in DATA_INFRA_SHAPES:
            return True
        return any(k in lbl for k in ("postgres", "mysql", "redis", "kafka", "rabbit", "s3", "bucket", "minio", "lake", "warehouse", "elastic", "prometheus", "grafana", "datadog", "vault"))

    @staticmethod
    def _add_breadcrumb(scene: ExcalidrawScene, x: float, y: float, w: float,
                        active_idx: int, labels: List[str], palette: StyleDefinition,
                        mono: bool, frame_id: Optional[str]):
        cur_x = x
        for i, lbl in enumerate(labels, start=1):
            is_act = (i == active_idx)
            txt = f"[{i}/{len(labels)}] {lbl}"
            pw = max(140.0, len(txt) * 6.8 + 24.0)
            bg = palette.accent if (is_act and not mono) else (palette.surface_elevated if is_act else palette.surface)
            fg = _ensure_readable_fg("#FFFFFF" if (is_act and not mono) else palette.text_main, bg, mono=mono)
            scene.add_rect(cur_x, y, pw, 28.0, bg=bg, stroke=palette.accent if is_act else palette.border, stroke_w=1.6 if is_act else 1.0, roundness_type=3, frame_id=frame_id)
            scene.add_text(cur_x + 12.0, y + 6.0, txt, font_size=10, font_family=3, color=fg, frame_id=frame_id)
            if i < len(labels):
                scene.add_arrow(cur_x + pw + 2.0, y + 14.0, cur_x + pw + 24.0, y + 14.0, stroke=palette.neutral, stroke_w=1.2, frame_id=frame_id)
            cur_x += pw + 26.0

    @classmethod
    def _render_board_scene(cls,
                            title: str,
                            subtitle: str,
                            nodes: List[Dict[str, Any]],
                            edges: List[Dict[str, Any]],
                            page_idx: int,
                            breadcrumb_labels: List[str],
                            palette: StyleDefinition,
                            style: VisualStyleType) -> StoryboardPage:
        mono = (style == VisualStyleType.MONO)
        scene = ExcalidrawScene(roughness=0, bg_color=palette.background)
        scene.monochrome = mono
        fid = scene.add_frame(f"[{page_idx}/{len(breadcrumb_labels)}] {title.upper()}", 20.0, 20.0, 1520.0, 760.0)

        cls._add_breadcrumb(scene, 56.0, 56.0, 1200.0, page_idx, breadcrumb_labels, palette, mono, fid)

        solver = LayoutSolver(
            algorithm=LayoutAlgorithm.HIERARCHICAL,
            direction="LR",
            origin_x=60.0,
            origin_y=114.0,
            spacing_x=128.0,
            spacing_y=98.0,
        )
        valid_ids = set()
        for nd in nodes:
            nid = str(nd["id"])
            valid_ids.add(nid)
            solver.add_node(
                node_id=nid,
                label=str(nd.get("label") or nid),
                role=str(nd.get("role") or "service"),
                shape=str(nd.get("shape") or "card"),
                width=float(nd.get("width", 232.0)),
                height=float(nd.get("height", 112.0)),
                layer_index=int(nd.get("layer_index", 0)),
                is_hero=bool(nd.get("is_hero", False)),
                badge=nd.get("badge"),
                description=str(nd.get("description") or ""),
                icon=nd.get("icon"),
                image=nd.get("image"),
            )
        kept_edges = 0
        for ed in edges:
            s_id, t_id = str(ed.get("source") or ""), str(ed.get("target") or "")
            if s_id in valid_ids and t_id in valid_ids and s_id != t_id:
                solver.connect(s_id, t_id, relation_type=str(ed.get("relation_type") or "sync"), label=ed.get("label"))
                kept_edges += 1

        solver.render_to_scene(scene, frame_id=fid, theme=palette)
        max_bot = max((n.y + n.height for n in solver.nodes.values()), default=460.0)
        max_right = max((n.x + n.width for n in solver.nodes.values()), default=1240.0)
        for el in scene.elements:
            if el.get("type") == "frame" or el.get("id") == fid:
                continue
            ey = float(el.get("y", 0.0))
            ex = float(el.get("x", 0.0))
            pts = el.get("points")
            if pts and isinstance(pts, list):
                for pt in pts:
                    max_bot = max(max_bot, ey + float(pt[1]))
                    max_right = max(max_right, ex + float(pt[0]))
            else:
                max_bot = max(max_bot, ey + float(el.get("height", 0.0)))
                max_right = max(max_right, ex + float(el.get("width", 0.0)))

        scene.add_legend_footer(
            60.0, max_bot + 40.0, max(1060.0, max_right - 60.0),
            swatches=[
                {"label": "Module / Node", "bg": palette.surface, "stroke": palette.border},
                {"label": "Hero Focus", "bg": palette.surface_elevated, "stroke": palette.accent},
                {"label": "Critical Path", "bg": palette.surface, "stroke": palette.accent, "is_arrow": True},
            ],
            note=f"Storyboard [{page_idx}/{len(breadcrumb_labels)}]: {subtitle}",
            mono=mono,
            frame_id=fid,
        )
        scene.auto_fit_frame(fid, padding=40.0)
        rep = VisualConsistencyEngine.evaluate_scene(scene.to_dict())
        slug = title.lower().replace(" ", "_").replace("&", "and").replace("/", "_")
        slug = "".join(ch for ch in slug if ch.isalnum() or ch == "_").strip("_")
        return StoryboardPage(
            index=page_idx,
            total=len(breadcrumb_labels),
            slug=slug or f"board_{page_idx}",
            title=title,
            subtitle=subtitle,
            scene=scene,
            consistency=rep,
            node_count=len(nodes),
            edge_count=kept_edges,
        )

    @classmethod
    def compose_storyboard(cls,
                           title: str,
                           nodes: List[Dict[str, Any]],
                           edges: List[Dict[str, Any]],
                           style: Union[str, VisualStyleType] = VisualStyleType.TECH,
                           max_nodes_per_board: int = 12,
                           force_split: bool = False) -> StoryboardDeck:
        """
        Compila un grafo en 1 tablero (si es compacto) o en un Storyboard de 3 tableros enlazados
        cuando `len(nodes) > max_nodes_per_board` (o `force_split=True`).
        """
        st_enum = style if isinstance(style, VisualStyleType) else VisualStyleType.TECH
        palette = ThemeEngine.get_palette(st_enum)

        if not force_split and len(nodes) <= max_nodes_per_board:
            pg = cls._render_board_scene(
                title=title,
                subtitle=f"Unified view ({len(nodes)} nodes)",
                nodes=nodes,
                edges=edges,
                page_idx=1,
                breadcrumb_labels=["UNIFIED ARCHITECTURE"],
                palette=palette,
                style=st_enum,
            )
            return StoryboardDeck(title=title, style=st_enum, pages=[pg], source_node_count=len(nodes), source_edge_count=len(edges))

        # Clasificar nodos en zonas para Resumen Ejecutivo, Flujo Core y Datos/Infra
        core_nodes: List[Dict[str, Any]] = []
        data_nodes: List[Dict[str, Any]] = []
        zone_buckets: Dict[str, List[Dict[str, Any]]] = {}

        for nd in nodes:
            grp = str(nd.get("group") or ("DATA & INFRA" if cls._is_data_or_infra(nd) else str(nd.get("role") or "CORE SERVICES").upper()))
            zone_buckets.setdefault(grp, []).append(nd)
            if cls._is_data_or_infra(nd):
                data_nodes.append(nd)
            else:
                core_nodes.append(nd)

        # Garantizar un nodo puente (Hero) en la vista de Datos & Infra si existe
        hero_node = next((n for n in core_nodes if n.get("is_hero")), core_nodes[0] if core_nodes else None)
        data_view_nodes = list(data_nodes)
        if hero_node and all(n["id"] != hero_node["id"] for n in data_view_nodes):
            bridge = dict(hero_node)
            bridge["layer_index"] = 0
            bridge["badge"] = "CORE BRIDGE"
            data_view_nodes.insert(0, bridge)

        # Tablero 1: Macro-zonas agregadas (Executive Overview)
        node_to_zone: Dict[str, str] = {}
        exec_nodes: List[Dict[str, Any]] = []
        zone_names = list(zone_buckets.keys())[:6]
        for zi, zname in enumerate(zone_names):
            members = zone_buckets[zname]
            zid = f"zone_{zi}"
            for m in members:
                node_to_zone[str(m["id"])] = zid
            sample = ", ".join(str(m.get("label") or m["id"]) for m in members[:3])
            if len(members) > 3:
                sample += f" (+{len(members) - 3})"
            has_hero = any(m.get("is_hero") for m in members)
            is_data_z = all(cls._is_data_or_infra(m) for m in members)
            exec_nodes.append({
                "id": zid,
                "label": zname.title(),
                "role": "database" if is_data_z else "service",
                "shape": "database" if is_data_z else ("hexagon" if has_hero else "folder"),
                "layer_index": min(3, zi // 2),
                "badge": f"{len(members)} MODULES",
                "description": sample[:44],
                "is_hero": has_hero,
                "width": 244.0,
                "height": 116.0,
            })

        exec_edge_set = set()
        exec_edges: List[Dict[str, Any]] = []
        for ed in edges:
            z1 = node_to_zone.get(str(ed.get("source") or ""))
            z2 = node_to_zone.get(str(ed.get("target") or ""))
            if z1 and z2 and z1 != z2 and (z1, z2) not in exec_edge_set:
                exec_edge_set.add((z1, z2))
                exec_edges.append({"source": z1, "target": z2, "label": str(ed.get("label") or "flow")[:18], "relation_type": "critical"})

        breadcrumbs = ["EXECUTIVE OVERVIEW", "CORE FLOW", "DATA & INFRA"]
        pages = [
            cls._render_board_scene(
                title="Executive Overview",
                subtitle=f"{len(exec_nodes)} macro zones summarizing {len(nodes)} system components",
                nodes=exec_nodes,
                edges=exec_edges,
                page_idx=1,
                breadcrumb_labels=breadcrumbs,
                palette=palette,
                style=st_enum,
            ),
            cls._render_board_scene(
                title="Core Flow",
                subtitle=f"{len(core_nodes)} ingress, security and core service components",
                nodes=core_nodes[:max_nodes_per_board],
                edges=edges,
                page_idx=2,
                breadcrumb_labels=breadcrumbs,
                palette=palette,
                style=st_enum,
            ),
            cls._render_board_scene(
                title="Data and Infra",
                subtitle=f"{len(data_view_nodes)} persistence, streaming and cloud infrastructure nodes",
                nodes=data_view_nodes[:max_nodes_per_board],
                edges=edges,
                page_idx=3,
                breadcrumb_labels=breadcrumbs,
                palette=palette,
                style=st_enum,
            ),
        ]
        return StoryboardDeck(
            title=title,
            style=st_enum,
            pages=pages,
            source_node_count=len(nodes),
            source_edge_count=len(edges),
        )
