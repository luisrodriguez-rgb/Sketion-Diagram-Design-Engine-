"""
Sketion Input Adapter — Repository AST Scanner -> Mapa de Módulos y Dependencias (v12.1)
Inspecciona paquetes Python reales mediante `ast` y construye un grafo de carpetas
(`shape="folder"`) con aristas de importación verificadas.
"""

import ast
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple


IGNORED_DIRS: Set[str] = {
    ".git", ".github", ".venv", "venv", "env", "__pycache__", "node_modules",
    ".codebase-memory", "tests", "docs", "assets", "outputs", "examples",
    "scripts", "references", "templates", "templates_2", "build", "dist",
    "engines", "rendering", "architecture",
}


def scan_repository(repo_path: str, title: Optional[str] = None, max_modules: int = 8) -> Dict[str, Any]:
    """Escanea paquetes Python de un repositorio y extrae dependencias reales vía AST."""
    root = Path(repo_path).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Directorio de repositorio no encontrado: {repo_path}")

    # 1. Descubrir paquetes Python de primer nivel
    pkg_files: Dict[str, List[Path]] = {}
    for entry in sorted(root.iterdir()):
        if not entry.is_dir():
            continue
        name = entry.name
        if name.startswith(".") or name in IGNORED_DIRS or name.startswith("AUDITORIA_"):
            continue
        py_list = [p for p in entry.rglob("*.py") if "__pycache__" not in p.parts]
        if py_list:
            pkg_files[name] = py_list

    # Priorizar paquetes con mayor número de módulos .py (siempre manteniendo sketion si existe)
    ranked_pkgs = sorted(
        pkg_files.keys(),
        key=lambda k: (1 if k == "sketion" else 0, len(pkg_files[k]), k),
        reverse=True,
    )[:max_modules]
    active_set = set(ranked_pkgs)

    # 2. Extraer aristas de importación reales usando AST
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

    # 3. Romper ciclos bidireccionales manteniendo la dirección dominante para DAG limpio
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

    hero_pkg = "sketion" if "sketion" in active_set else (
        max(centrality, key=lambda k: centrality[k]) if centrality else ""
    )

    # 4. Asignar capas topológicas (layer_index 0..3) para flujo izquierda -> derecha limpio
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

    # Mantener solo aristas hacia adelante (o mismo nivel distinto) para evitar retrocesos largos
    nodes: List[Dict[str, Any]] = []
    for pkg in ranked_pkgs:
        count = len(pkg_files[pkg])
        is_h = (pkg == hero_pkg)
        stems = [p.stem for p in sorted(pkg_files[pkg]) if p.stem != "__init__"]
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
            desc = ", ".join(chosen) or f"{count} modulos Python"
        nodes.append({
            "id": pkg,
            "label": pkg,
            "role": "service",
            "shape": "folder",
            "layer_index": layer_of.get(pkg, 1),
            "badge": f"{count} .py",
            "icon": "brand:python",
            "description": desc,
            "is_hero": is_h,
            "width": 236.0,
            "height": 114.0,
        })

    for ed in directed_edges:
        if ed["source"] == hero_pkg or ed["target"] == hero_pkg:
            ed["relation_type"] = "critical"
        else:
            ed["relation_type"] = "sync"

    return {
        "title": title or f"{root.name.upper()} — MAPA DE MÓDULOS (AST)",
        "nodes": nodes,
        "edges": directed_edges,
        "summary": f"{len(nodes)} paquetes Python y {len(directed_edges)} dependencias AST detectadas en {root.name}.",
    }
