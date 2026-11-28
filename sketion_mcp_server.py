#!/usr/bin/env python3
"""
Sketion Native MCP Server (v12.3 — 100% Python stdlib JSON-RPC 2.0 over stdio)

Expone el motor Sketion directamente a agentes e IDEs (Antigravity, Cursor, Claude Desktop, Windsurf)
sin dependencias pip externas:
  - sketion_compose      : Composición autónoma desde prompt + estilo visual
  - sketion_render       : Renderizado estructurado (27 tipos + 4 arquetipos v12.2) + dual-theme
  - sketion_import       : Adaptadores reales (SQL, Prisma, Docker Compose, K8s, OpenAPI, MD, CSV, Repo AST)
  - sketion_search_icons : Búsqueda de marcas (BrandRegistry) e íconos (locales / SVGL / Iconoir / Iconify)
  - sketion_storyboard   : Partición multi-tablero automática para sistemas densos (>12 nodos)
  - sketion_validate     : Auditoría de calidad y consistencia visual de escenas .excalidraw
"""

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import sketion
from design.theme_engine import VisualStyleType
from render.remote_assets import RemoteAssetResolver
from validation.validator import validate_scene
from visual_intelligence.brand_registry import BrandRegistry
from visual_intelligence.iconography import SemanticIconRegistry


SERVER_INFO = {
    "name": "sketion-mcp",
    "version": "13.0.0",
}

STYLE_LOOKUP: Dict[str, VisualStyleType] = {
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

TOOLS_SPEC: List[Dict[str, Any]] = [
    {
        "name": "sketion_compose",
        "description": "Compose an autonomous editorial diagram from a natural language prompt with theme control and optional export (.svg, .excalidraw, .pdf, .png, .mmd).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "Architecture, workflow, or system description."},
                "style": {"type": "string", "default": "tech", "description": "Theme: tech, blueprint, mono, institutional, editorial, engineering, education."},
                "output_path": {"type": "string", "description": "Optional output file path (.svg, .excalidraw, .pdf, .png, .mmd)."},
                "dual_theme": {"type": "boolean", "default": False, "description": "When true with output_path, exports _light.svg, _dark.svg and <picture> Markdown snippet."},
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "sketion_render",
        "description": "Render any of the 27 canonical Sketion visual types or 4 v12.2 archetypes (c4_model, customer_journey, bento_kpi, comparison_table) from a JSON payload.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "archetype": {"type": "string", "default": "auto", "description": "Archetype name (c4_model, customer_journey, bento_kpi, comparison_table, er_data_model, swimlane, etc.)."},
                "payload": {"type": "object", "description": "Structured payload matching the target archetype."},
                "style": {"type": "string", "default": "tech"},
                "title": {"type": "string"},
                "output_path": {"type": "string"},
            },
            "required": ["archetype"],
        },
    },
    {
        "name": "sketion_import",
        "description": "Compile real engineering or business artifacts (SQL DDL, Prisma, docker-compose.yml, Kubernetes YAML, Terraform HCL, OpenAPI, Markdown, CSV, or local Python/TS/JS repo directory) directly into a certified Sketion diagram (.svg, .excalidraw, .pdf, .pptx, .png, .mmd).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "File path, repository directory path, or raw source content."},
                "source_type": {"type": "string", "default": "auto", "description": "auto, sql, prisma, docker_compose, kubernetes, terraform, notes, openapi, markdown, csv, or repo."},
                "style": {"type": "string", "default": "tech"},
                "title": {"type": "string"},
                "output_path": {"type": "string"},
            },
            "required": ["source"],
        },
    },
    {
        "name": "sketion_search_icons",
        "description": "Search Sketion's built-in 155+ vector icons, 80+ technology brands, curated offline SVGL/Iconoir pack, and optional remote SVGL/Iconify catalogs.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Keyword, technology brand, or icon name (e.g. 'postgres', 'kafka', 'shield', 'openai')."},
                "include_remote": {"type": "boolean", "default": False, "description": "Allow querying remote SVGL/Iconify APIs if not offline."},
            },
            "required": ["query"],
        },
    },
    {
        "name": "sketion_storyboard",
        "description": "Automatically partition a dense architecture (>12 nodes) into 3 linked Storyboard views (Executive Overview -> Core Flow -> Data & Infra) and export STORYBOARD.md.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "nodes": {"type": "array", "items": {"type": "object"}},
                "edges": {"type": "array", "items": {"type": "object"}},
                "style": {"type": "string", "default": "tech"},
                "output_dir": {"type": "string"},
                "max_nodes_per_board": {"type": "integer", "default": 12},
            },
            "required": ["title", "nodes"],
        },
    },
    {
        "name": "sketion_validate",
        "description": "Validate any .excalidraw file with Sketion's VisualConsistencyEngine and scene validator.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "filepath": {"type": "string", "description": "Absolute or relative path to the .excalidraw file."},
            },
            "required": ["filepath"],
        },
    },
]


def _resolve_style(name: Optional[str]) -> VisualStyleType:
    return STYLE_LOOKUP.get(str(name or "tech").strip().lower(), VisualStyleType.TECH)


def handle_tool_call(name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Ejecuta una herramienta MCP de Sketion y devuelve el payload JSON estructurado."""
    args = arguments or {}

    if name == "sketion_compose":
        prompt = str(args.get("prompt") or "").strip()
        if not prompt:
            raise ValueError("Missing required parameter 'prompt'.")
        st = _resolve_style(args.get("style"))
        out = args.get("output_path")
        if args.get("dual_theme") and out:
            dual = sketion.export_dual_theme(
                lambda s: sketion.compose(prompt=prompt, style=s),
                output_stem=str(out),
                alt_text=prompt[:60],
            )
            return {"mode": "dual_theme", **dual}
        res = sketion.compose(prompt=prompt, style=st)
        exported = res.export(str(out)) if out else None
        return {
            "vcs_score": res.vcs_score,
            "certified": bool(res.loop_report.is_certified),
            "elements": len(res.scene.elements),
            "output_path": exported,
            "explain": res.explain(),
        }

    if name == "sketion_render":
        arch = str(args.get("archetype") or "auto")
        payload = args.get("payload") or {}
        st = _resolve_style(args.get("style"))
        out = args.get("output_path")
        res = sketion.render(
            payload=payload,
            archetype=arch,
            title=args.get("title"),
            style=st,
            output=str(out) if out else None,
        )
        return {
            "archetype": res.trace.selected_archetype,
            "vcs_score": res.vcs_score,
            "elements": res.elements_count,
            "output_path": out,
            "explain": res.explain(),
        }

    if name == "sketion_import":
        src = str(args.get("source") or "")
        st = _resolve_style(args.get("style"))
        out = args.get("output_path")
        parsed = sketion.parse_source(src, source_type=str(args.get("source_type") or "auto"), title=args.get("title"))
        res = sketion.from_source(
            src,
            source_type=str(args.get("source_type") or "auto"),
            style=st,
            title=args.get("title"),
            output=str(out) if out else None,
        )
        return {
            "source_type": parsed.source_type,
            "archetype": parsed.archetype,
            "summary": parsed.summary,
            "vcs_score": res.vcs_score,
            "output_path": out,
        }

    if name == "sketion_search_icons":
        q = str(args.get("query") or "").strip().lower()
        brand_hit = BrandRegistry.match_brand(q)
        brands_dir = Path(ROOT_DIR) / "assets" / "brands"
        icons_dir = Path(ROOT_DIR) / "assets" / "icons"
        curated_brands = sorted({p.stem.split("_")[0] for p in brands_dir.glob("*.svg") if q in p.stem.lower()}) if brands_dir.is_dir() else []
        curated_icons = sorted({p.stem for p in icons_dir.glob("*.svg") if q in p.stem.lower()}) if icons_dir.is_dir() else []
        local_keys = sorted([k for k in SemanticIconRegistry.list_all_keys() if q in k.lower()])[:20] if hasattr(SemanticIconRegistry, "list_all_keys") else []
        remote_resolved = False
        if args.get("include_remote"):
            svg_txt = RemoteAssetResolver.resolve_brand_svg(q) or RemoteAssetResolver.resolve_icon_svg(q)
            remote_resolved = bool(svg_txt)
        return {
            "query": q,
            "brand_match": brand_hit.display_name if brand_hit else None,
            "brand_id": getattr(brand_hit, "brand_id", None) if brand_hit else None,
            "curated_offline_brands": curated_brands[:20],
            "curated_offline_icons": curated_icons[:20],
            "builtin_semantic_icons": local_keys,
            "remote_resolved": remote_resolved,
        }

    if name == "sketion_storyboard":
        deck = sketion.StoryboardComposer.compose_storyboard(
            title=str(args.get("title") or "SYSTEM STORYBOARD"),
            nodes=list(args.get("nodes") or []),
            edges=list(args.get("edges") or []),
            style=_resolve_style(args.get("style")),
            max_nodes_per_board=int(args.get("max_nodes_per_board") or 12),
        )
        out_dir = args.get("output_dir")
        exported = deck.export_all(str(out_dir)) if out_dir else None
        return {
            "page_count": deck.page_count,
            "pages": [{"index": p.index, "title": p.title, "nodes": p.node_count, "vcs": p.vcs_score} for p in deck.pages],
            "exported": exported,
        }

    if name == "sketion_validate":
        fp = str(args.get("filepath") or "")
        if not fp or not os.path.isfile(fp):
            raise FileNotFoundError(f"Excalidraw file not found: {fp}")
        _, rep = validate_scene(fp)
        return {
            "filepath": fp,
            "is_valid": bool(rep.is_valid),
            "overall_score": rep.sketion_overall_score,
            "rds": rep.repair_dependency_score,
            "rds_status": rep.repair_dependency_status,
        }

    raise ValueError(f"Unknown MCP tool: {name}")


def handle_jsonrpc_message(msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Procesa un mensaje JSON-RPC 2.0 MCP y devuelve la respuesta (o None si es notificación)."""
    method = msg.get("method", "")
    req_id = msg.get("id")

    if method == "notifications/initialized" or (req_id is None and method.startswith("notifications/")):
        return None

    try:
        if method == "initialize":
            result = {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": TOOLS_SPEC}
        elif method == "tools/call":
            params = msg.get("params") or {}
            tool_name = str(params.get("name") or "")
            tool_args = params.get("arguments") or {}
            data = handle_tool_call(tool_name, tool_args)
            result = {
                "content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False, indent=2)}],
                "isError": False,
            }
        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            }
        return {"jsonrpc": "2.0", "id": req_id, "result": result}
    except Exception as exc:
        if method == "tools/call":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32603, "message": str(exc)},
        }


def main():
    """Bucle stdio JSON-RPC 2.0 (line-delimited JSON, estándar MCP stdio)."""
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_jsonrpc_message(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
