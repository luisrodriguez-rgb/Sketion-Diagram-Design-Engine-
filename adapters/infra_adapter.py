"""
Sketion Input Adapter — Docker Compose, Kubernetes YAML & OpenAPI -> Topologías Polimórficas (v12.1)
Parser YAML ligero 100% stdlib (sin dependencia de PyYAML) + soporte JSON nativo.
"""

import json
import re
import textwrap
from typing import Any, Dict, List, Optional, Tuple


def _parse_scalar(val: str) -> Any:
    s = val.strip()
    if not s or s in ("null", "~", "None"):
        return None
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        return s[1:-1]
    if s.lower() == "true":
        return True
    if s.lower() == "false":
        return False
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(p) for p in inner.split(",")]
    if s.startswith("{") and s.endswith("}"):
        try:
            return json.loads(s)
        except json.JSONDecodeError:
            return s
    try:
        return int(s)
    except ValueError:
        try:
            return float(s)
        except ValueError:
            return s


def _strip_yaml_comment(line: str) -> str:
    in_sq = False
    in_dq = False
    for idx, ch in enumerate(line):
        if ch == "'" and not in_dq:
            in_sq = not in_sq
        elif ch == '"' and not in_sq:
            in_dq = not in_dq
        elif ch == "#" and not in_sq and not in_dq:
            if idx == 0 or line[idx - 1].isspace():
                return line[:idx].rstrip()
    return line.rstrip()


def _parse_yaml_block(lines: List[Tuple[int, str]], start: int, min_indent: int) -> Tuple[Any, int]:
    if start >= len(lines):
        return {}, start
    first_indent, first_txt = lines[start]
    if first_indent < min_indent:
        return {}, start

    # Lista YAML
    if first_txt.startswith("- ") or first_txt == "-":
        arr: List[Any] = []
        i = start
        while i < len(lines):
            ind, txt = lines[i]
            if ind < first_indent:
                break
            if ind > first_indent or not (txt.startswith("- ") or txt == "-"):
                break
            item_rest = txt[2:].strip() if txt.startswith("- ") else ""
            i += 1
            if not item_rest:
                if i < len(lines) and lines[i][0] > ind:
                    val, i = _parse_yaml_block(lines, i, ind + 1)
                    arr.append(val)
                else:
                    arr.append(None)
            elif ":" in item_rest and not item_rest.startswith(('"', "'", "[")):
                k_part, v_part = item_rest.split(":", 1)
                obj: Dict[str, Any] = {}
                k_clean = k_part.strip().strip('"\'')
                v_str = v_part.strip()
                if v_str:
                    obj[k_clean] = _parse_scalar(v_str)
                elif i < len(lines) and lines[i][0] > ind + 1:
                    sub, i = _parse_yaml_block(lines, i, ind + 2)
                    obj[k_clean] = sub
                else:
                    obj[k_clean] = None
                if i < len(lines) and lines[i][0] >= ind + 2:
                    extra, i = _parse_yaml_block(lines, i, ind + 2)
                    if isinstance(extra, dict):
                        obj.update(extra)
                arr.append(obj)
            else:
                arr.append(_parse_scalar(item_rest))
        return arr, i

    # Mapa YAML
    mapping: Dict[str, Any] = {}
    i = start
    while i < len(lines):
        ind, txt = lines[i]
        if ind < first_indent:
            break
        if ind > first_indent:
            i += 1
            continue
        if txt.startswith("- ") or ":" not in txt:
            break
        k_part, v_part = txt.split(":", 1)
        k_clean = k_part.strip().strip('"\'')
        v_str = v_part.strip()
        i += 1
        if v_str and v_str not in ("|", ">", "|-", ">-"):
            mapping[k_clean] = _parse_scalar(v_str)
        elif i < len(lines) and lines[i][0] > ind:
            sub, i = _parse_yaml_block(lines, i, ind + 1)
            mapping[k_clean] = sub
        else:
            mapping[k_clean] = {}
    return mapping, i


def parse_yaml_documents(text: str) -> List[Any]:
    """Parsea uno o varios documentos YAML/JSON sin dependencias externas."""
    stripped = textwrap.dedent(text or "").strip()
    if not stripped:
        return []
    if stripped.startswith(("{", "[")):
        try:
            return [json.loads(stripped)]
        except json.JSONDecodeError:
            pass

    docs: List[Any] = []
    chunks = re.split(r"(?m)^\s*---\s*$", stripped)
    for chunk in chunks:
        cleaned_lines: List[Tuple[int, str]] = []
        for raw_ln in chunk.splitlines():
            ln = _strip_yaml_comment(raw_ln)
            if not ln.strip() or ln.strip() == "...":
                continue
            indent = len(ln) - len(ln.lstrip(" "))
            cleaned_lines.append((indent, ln.strip()))
        if cleaned_lines:
            parsed, _ = _parse_yaml_block(cleaned_lines, 0, 0)
            if parsed:
                docs.append(parsed)
    return docs


def _classify_service_shape(name: str, image: str) -> Tuple[str, str, str]:
    blob = f"{name} {image}".lower()
    if any(k in blob for k in ("postgres", "mysql", "mariadb", "mongo", "redis", "clickhouse", "minio", "db", "elastic", "qdrant", "supabase")):
        return "database", "database", "DATABASE"
    if any(k in blob for k in ("kafka", "rabbitmq", "nats", "redpanda", "pulsar", "broker", "queue")):
        return "queue", "stream", "STREAMING"
    if any(k in blob for k in ("nginx", "traefik", "envoy", "caddy", "haproxy", "waf", "cloudflare", "gateway")):
        return "security", "security", "GATEWAY"
    if any(k in blob for k in ("next", "react", "frontend", "web", "ui", "portal", "vue", "angular")):
        return "browser", "actor", "FRONTEND"
    return "hexagon", "service", "SERVICE"


def parse_docker_compose(text: str, title: Optional[str] = None) -> Dict[str, Any]:
    """Convierte un `docker-compose.yml` en nodos polimórficos + aristas `depends_on`."""
    docs = parse_yaml_documents(text)
    root = docs[0] if docs and isinstance(docs[0], dict) else {}
    services = root.get("services") if isinstance(root.get("services"), dict) else {}
    if not services:
        # Formato compose v1 sin clave `services:`
        services = {k: v for k, v in root.items() if isinstance(v, dict) and ("image" in v or "build" in v)}

    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []
    svc_names = list(services.keys())[:10]
    dep_in: Dict[str, int] = {s: 0 for s in svc_names}
    dep_out: Dict[str, int] = {s: 0 for s in svc_names}

    for sname in svc_names:
        cfg = services.get(sname) or {}
        if not isinstance(cfg, dict):
            continue
        raw_deps = cfg.get("depends_on")
        deps: List[str] = []
        if isinstance(raw_deps, list):
            deps = [str(d) for d in raw_deps if str(d) in services]
        elif isinstance(raw_deps, dict):
            deps = [str(d) for d in raw_deps.keys() if str(d) in services]
        for dep in deps:
            edges.append({"source": sname, "target": dep, "label": "depends_on"})
            dep_out[sname] += 1
            if dep in dep_in:
                dep_in[dep] += 1

    # Elegir nodo Hero: servicio hexagon/service con mayor suma de conexiones
    hero_svc = ""
    best_deg = -1
    for sname in svc_names:
        cfg = services.get(sname) or {}
        img = str(cfg.get("image") or cfg.get("build") or "") if isinstance(cfg, dict) else ""
        shp, _, _ = _classify_service_shape(sname, img)
        score = dep_in.get(sname, 0) + dep_out.get(sname, 0) + (2 if shp == "hexagon" else 0)
        if score > best_deg:
            best_deg = score
            hero_svc = sname

    for sname in svc_names:
        cfg = services.get(sname) or {}
        img = str(cfg.get("image") or (cfg.get("build") if isinstance(cfg.get("build"), str) else "custom-build") or "") if isinstance(cfg, dict) else ""
        ports = cfg.get("ports") if isinstance(cfg, dict) else None
        port_hint = f" · {ports[0]}" if isinstance(ports, list) and ports else ""
        shape, role, badge = _classify_service_shape(sname, img)
        desc = f"{img.split('/')[-1][:28]}{port_hint}".strip(" ·")
        nodes.append({
            "id": sname,
            "label": sname.replace("_", " ").replace("-", " ").title(),
            "role": role,
            "shape": shape,
            "badge": "CORE HERO" if sname == hero_svc else badge,
            "description": desc or "Docker Service",
            "is_hero": (sname == hero_svc),
            "width": 235.0,
            "height": 124.0 if shape == "browser" else 112.0,
        })

    for ed in edges:
        if ed["source"] == hero_svc or ed["target"] == hero_svc:
            ed["relation_type"] = "critical"

    return {
        "title": title or "DOCKER COMPOSE — ARQUITECTURA DE SERVICIOS",
        "nodes": nodes,
        "edges": edges,
        "summary": f"{len(nodes)} servicios y {len(edges)} dependencias extraídas de docker-compose.",
    }


def parse_kubernetes_yaml(text: str, title: Optional[str] = None) -> Dict[str, Any]:
    """Convierte manifiestos Kubernetes (multi-doc `---`) en topología conectada."""
    docs = parse_yaml_documents(text)
    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []
    by_kind: Dict[str, List[str]] = {}
    node_ids: Dict[str, str] = {}

    for idx, doc in enumerate(docs[:10]):
        if not isinstance(doc, dict) or not doc.get("kind"):
            continue
        kind = str(doc.get("kind")).strip()
        meta = doc.get("metadata") if isinstance(doc.get("metadata"), dict) else {}
        name = str(meta.get("name") or f"{kind.lower()}-{idx+1}")
        nid = f"{kind.lower()}_{name}"
        spec = doc.get("spec") if isinstance(doc.get("spec"), dict) else {}

        k_low = kind.lower()
        if k_low == "ingress":
            shape, role, badge, desc = "security", "security", "K8S INGRESS", "HTTP/TLS Routing"
        elif k_low == "service":
            shape, role, badge, desc = "hexagon", "service", "K8S SERVICE", str(spec.get("type") or "ClusterIP")
        elif k_low == "statefulset":
            shape, role, badge, desc = "database", "database", "STATEFULSET", f"Replicas: {spec.get('replicas', 1)}"
        elif k_low in ("configmap", "secret"):
            shape, role, badge, desc = "document", "service", kind.upper(), "Runtime Config"
        else:
            shape, role, badge, desc = "hexagon", "service", kind.upper(), f"Replicas: {spec.get('replicas', 1)}"

        nodes.append({
            "id": nid,
            "label": name,
            "role": role,
            "shape": shape,
            "badge": badge,
            "description": desc,
            "is_hero": (k_low == "deployment" and not any(n["is_hero"] for n in nodes)),
            "width": 230.0,
            "height": 110.0,
        })
        by_kind.setdefault(k_low, []).append(nid)
        node_ids[name] = nid

    # Conectar Ingress -> Service -> Deployment/StatefulSet -> ConfigMap/Secret
    ingresses = by_kind.get("ingress", [])
    services = by_kind.get("service", [])
    workloads = by_kind.get("deployment", []) + by_kind.get("statefulset", [])
    configs = by_kind.get("configmap", []) + by_kind.get("secret", [])

    for ing in ingresses:
        for svc in services[:2]:
            edges.append({"source": ing, "target": svc, "label": "routes", "relation_type": "critical"})
    for svc in services:
        for wl in workloads[:2]:
            edges.append({"source": svc, "target": wl, "label": "targets", "relation_type": "sync"})
    for wl in workloads[:2]:
        for cfg in configs[:2]:
            edges.append({"source": wl, "target": cfg, "label": "mounts", "relation_type": "sync"})

    return {
        "title": title or "KUBERNETES — TOPOLOGÍA DE MANIFIESTOS",
        "nodes": nodes,
        "edges": edges,
        "summary": f"{len(nodes)} recursos Kubernetes y {len(edges)} enlaces inferidos.",
    }


def parse_openapi(text: str, title: Optional[str] = None) -> Dict[str, Any]:
    """Convierte una especificación OpenAPI 3.x / Swagger 2.0 (JSON o YAML) en topología API."""
    docs = parse_yaml_documents(text)
    spec = docs[0] if docs and isinstance(docs[0], dict) else {}
    info = spec.get("info") if isinstance(spec.get("info"), dict) else {}
    api_title = title or str(info.get("title") or "OPENAPI SPECIFICATION").upper()
    api_ver = str(info.get("version") or "v1")

    paths = spec.get("paths") if isinstance(spec.get("paths"), dict) else {}
    grouped: Dict[str, List[str]] = {}
    for route, ops in paths.items():
        seg = [p for p in str(route).split("/") if p and not p.startswith("{")]
        resource = (seg[1] if len(seg) > 1 and seg[0].lower() in ("api", "v1", "v2") else (seg[0] if seg else "root")).lower()
        methods = [m.upper() for m in ops.keys() if m.lower() in ("get", "post", "put", "patch", "delete")] if isinstance(ops, dict) else ["GET"]
        grouped.setdefault(resource, []).append(f"{'/'.join(methods[:2])} {route}")

    nodes: List[Dict[str, Any]] = [
        {"id": "client", "label": "API Consumer", "role": "actor", "shape": "browser", "badge": "CLIENT", "description": f"OpenAPI {api_ver}", "is_hero": False, "width": 220.0, "height": 124.0},
        {"id": "gateway", "label": f"{api_title[:20]} GW", "role": "security", "shape": "security", "badge": "OPENAPI GW", "description": "Auth + Schema Validation", "is_hero": True, "width": 235.0, "height": 110.0},
    ]
    edges: List[Dict[str, Any]] = [
        {"source": "client", "target": "gateway", "label": "HTTPS", "relation_type": "critical"}
    ]

    for idx, (res_name, eps) in enumerate(list(grouped.items())[:5]):
        nid = f"res_{idx}"
        nodes.append({
            "id": nid,
            "label": f"{res_name.title()} Service",
            "role": "service",
            "shape": "hexagon",
            "badge": f"{len(eps)} OPS",
            "description": eps[0][:34],
            "is_hero": False,
            "width": 230.0,
            "height": 112.0,
        })
        edges.append({"source": "gateway", "target": nid, "label": f"/{res_name}", "relation_type": "sync"})

    components = spec.get("components") if isinstance(spec.get("components"), dict) else {}
    schemas = components.get("schemas") if isinstance(components.get("schemas"), dict) else (spec.get("definitions") if isinstance(spec.get("definitions"), dict) else {})
    if schemas:
        sc_names = ", ".join(list(schemas.keys())[:4])
        nodes.append({
            "id": "schemas",
            "label": "OpenAPI Schemas",
            "role": "service",
            "shape": "document",
            "badge": f"{len(schemas)} MODELS",
            "description": sc_names[:42],
            "is_hero": False,
            "width": 235.0,
            "height": 112.0,
        })
        if len(nodes) > 3:
            edges.append({"source": "res_0", "target": "schemas", "label": "validates", "relation_type": "sync"})

    return {
        "title": api_title,
        "nodes": nodes,
        "edges": edges,
        "summary": f"{len(paths)} endpoints agrupados en {len(grouped)} recursos OpenAPI.",
    }
