"""
Sketion Input Adapter — SQL DDL & Prisma Schema -> ER Data Model (v12.1)
Parser determinista 100% stdlib que extrae tablas, tipos de datos, llaves [PK]/[FK]
y relaciones de cardinalidad desde scripts SQL DDL o esquemas Prisma.
"""

import re
from typing import Any, Dict, List, Optional, Set, Tuple


def _strip_sql_comments(sql: str) -> str:
    no_block = re.sub(r"/\*.*?\*/", " ", sql, flags=re.DOTALL)
    no_line = re.sub(r"--[^\n]*", "", no_block)
    return no_line


def _split_top_level_commas(body: str) -> List[str]:
    parts: List[str] = []
    buf: List[str] = []
    depth = 0
    in_sq = False
    in_dq = False
    for ch in body:
        if ch == "'" and not in_dq:
            in_sq = not in_sq
        elif ch == '"' and not in_sq:
            in_dq = not in_dq
        elif not in_sq and not in_dq:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth = max(0, depth - 1)
            elif ch == "," and depth == 0:
                piece = "".join(buf).strip()
                if piece:
                    parts.append(piece)
                buf = []
                continue
        buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def _clean_ident(raw: str) -> str:
    s = raw.strip().strip('"`[]')
    if "." in s:
        s = s.split(".")[-1].strip('"`[]')
    return s


def _extract_create_tables(sql: str) -> List[Tuple[str, str]]:
    """Extrae pares (table_name, inner_body) respetando paréntesis balanceados."""
    results: List[Tuple[str, str]] = []
    pattern = re.compile(
        r"\bCREATE\s+(?:TEMP(?:ORARY)?\s+)?TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([\"`\[\]\w.]+)\s*\(",
        flags=re.IGNORECASE,
    )
    pos = 0
    while True:
        m = pattern.search(sql, pos)
        if not m:
            break
        tname = _clean_ident(m.group(1))
        idx = m.end()
        depth = 1
        start = idx
        while idx < len(sql) and depth > 0:
            ch = sql[idx]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            idx += 1
        if depth == 0:
            results.append((tname, sql[start:idx - 1]))
        pos = idx
    return results


def parse_sql_ddl(sql_text: str, title: Optional[str] = None) -> Dict[str, Any]:
    """Convierte sentencias SQL DDL (`CREATE TABLE`, `ALTER TABLE`) en payload ER_DATA_MODEL."""
    cleaned = _strip_sql_comments(sql_text or "")
    raw_tables = _extract_create_tables(cleaned)

    tables_fields: Dict[str, List[Tuple[str, str]]] = {}
    pk_cols: Dict[str, Set[str]] = {}
    fk_cols: Dict[str, Set[str]] = {}
    relationships: List[Dict[str, str]] = []
    seen_rels: Set[Tuple[str, str, str]] = set()
    table_order: List[str] = []

    for tname, body in raw_tables[:8]:
        if tname not in tables_fields:
            table_order.append(tname)
            tables_fields[tname] = []
            pk_cols[tname] = set()
            fk_cols[tname] = set()

        for clause in _split_top_level_commas(body):
            up = clause.upper().strip()
            # Table-level PRIMARY KEY (...)
            m_tpk = re.match(r"^(?:CONSTRAINT\s+\S+\s+)?PRIMARY\s+KEY\s*\(([^)]+)\)", clause, flags=re.IGNORECASE)
            if m_tpk:
                for col in m_tpk.group(1).split(","):
                    pk_cols[tname].add(_clean_ident(col))
                continue

            # Table-level FOREIGN KEY (col) REFERENCES ref_table(ref_col)
            m_tfk = re.match(
                r"^(?:CONSTRAINT\s+\S+\s+)?FOREIGN\s+KEY\s*\(([^)]+)\)\s+REFERENCES\s+([\"`\[\]\w.]+)",
                clause,
                flags=re.IGNORECASE,
            )
            if m_tfk:
                col_n = _clean_ident(m_tfk.group(1).split(",")[0])
                ref_t = _clean_ident(m_tfk.group(2))
                fk_cols[tname].add(col_n)
                rk = (ref_t.lower(), tname.lower(), col_n.lower())
                if rk not in seen_rels:
                    seen_rels.add(rk)
                    relationships.append({"from": ref_t, "to": tname, "cardinality": f"1:N {col_n}"})
                continue

            if up.startswith(("CONSTRAINT ", "UNIQUE ", "CHECK ", "INDEX ", "KEY ")):
                continue

            # Column definition: <name> <type...> [constraints...]
            m_col = re.match(
                r"^([\"`\[\]\w]+)\s+([A-Za-z][A-Za-z0-9_ ]*(?:\([^)]*\))?)(.*)$",
                clause.strip(),
                flags=re.IGNORECASE | re.DOTALL,
            )
            if not m_col:
                continue
            cname = _clean_ident(m_col.group(1))
            rest_all = f"{m_col.group(2)} {m_col.group(3)}".strip()
            # Extraer tipo de dato limpio (antes de NOT NULL / PRIMARY / UNIQUE / DEFAULT / REFERENCES / CHECK)
            m_type = re.match(
                r"^([A-Za-z][A-Za-z0-9_]*(?:\s+PRECISION|\s+VARYING)?(?:\s*\([^)]*\))?)",
                rest_all,
                flags=re.IGNORECASE,
            )
            ctype = (m_type.group(1).upper().replace("  ", " ") if m_type else "VARCHAR")[:22]

            if re.search(r"\bPRIMARY\s+KEY\b", rest_all, flags=re.IGNORECASE):
                pk_cols[tname].add(cname)

            m_ref = re.search(r"\bREFERENCES\s+([\"`\[\]\w.]+)", rest_all, flags=re.IGNORECASE)
            if m_ref:
                ref_t = _clean_ident(m_ref.group(1))
                fk_cols[tname].add(cname)
                rk = (ref_t.lower(), tname.lower(), cname.lower())
                if rk not in seen_rels:
                    seen_rels.add(rk)
                    relationships.append({"from": ref_t, "to": tname, "cardinality": f"1:N {cname}"})

            tables_fields[tname].append((cname, ctype))

    # Capturar ALTER TABLE ... ADD CONSTRAINT ... FOREIGN KEY (...) REFERENCES ...
    for m_alt in re.finditer(
        r"\bALTER\s+TABLE\s+([\"`\[\]\w.]+)\s+ADD\s+(?:CONSTRAINT\s+\S+\s+)?FOREIGN\s+KEY\s*\(([^)]+)\)\s+REFERENCES\s+([\"`\[\]\w.]+)",
        cleaned,
        flags=re.IGNORECASE,
    ):
        tname = _clean_ident(m_alt.group(1))
        col_n = _clean_ident(m_alt.group(2).split(",")[0])
        ref_t = _clean_ident(m_alt.group(3))
        if tname in fk_cols:
            fk_cols[tname].add(col_n)
        rk = (ref_t.lower(), tname.lower(), col_n.lower())
        if rk not in seen_rels:
            seen_rels.add(rk)
            relationships.append({"from": ref_t, "to": tname, "cardinality": f"1:N {col_n}"})

    # Calcular tabla Hero (mayor grado de relaciones)
    deg: Dict[str, int] = {t.lower(): 0 for t in table_order}
    for rel in relationships:
        for end in (rel["from"].lower(), rel["to"].lower()):
            if end in deg:
                deg[end] += 1
    hero_key = max(deg, key=lambda k: deg[k]) if deg else ""

    entities: List[Dict[str, Any]] = []
    for idx, tname in enumerate(table_order):
        tagged_fields: List[Tuple[str, str]] = []
        for cname, ctype in tables_fields[tname][:6]:
            tags: List[str] = []
            if cname in pk_cols[tname]:
                tags.append("[PK]")
            if cname in fk_cols[tname]:
                tags.append("[FK]")
            display_type = f"{ctype} {' '.join(tags)}".strip()
            tagged_fields.append((cname, display_type))
        if not tagged_fields:
            tagged_fields = [("id", "UUID [PK]")]
        entities.append({
            "name": tname,
            "fields": tagged_fields,
            "is_hero": (tname.lower() == hero_key) if hero_key and deg.get(hero_key, 0) > 0 else (idx == 0),
        })

    return {
        "title": title or "SQL DDL — MODELO ENTIDAD-RELACIÓN",
        "entities": entities,
        "relationships": relationships[:8],
    }


def parse_prisma_schema(prisma_text: str, title: Optional[str] = None) -> Dict[str, Any]:
    """Convierte un esquema Prisma (`model ... { ... }`) en payload ER_DATA_MODEL."""
    cleaned = re.sub(r"//[^\n]*", "", prisma_text or "")
    models = re.findall(r"\bmodel\s+([A-Za-z_]\w*)\s*\{([^}]*)\}", cleaned, flags=re.DOTALL)
    model_names_low = {m[0].lower(): m[0] for m in models}

    tables_fields: Dict[str, List[Tuple[str, str]]] = {}
    fk_cols: Dict[str, Set[str]] = {}
    relationships: List[Dict[str, str]] = []
    seen_rels: Set[Tuple[str, str, str]] = set()
    order: List[str] = []

    for mname, body in models[:8]:
        order.append(mname)
        tables_fields[mname] = []
        fk_cols[mname] = set()
        raw_lines = [ln.strip() for ln in body.splitlines() if ln.strip() and not ln.strip().startswith("@@")]

        # Primera pasada: detectar @relation(fields: [fk], references: [id])
        for ln in raw_lines:
            m_rel = re.search(r"@relation\s*\([^)]*fields\s*:\s*\[([^\]]+)\]", ln)
            parts = ln.split()
            if m_rel and len(parts) >= 2:
                target_type = parts[1].rstrip("?[]")
                fk_name = m_rel.group(1).split(",")[0].strip()
                fk_cols[mname].add(fk_name)
                ref_name = model_names_low.get(target_type.lower(), target_type)
                card = "1:1" if "@unique" in ln else "1:N"
                rk = (ref_name.lower(), mname.lower(), fk_name.lower())
                if rk not in seen_rels:
                    seen_rels.add(rk)
                    relationships.append({"from": ref_name, "to": mname, "cardinality": f"{card} {fk_name}"})

        # Segunda pasada: campos escalares (omitir campos de navegación virtual)
        for ln in raw_lines:
            parts = ln.split()
            if len(parts) < 2:
                continue
            fname, ftype_raw = parts[0], parts[1]
            base_type = ftype_raw.rstrip("?[]")
            if base_type.lower() in model_names_low:
                continue
            tags: List[str] = []
            if "@id" in ln:
                tags.append("[PK]")
            if fname in fk_cols[mname]:
                tags.append("[FK]")
            disp = f"{base_type.upper()} {' '.join(tags)}".strip()
            tables_fields[mname].append((fname, disp))

    deg: Dict[str, int] = {m.lower(): 0 for m in order}
    for rel in relationships:
        for end in (rel["from"].lower(), rel["to"].lower()):
            if end in deg:
                deg[end] += 1
    hero_key = max(deg, key=lambda k: deg[k]) if deg else ""

    entities: List[Dict[str, Any]] = []
    for idx, mname in enumerate(order):
        flds = tables_fields[mname][:6] or [("id", "STRING [PK]")]
        entities.append({
            "name": mname,
            "fields": flds,
            "is_hero": (mname.lower() == hero_key) if hero_key and deg.get(hero_key, 0) > 0 else (idx == 0),
        })

    return {
        "title": title or "PRISMA SCHEMA — MODELO ENTIDAD-RELACIÓN",
        "entities": entities,
        "relationships": relationships[:8],
    }
