"""
Sketion Input Adapter — Terraform (.tf / HCL) -> Topología Cloud Polimórfica (v12.4)
Parser HCL ligero 100% stdlib que extrae `resource`, `module` y `data` junto con
dependencias explícitas (`depends_on`) e implícitas (referencias `type.name.attr` / `module.name`).
"""

import re
from typing import Any, Dict, List, Optional, Set, Tuple


def _classify_tf_resource(res_type: str, res_name: str) -> Tuple[str, str, str, int, str]:
    """Clasifica un recurso Terraform en (shape, role, badge, layer_index, icon_hint)."""
    blob = f"{res_type} {res_name}".lower()
    if any(k in blob for k in ("cloudfront", "cdn", "waf", "api_gateway", "apigateway", "lb", "alb", "nlb", "ingress", "firewall", "security_group", "route53", "dns")):
        return "security", "security", "EDGE / NET", 0, "shield"
    if any(k in blob for k in ("vpc", "subnet", "vnet", "network", "nat_gateway", "internet_gateway")):
        return "cloud", "service", "CLOUD NET", 0, "cloud"
    if any(k in blob for k in ("rds", "db_instance", "aurora", "postgres", "mysql", "dynamodb", "sql_database", "redis", "elasticache", "s3_bucket", "storage_bucket", "firestore", "cosmos", "bigquery", "redshift")):
        ico = "brand:postgresql" if ("postgres" in blob or "rds" in blob or "aurora" in blob) else ("brand:redis" if ("redis" in blob or "elasticache" in blob) else "database")
        return "database", "database", "DATA STORE", 3, ico
    if any(k in blob for k in ("sqs", "sns", "kinesis", "msk", "kafka", "eventbridge", "pubsub", "servicebus", "queue")):
        ico = "brand:kafka" if ("msk" in blob or "kafka" in blob) else "queue"
        return "queue", "stream", "MESSAGING", 2, ico
    if any(k in blob for k in ("iam", "kms", "secret", "vault", "parameter", "certificate", "acm", "policy")):
        return "document", "service", "IAM / SECRET", 3, "key"
    if any(k in blob for k in ("lambda", "ecs", "eks", "fargate", "ec2", "instance", "cloud_run", "app_service", "function", "container", "gke", "aks")):
        ico = "brand:kubernetes" if any(k in blob for k in ("eks", "gke", "aks")) else ("brand:aws" if "aws_" in blob else "server")
        return "hexagon", "service", "COMPUTE", 1, ico
    if res_type == "module":
        return "folder", "service", "TF MODULE", 1, "layers"
    return "hexagon", "service", "RESOURCE", 2, "cloud"


def _extract_balanced_blocks(hcl: str) -> List[Tuple[str, str, str, str]]:
    """Extrae bloques de primer nivel `resource|module|data` con su cuerpo entre llaves balanceadas."""
    # Eliminar comentarios # y //
    cleaned = re.sub(r"(?m)^\s*(?:#|//).*$", "", hcl or "")
    cleaned = re.sub(r"/\*.*?\*/", "", cleaned, flags=re.DOTALL)

    header_re = re.compile(
        r'\b(resource|data)\s+"([^"]+)"\s+"([^"]+)"\s*\{|\b(module)\s+"([^"]+)"\s*\{',
        flags=re.MULTILINE,
    )
    blocks: List[Tuple[str, str, str, str]] = []
    pos = 0
    while True:
        m = header_re.search(cleaned, pos)
        if not m:
            break
        if m.group(1):
            kind, rtype, rname = m.group(1), m.group(2), m.group(3)
        else:
            kind, rtype, rname = "module", "module", m.group(5)

        brace_start = m.end() - 1
        depth = 0
        i = brace_start
        while i < len(cleaned):
            ch = cleaned[i]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        body = cleaned[brace_start + 1:i]
        blocks.append((kind, rtype, rname, body))
        pos = i + 1
    return blocks


def parse_terraform_hcl(text: str, title: Optional[str] = None) -> Dict[str, Any]:
    """Convierte archivos Terraform (.tf) en una topología cloud polimórfica conectada."""
    blocks = _extract_balanced_blocks(text)
    if not blocks:
        return {
            "title": title or "TERRAFORM — CLOUD INFRASTRUCTURE",
            "nodes": [],
            "edges": [],
            "summary": "No se encontraron bloques resource/module/data en el HCL.",
        }

    # Registrar identificadores direccionables (aws_rds.main, module.vpc, data.aws_ami.ubuntu)
    id_lookup: Dict[str, str] = {}
    records: List[Dict[str, Any]] = []
    for kind, rtype, rname, body in blocks[:12]:
        nid = f"module_{rname}" if kind == "module" else f"{rtype}_{rname}"
        nid = re.sub(r"[^a-zA-Z0-9_]", "_", nid)
        addr = f"module.{rname}" if kind == "module" else (f"data.{rtype}.{rname}" if kind == "data" else f"{rtype}.{rname}")
        id_lookup[addr] = nid
        records.append({
            "id": nid,
            "kind": kind,
            "rtype": rtype,
            "rname": rname,
            "addr": addr,
            "body": body,
        })

    # Extraer aristas explícitas (depends_on) e implícitas (referencias HCL dentro del bloque)
    edges: List[Dict[str, Any]] = []
    seen_edges: Set[Tuple[str, str]] = set()
    centrality: Dict[str, int] = {r["id"]: 0 for r in records}

    for rec in records:
        body = rec["body"]
        src_id = rec["id"]

        # 1. depends_on = [aws_db_instance.main, module.vpc]
        dep_m = re.search(r"depends_on\s*=\s*\[([^\]]+)\]", body, flags=re.DOTALL)
        if dep_m:
            for tok in re.findall(r"[A-Za-z_][\w]*\.[A-Za-z_][\w]*(?:\.[A-Za-z_][\w]*)?", dep_m.group(1)):
                target_id = id_lookup.get(tok)
                if target_id and target_id != src_id and (src_id, target_id) not in seen_edges:
                    seen_edges.add((src_id, target_id))
                    centrality[src_id] += 1
                    centrality[target_id] += 1
                    edges.append({"source": src_id, "target": target_id, "label": "depends_on", "relation_type": "sync"})

        # 2. Referencias implícitas en atributos (ej. vpc_id = module.vpc.vpc_id, endpoint = aws_db_instance.ledger.endpoint)
        for addr, target_id in id_lookup.items():
            if target_id == src_id:
                continue
            if re.search(r"(?<![A-Za-z0-9_])" + re.escape(addr) + r"(?:\b|\.)", body):
                # En Terraform el recurso que referencia suele depender del referenciado;
                # en arquitectura cloud el tráfico fluye Edge -> Compute -> Data, así que orientamos por capa
                if (src_id, target_id) not in seen_edges and (target_id, src_id) not in seen_edges:
                    seen_edges.add((src_id, target_id))
                    centrality[src_id] += 1
                    centrality[target_id] += 1
                    edges.append({"source": src_id, "target": target_id, "label": "ref", "relation_type": "sync"})

    # Elegir nodo Hero (mayor centralidad, priorizando compute/hexagon)
    hero_id = records[0]["id"]
    best_score = -1
    layer_by_id: Dict[str, int] = {}
    nodes: List[Dict[str, Any]] = []
    for rec in records:
        shape, role, badge, layer_idx, icon_hint = _classify_tf_resource(rec["rtype"], rec["rname"])
        layer_by_id[rec["id"]] = layer_idx
        score = centrality.get(rec["id"], 0) + (3 if shape == "hexagon" else 0)
        if score > best_score:
            best_score = score
            hero_id = rec["id"]

    # Orientar aristas de capa menor -> capa mayor para flujo limpio izquierda -> derecha
    oriented_edges: List[Dict[str, Any]] = []
    seen_oriented: Set[Tuple[str, str]] = set()
    for ed in edges:
        s_id, t_id = ed["source"], ed["target"]
        if layer_by_id.get(s_id, 1) > layer_by_id.get(t_id, 1):
            s_id, t_id = t_id, s_id
        if (s_id, t_id) in seen_oriented or s_id == t_id:
            continue
        seen_oriented.add((s_id, t_id))
        oriented_edges.append({
            "source": s_id,
            "target": t_id,
            "label": ed["label"],
            "relation_type": "critical" if (s_id == hero_id or t_id == hero_id) else "sync",
        })

    for rec in records:
        shape, role, badge, layer_idx, icon_hint = _classify_tf_resource(rec["rtype"], rec["rname"])
        is_h = (rec["id"] == hero_id)
        pretty_name = rec["rname"].replace("_", " ").replace("-", " ").title()
        desc = f"{rec['rtype']}" if rec["kind"] != "module" else f"module.{rec['rname']}"
        nodes.append({
            "id": rec["id"],
            "label": pretty_name[:28],
            "role": role,
            "shape": shape,
            "layer_index": layer_idx,
            "badge": "CORE HERO" if is_h else badge,
            "icon": icon_hint,
            "description": desc[:38],
            "is_hero": is_h,
            "width": 240.0,
            "height": 114.0,
        })

    provider_hint = "CLOUD"
    all_types = " ".join(r["rtype"].lower() for r in records)
    if "aws_" in all_types:
        provider_hint = "AWS"
    elif "google_" in all_types:
        provider_hint = "GCP"
    elif "azurerm_" in all_types:
        provider_hint = "AZURE"

    return {
        "title": title or f"TERRAFORM ({provider_hint}) — INFRASTRUCTURE AS CODE",
        "nodes": nodes,
        "edges": oriented_edges,
        "summary": f"{len(nodes)} recursos/módulos Terraform ({provider_hint}) y {len(oriented_edges)} dependencias HCL detectadas.",
    }
