"""
Sketion Input Adapter — Multi-Language Repository AST & Import Scanner (v12.4)
Soporta repositorios Python (AST real vía `ast`) y TypeScript / JavaScript
(`.ts`, `.tsx`, `.js`, `.jsx`, `.mjs` vía análisis de `import`/`export`/`require`),
construyendo un grafo jerárquico de carpetas (`shape="folder"`) con aristas verificadas.
"""

import ast
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple


IGNORED_DIRS: Set[str] = {
    ".git", ".github", ".venv", "venv", "env", "__pycache__", "node_modules",
    ".codebase-memory", "tests", "test", "__tests__", "docs", "assets", "outputs",
    "examples", "scripts", "references", "templates", "templates_2", "build", "dist",
    ".next", ".nuxt", "coverage", "engines", "rendering", "architecture",
}

TS_JS_EXTS: Set[str] = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}
TS_IMPORT_RE = re.compile(
    r"""(?:import\s+(?:[^'"]+?\s+from\s+)?|export\s+[^'"]+?\s+from\s+|require\s*\(\s*)['"]([^'"]+)['"]""",
    flags=re.MULTILINE,
)


def _discover_packages(root: Path, exts: Set[str]) -> Tuple[Path, Dict[str, List[Path]]]:
    """Descubre paquetes de primer nivel (o dentro de `src/` si domina la estructura)."""
    base = root
    src_dir = root / "src"
    top_pkgs: Dict[str, List[Path]] = {}
    for entry in sorted(root.iterdir()):
        if not entry.is_dir():
            continue
        name = entry.name
        if name.startswith(".") or name in IGNORED_DIRS or name.startswith("AUDITORIA_"):
            continue
        found = [p for p in entry.rglob("*") if p.is_file() and p.suffix.lower() in exts and "__pycache__" not in p.parts and "node_modules" not in p.parts]
        if found:
            top_pkgs[name] = found

    # En proyectos JS/TS (Next.js/React/NestJS) es común que todo viva en `src/<modulo>`
    if list(top_pkgs.keys()) == ["src"] and src_dir.is_dir():
        sub_pkgs: Dict[str, List[Path]] = {}
        for entry in sorted(src_dir.iterdir()):
            if not entry.is_dir() or entry.name.startswith(".") or entry.name in IGNORED_DIRS:
                continue
            found = [p for p in entry.rglob("*") if p.is_file() and p.suffix.lower() in exts and "node_modules" not in p.parts]
            if found:
                sub_pkgs[entry.name] = found
        if len(sub_pkgs) >= 2:
            return src_dir, sub_pkgs

    return base, top_pkgs


def _extract_python_edges(ranked_pkgs: List[str], pkg_files: Dict[str, List[Path]]) -> Dict[Tuple[str, str], int]:
    active_set = set(ranked_pkgs)
    edge_counts: Dict[Tuple[str, str], int] = {}
    for pkg in ranked_pkgs:
        for py_file in pkg_files[pkg]:
            try:
                tree = ast.parse(py_file.read_text(encoding="utf-8", errors="ignore"))
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                imported_roots: List[str] = []
                if isinstance(node, ast.Import):
                    imported_roots = [alias.name.split(".")[0] for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    imported_roots = [node.module.split(".")[0]]
                for target_pkg in imported_roots:
                    if target_pkg in active_set and target_pkg != pkg:
                        edge_counts[(pkg, target_pkg)] = edge_counts.get((pkg, target_pkg), 0) + 1
    return edge_counts


def _extract_ts_js_edges(base: Path, ranked_pkgs: List[str], pkg_files: Dict[str, List[Path]]) -> Dict[Tuple[str, str], int]:
    active_set = set(ranked_pkgs)
    edge_counts: Dict[Tuple[str, str], int] = {}
    for pkg in ranked_pkgs:
        for src_file in pkg_files[pkg]:
            txt = src_file.read_text(encoding="utf-8", errors="ignore")
            for spec in TS_IMPORT_RE.findall(txt):
                target_pkg: Optional[str] = None
                if spec.startswith("."):
                    resolved = (src_file.parent / spec).resolve()
                    try:
                        rel = resolved.relative_to(base.resolve())
                        cand = rel.parts[0] if rel.parts else ""
                        if cand in active_set:
                            target_pkg = cand
                    except ValueError:
                        target_pkg = None
                else:
                    # Soporta alias `@/components/...`, `~/lib/...` o paquetes workspace `pkg/...`
                    clean = re.sub(r"^(?:@/|~/|src/)", "", spec)
                    parts = [p for p in clean.split("/") if p]
                    if parts and parts[0] in active_set:
                        target_pkg = parts[0]
                    elif len(parts) >= 2 and parts[0].startswith("@") and parts[1] in active_set:
                        target_pkg = parts[1]
                if target_pkg and target_pkg != pkg:
                    edge_counts[(pkg, target_pkg)] = edge_counts.get((pkg, target_pkg), 0) + 1
    return edge_counts


def scan_repository(repo_path: str, title: Optional[str] = None, max_modules: int = 8) -> Dict[str, Any]:
    """Escanea paquetes Python o TypeScript/JavaScript y extrae dependencias reales."""
    root = Path(repo_path).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Directorio de repositorio no encontrado: {repo_path}")

    py_base, py_pkgs = _discover_packages(root, {".py"})
    ts_base, ts_pkgs = _discover_packages(root, TS_JS_EXTS)

    py_total = sum(len(v) for v in py_pkgs.values())
    ts_total = sum(len(v) for v in ts_pkgs.values())

    if ts_total > py_total and ts_pkgs:
        lang = "ts"
        base, pkg_files = ts_base, ts_pkgs
        ext_badge = ".ts/.js"
        has_ts = any(p.suffix.lower() in (".ts", ".tsx") for fl in pkg_files.values() for p in fl)
        lang_label = "TypeScript" if has_ts else "JavaScript"
        icon_name = "brand:typescript" if has_ts else "brand:javascript"
    else:
        lang = "py"
        base, pkg_files = py_base, py_pkgs
        ext_badge = ".py"
        lang_label = "Python"
        icon_name = "brand:python"

    ranked_pkgs = sorted(
        pkg_files.keys(),
        key=lambda k: (1 if k in ("sketion", "app", "core", "api") else 0, len(pkg_files[k]), k),
        reverse=True,
    )[:max_modules]
    active_set = set(ranked_pkgs)

    edge_counts = (
        _extract_ts_js_edges(base, ranked_pkgs, pkg_files)
        if lang == "ts"
        else _extract_python_edges(ranked_pkgs, pkg_files)
    )

    # Romper ciclos bidireccionales manteniendo la dirección dominante
    directed_edges: List[Dict[str, Any]] = []
    visited_pairs: Set[Tuple[str, str]] = set()
    centrality: Dict[str, int] = {p: 0 for p in ranked_pkgs}

    for (src, dst), weight in sorted(edge_counts.items(), key=lambda kv: kv[1], reverse=True):
        pair = (min(src, dst), max(src, dst))
        if pair in visited_pairs:
            continue
        rev_w = edge_counts.get((dst, src), 0)
        if rev_w > weight:
            src, dst, weight = dst, src, rev_w
        visited_pairs.add(pair)
        centrality[src] += weight
        centrality[dst] += weight
        directed_edges.append({
            "source": src,
            "target": dst,
            "label": f"{weight} imports" if weight > 1 else "import",
            "weight": weight,
        })

    # Seleccionar hasta 12 aristas garantizando que ningún paquete con imports reales quede huérfano
    selected_edges: List[Dict[str, Any]] = []
    seen_edge_keys: Set[Tuple[str, str]] = set()
    covered_nodes: Set[str] = set()
    for pkg in ranked_pkgs:
        if pkg in covered_nodes:
            continue
        for ed in directed_edges:
            if ed["source"] == pkg or ed["target"] == pkg:
                ek = (ed["source"], ed["target"])
                if ek not in seen_edge_keys:
                    selected_edges.append(ed)
                    seen_edge_keys.add(ek)
                    covered_nodes.add(ed["source"])
                    covered_nodes.add(ed["target"])
                break
    for ed in directed_edges:
        if len(selected_edges) >= 12:
            break
        ek = (ed["source"], ed["target"])
        if ek not in seen_edge_keys:
            selected_edges.append(ed)
            seen_edge_keys.add(ek)
    directed_edges = selected_edges

    hero_pkg = next((p for p in ("sketion", "app", "core", "api") if p in active_set), "")
    if not hero_pkg:
        hero_pkg = max(centrality, key=lambda k: centrality[k]) if centrality else ""

    # Asignar capas topológicas (0..3) para flujo izquierda -> derecha limpio
    out_deg: Dict[str, int] = {p: 0 for p in ranked_pkgs}
    in_deg: Dict[str, int] = {p: 0 for p in ranked_pkgs}
    for ed in directed_edges:
        out_deg[ed["source"]] = out_deg.get(ed["source"], 0) + ed["weight"]
        in_deg[ed["target"]] = in_deg.get(ed["target"], 0) + ed["weight"]

    layer_of: Dict[str, int] = {}
    for p in ranked_pkgs:
        if p == hero_pkg:
            layer_of[p] = 0
        elif in_deg[p] > 0 and out_deg[p] == 0:
            layer_of[p] = 3
        elif out_deg[p] >= in_deg[p]:
            layer_of[p] = 1
        else:
            layer_of[p] = 2

    nodes: List[Dict[str, Any]] = []
    for pkg in ranked_pkgs:
        count = len(pkg_files[pkg])
        is_h = (pkg == hero_pkg)
        stems = [p.stem for p in sorted(pkg_files[pkg]) if p.stem not in ("__init__", "index")]
        chosen: List[str] = []
        cur_len = 0
        for st in stems:
            add_len = len(st) + (2 if chosen else 0)
            if cur_len + add_len > 36 and chosen:
                break
            chosen.append(st)
            cur_len += add_len
            if len(chosen) >= 3:
                break
        if len(stems) > len(chosen) and chosen:
            desc = ", ".join(chosen) + f" (+{len(stems) - len(chosen)})"
        else:
            desc = ", ".join(chosen) or f"{count} modulos {lang_label}"
        nodes.append({
            "id": pkg,
            "label": pkg,
            "role": "service",
            "shape": "folder",
            "layer_index": layer_of.get(pkg, 1),
            "badge": f"{count} {ext_badge}",
            "icon": icon_name,
            "description": desc,
            "is_hero": is_h,
            "width": 236.0,
            "height": 114.0,
        })

    for ed in directed_edges:
        ed["relation_type"] = "critical" if (ed["source"] == hero_pkg or ed["target"] == hero_pkg) else "sync"

    return {
        "title": title or f"{root.name.upper()} — MAPA DE MÓDULOS ({lang_label.upper()} AST)",
        "nodes": nodes,
        "edges": directed_edges,
        "summary": f"{len(nodes)} paquetes {lang_label} y {len(directed_edges)} dependencias AST detectadas en {root.name}.",
    }
