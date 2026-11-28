"""
Sketion Remote Asset & Curated Brand Logo Resolver (v12.0)

Conecta de forma segura, determinista y cacheada las bibliotecas vectoriales:
  - SVGL (https://api.svgl.app) -> Logos oficiales de marcas tech/cloud/IA/fintech (con variantes light/dark).
  - Iconify (https://api.iconify.design) -> Gateway unificado a 200k+ SVGs de Iconoir, Lucide, Simple Icons y Logos.

Estrategia en 3 niveles (0 ms en CI/offline, descarga bajo demanda opcional):
  1. Pack curado offline en el repositorio (`assets/brands/` y `assets/icons/`).
  2. Caché en disco fuera del repo (`$SKETION_ASSET_CACHE_DIR` o `~/.cache/sketion/assets`).
  3. Descarga remota segura (si `SKETION_REMOTE_ASSETS=1` o `allow_remote=True`, y nunca cuando `SKETION_OFFLINE=1`).

Todo SVG pasa por `sanitize_svg()` para eliminar scripts/handlers peligrosos y, en modo MONO,
convertir colores cromáticos a escala de grises estricta (chroma == 0).
"""

import hashlib
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Tuple


BUNDLED_ASSETS_DIR = Path(__file__).resolve().parents[1] / "assets"
BUNDLED_BRANDS_DIR = BUNDLED_ASSETS_DIR / "brands"
BUNDLED_ICONS_DIR = BUNDLED_ASSETS_DIR / "icons"

SVGL_BASE_URL = "https://api.svgl.app"
ICONIFY_BASE_URL = "https://api.iconify.design"

SUPPORTED_PREFIXES = ("brand", "svgl", "iconoir", "lucide", "simple-icons", "logos", "devicon")

# Mapa curado brand_id -> identificadores en SVGL e Iconify (logos & simple-icons)
BRAND_ASSET_MAP: Dict[str, Dict[str, str]] = {
    "aws": {"svgl": "aws_light", "svgl_dark": "aws_dark", "logos": "aws", "simple": "amazonwebservices"},
    "gcp": {"svgl": "google-cloud", "logos": "google-cloud", "simple": "googlecloud"},
    "azure": {"svgl": "azure", "logos": "microsoft-azure", "simple": "microsoftazure"},
    "cloudflare": {"svgl": "cloudflare", "logos": "cloudflare-icon", "simple": "cloudflare"},
    "digitalocean": {"svgl": "digitalocean", "logos": "digital-ocean-icon", "simple": "digitalocean"},
    "vercel": {"svgl": "vercel", "svgl_dark": "vercel_dark", "logos": "vercel-icon", "simple": "vercel"},
    "netlify": {"svgl": "netlify", "logos": "netlify-icon", "simple": "netlify"},
    "kubernetes": {"svgl": "kubernetes", "logos": "kubernetes", "simple": "kubernetes"},
    "docker": {"svgl": "docker", "logos": "docker-icon", "simple": "docker"},
    "terraform": {"svgl": "terraform", "logos": "terraform-icon", "simple": "terraform"},
    "github": {"svgl": "github_light", "svgl_dark": "github_dark", "logos": "github-icon", "simple": "github"},
    "gitlab": {"svgl": "gitlab", "logos": "gitlab", "simple": "gitlab"},
    "postgresql": {"svgl": "postgresql", "logos": "postgresql", "simple": "postgresql"},
    "aurora": {"svgl": "postgresql", "logos": "postgresql", "simple": "postgresql"},
    "redis": {"svgl": "redis", "logos": "redis", "simple": "redis"},
    "mongodb": {"svgl": "mongodb", "logos": "mongodb-icon", "simple": "mongodb"},
    "clickhouse": {"svgl": "clickhouse", "simple": "clickhouse"},
    "minio": {"logos": "minio", "simple": "minio"},
    "snowflake": {"logos": "snowflake-icon", "simple": "snowflake"},
    "supabase": {"svgl": "supabase", "logos": "supabase-icon", "simple": "supabase"},
    "firebase": {"svgl": "firebase", "logos": "firebase", "simple": "firebase"},
    "neon": {"svgl": "neon", "simple": "neon"},
    "kafka": {"logos": "kafka-icon", "simple": "apachekafka"},
    "rabbitmq": {"logos": "rabbitmq-icon", "simple": "rabbitmq"},
    "spark": {"logos": "apache-spark", "simple": "apachespark"},
    "stripe": {"svgl": "stripe", "logos": "stripe", "simple": "stripe"},
    "visa": {"logos": "visa", "simple": "visa"},
    "mastercard": {"logos": "mastercard", "simple": "mastercard"},
    "paypal": {"logos": "paypal", "simple": "paypal"},
    "prometheus": {"logos": "prometheus", "simple": "prometheus"},
    "grafana": {"logos": "grafana", "simple": "grafana"},
    "datadog": {"logos": "datadog", "simple": "datadog"},
    "sentry": {"svgl": "sentry", "logos": "sentry-icon", "simple": "sentry"},
    "react": {"svgl": "react_light", "svgl_dark": "react_dark", "logos": "react", "simple": "react"},
    "nextjs": {"svgl": "nextjs_icon_dark", "svgl_dark": "nextjs_icon_dark", "logos": "nextjs-icon", "simple": "nextdotjs"},
    "nodejs": {"svgl": "nodejs", "logos": "nodejs-icon", "simple": "nodedotjs"},
    "python": {"svgl": "python", "logos": "python", "simple": "python"},
    "typescript": {"svgl": "typescript", "logos": "typescript-icon", "simple": "typescript"},
    "fastapi": {"svgl": "fastapi", "logos": "fastapi-icon", "simple": "fastapi"},
    "graphql": {"svgl": "graphql", "logos": "graphql", "simple": "graphql"},
    "nginx": {"logos": "nginx", "simple": "nginx"},
    "openai": {"svgl": "openai", "svgl_dark": "openai_dark", "logos": "openai-icon", "simple": "openai"},
    "anthropic": {"svgl": "anthropic_black", "svgl_dark": "anthropic_white", "simple": "anthropic"},
    "gemini": {"svgl": "gemini", "simple": "googlegemini"},
    "whatsapp": {"svgl": "whatsapp", "logos": "whatsapp-icon", "simple": "whatsapp"},
    "slack": {"svgl": "slack", "logos": "slack-icon", "simple": "slack"},
    "figma": {"svgl": "figma", "logos": "figma", "simple": "figma"},
    "notion": {"svgl": "notion", "logos": "notion-icon", "simple": "notion"},
    "n8n": {"svgl": "n8n", "simple": "n8n"},
    "ollama": {"svgl": "ollama_light", "svgl_dark": "ollama_dark", "simple": "ollama"},
    "linear": {"svgl": "linear", "simple": "linear"},
    "tailwind": {"svgl": "tailwindcss", "logos": "tailwindcss-icon", "simple": "tailwindcss"},
}

_NAMED_COLORS_GRAY: Dict[str, str] = {
    "white": "#FFFFFF",
    "black": "#111111",
    "red": "#525252",
    "blue": "#404040",
    "green": "#4B4B4B",
    "yellow": "#A3A3A3",
    "orange": "#737373",
    "purple": "#525252",
    "pink": "#737373",
    "cyan": "#666666",
    "teal": "#525252",
    "indigo": "#404040",
}


def _hex_to_gray(hex_str: str) -> str:
    s = hex_str.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    elif len(s) == 4:
        s = "".join(c * 2 for c in s[:3])
    elif len(s) == 8:
        s = s[:6]
    if len(s) != 6:
        return "#333333"
    try:
        r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    except ValueError:
        return "#333333"
    lum = int(round(0.2126 * r + 0.7152 * g + 0.0722 * b))
    lum = max(0, min(255, lum))
    return f"#{lum:02X}{lum:02X}{lum:02X}"


def _monochrome_color_value(val: str, fallback: str) -> str:
    v = val.strip()
    low = v.lower()
    if not low or low in ("none", "transparent", "inherit") or low.startswith("url("):
        return val
    if low == "currentcolor":
        return fallback
    if low.startswith("#"):
        return _hex_to_gray(low)
    m_rgb = re.match(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", low)
    if m_rgb:
        r, g, b = int(m_rgb.group(1)), int(m_rgb.group(2)), int(m_rgb.group(3))
        lum = max(0, min(255, int(round(0.2126 * r + 0.7152 * g + 0.0722 * b))))
        return f"#{lum:02X}{lum:02X}{lum:02X}"
    return _NAMED_COLORS_GRAY.get(low, fallback)


def sanitize_svg(raw_svg: str,
                 color_override: Optional[str] = None,
                 monochrome_color: Optional[str] = None) -> Optional[str]:
    """
    Limpia SVG externos eliminando scripts, foreignObject y manejadores de eventos.
    Garantiza un viewBox válido y, en modo MONO, fuerza chroma == 0 en todo trazo/relleno.
    """
    if not raw_svg or "<svg" not in raw_svg.lower():
        return None

    cleaned = raw_svg.strip()
    cleaned = re.sub(r"<\?xml[^>]*\?>", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"<!DOCTYPE[^>]*>", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"<!--.*?-->", "", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"<script\b[^>]*>.*?</script>", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
    cleaned = re.sub(r"<foreignObject\b[^>]*>.*?</foreignObject>", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
    cleaned = re.sub(r'\s+on[a-z]+\s*=\s*"[^"]*"', "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+on[a-z]+\s*=\s*'[^']*'", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"javascript\s*:", "", cleaned, flags=re.IGNORECASE)

    m = re.search(r"<svg\b[^>]*>.*</svg>", cleaned, flags=re.DOTALL | re.IGNORECASE)
    if not m:
        return None
    svg = m.group(0).strip()

    # Asegurar viewBox válido en la etiqueta <svg ...>
    tag_end = svg.find(">")
    if tag_end > 0:
        open_tag = svg[:tag_end]
        if not re.search(r'\bviewBox\s*=', open_tag, flags=re.IGNORECASE):
            wm = re.search(r'\bwidth\s*=\s*["\']([\d.]+)', open_tag, flags=re.IGNORECASE)
            hm = re.search(r'\bheight\s*=\s*["\']([\d.]+)', open_tag, flags=re.IGNORECASE)
            nw = float(wm.group(1)) if wm else 24.0
            nh = float(hm.group(1)) if hm else 24.0
            open_tag = f'{open_tag} viewBox="0 0 {nw:g} {nh:g}"'
            svg = open_tag + svg[tag_end:]

    if monochrome_color or color_override:
        eff_color = monochrome_color or color_override
        svg = re.sub(r"currentColor", eff_color, svg, flags=re.IGNORECASE)

    if monochrome_color:
        def _repl_attr(match: re.Match) -> str:
            attr_name = match.group(1)
            quote = match.group(2)
            val = match.group(3)
            return f"{attr_name}={quote}{_monochrome_color_value(val, monochrome_color)}{quote}"

        svg = re.sub(
            r'\b(fill|stroke|stop-color)\s*=\s*(["\'])([^"\']*)\2',
            _repl_attr,
            svg,
            flags=re.IGNORECASE,
        )

        def _repl_style(match: re.Match) -> str:
            q = match.group(1)
            body = match.group(2)
            parts = []
            for item in body.split(";"):
                if ":" in item:
                    k, v = item.split(":", 1)
                    if k.strip().lower() in ("fill", "stroke", "stop-color", "color"):
                        v = _monochrome_color_value(v, monochrome_color)
                    parts.append(f"{k}:{v}")
                elif item.strip():
                    parts.append(item)
            return f"style={q}{';'.join(parts)}{q}"

        svg = re.sub(r'\bstyle\s*=\s*(["\'])([^"\']*)\1', _repl_style, svg, flags=re.IGNORECASE)

    return svg


class RemoteAssetResolver:
    """Resuelve logos e íconos SVG desde packs locales offline y APIs SVGL/Iconify."""

    _MEM_CACHE: Dict[str, str] = {}
    _SVGL_CATALOG_CACHE: Optional[List[Dict[str, object]]] = None

    @classmethod
    def _cache_dir(cls) -> Path:
        env_dir = os.environ.get("SKETION_ASSET_CACHE_DIR", "").strip()
        if env_dir:
            return Path(env_dir)
        return Path.home() / ".cache" / "sketion" / "assets"

    @classmethod
    def is_remote_enabled(cls, allow_remote: Optional[bool] = None) -> bool:
        if os.environ.get("SKETION_OFFLINE", "").strip() == "1":
            return False
        if allow_remote is not None:
            return bool(allow_remote)
        return os.environ.get("SKETION_REMOTE_ASSETS", "").strip() == "1"

    @classmethod
    def _http_get_text(cls, url: str, timeout: float = 3.0) -> Optional[str]:
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Sketion-Diagram-Engine/12.0"},
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if getattr(resp, "status", 200) != 200:
                    return None
                return resp.read().decode("utf-8", errors="replace")
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, OSError):
            return None

    @classmethod
    def _read_cached_svg(cls, rel_key: str) -> Optional[str]:
        if rel_key in cls._MEM_CACHE:
            return cls._MEM_CACHE[rel_key]
        cache_path = cls._cache_dir() / rel_key
        if cache_path.exists():
            try:
                content = cache_path.read_text(encoding="utf-8")
                cls._MEM_CACHE[rel_key] = content
                return content
            except OSError:
                return None
        return None

    @classmethod
    def _write_cached_svg(cls, rel_key: str, svg: str) -> None:
        cls._MEM_CACHE[rel_key] = svg
        try:
            cache_path = cls._cache_dir() / rel_key
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            cache_path.write_text(svg, encoding="utf-8")
        except OSError:
            pass

    @classmethod
    def _clean_slug(cls, raw: str) -> str:
        return re.sub(r"[^a-zA-Z0-9_-]", "", raw.strip().lower())

    @classmethod
    def fetch_svgl(cls,
                   slug: str,
                   dark_mode: bool = False,
                   allow_remote: Optional[bool] = None,
                   timeout: float = 3.0) -> Optional[str]:
        """Obtiene un logo vectorial oficial de SVGL (pack offline -> caché -> https://api.svgl.app)."""
        clean = cls._clean_slug(slug)
        if not clean:
            return None

        candidates = [f"{clean}_dark", clean] if dark_mode and not clean.endswith("_dark") else [clean]
        for cand in candidates:
            bundled = BUNDLED_BRANDS_DIR / f"{cand}.svg"
            if bundled.exists():
                return bundled.read_text(encoding="utf-8")
            cached = cls._read_cached_svg(f"svgl/{cand}.svg")
            if cached:
                return cached

        if not cls.is_remote_enabled(allow_remote):
            return None

        for cand in candidates:
            url = f"{SVGL_BASE_URL}/svg/{urllib.parse.quote(cand)}.svg"
            raw = cls._http_get_text(url, timeout=timeout)
            sanitized = sanitize_svg(raw) if raw else None
            if sanitized:
                cls._write_cached_svg(f"svgl/{cand}.svg", sanitized)
                return sanitized

        # Respaldo usando el catálogo JSON completo de api.svgl.app para títulos/variantes
        if cls._SVGL_CATALOG_CACHE is None:
            cat_raw = cls._http_get_text(SVGL_BASE_URL, timeout=timeout)
            if cat_raw:
                try:
                    parsed = json.loads(cat_raw)
                    if isinstance(parsed, list):
                        cls._SVGL_CATALOG_CACHE = parsed
                except json.JSONDecodeError:
                    cls._SVGL_CATALOG_CACHE = []

        for entry in (cls._SVGL_CATALOG_CACHE or []):
            title_slug = cls._clean_slug(str(entry.get("title", "")).replace(" ", "-").replace(".", ""))
            if title_slug == clean or str(entry.get("title", "")).strip().lower() == slug.strip().lower():
                route = entry.get("route")
                svg_url = None
                if isinstance(route, dict):
                    svg_url = str(route.get("dark" if dark_mode else "light") or route.get("light") or "")
                elif isinstance(route, str):
                    svg_url = route
                if svg_url:
                    raw = cls._http_get_text(svg_url, timeout=timeout)
                    sanitized = sanitize_svg(raw) if raw else None
                    if sanitized:
                        key = f"{clean}_dark" if dark_mode else clean
                        cls._write_cached_svg(f"svgl/{key}.svg", sanitized)
                        return sanitized
        return None

    @classmethod
    def fetch_iconify(cls,
                      prefix: str,
                      name: str,
                      color: Optional[str] = None,
                      allow_remote: Optional[bool] = None,
                      timeout: float = 3.0) -> Optional[str]:
        """Obtiene un SVG desde pack local o API Iconify (`iconoir`, `lucide`, `simple-icons`, `logos`, etc.)."""
        p_clean = cls._clean_slug(prefix)
        n_clean = cls._clean_slug(name)
        if not p_clean or not n_clean:
            return None

        bundled = BUNDLED_ICONS_DIR / f"{p_clean}__{n_clean}.svg"
        if bundled.exists():
            return sanitize_svg(bundled.read_text(encoding="utf-8"), color_override=color)

        cache_key = f"iconify/{p_clean}__{n_clean}.svg"
        cached = cls._read_cached_svg(cache_key)
        if cached:
            return sanitize_svg(cached, color_override=color)

        if not cls.is_remote_enabled(allow_remote):
            return None

        # 1. Endpoint JSON de Iconify (más rápido y resistente a límites .svg)
        json_url = f"{ICONIFY_BASE_URL}/{urllib.parse.quote(p_clean)}.json?icons={urllib.parse.quote(n_clean)}"
        raw_json = cls._http_get_text(json_url, timeout=timeout)
        raw: Optional[str] = None
        if raw_json:
            try:
                jdata = json.loads(raw_json)
                icons_map = jdata.get("icons") or {}
                entry = icons_map.get(n_clean)
                if not entry and isinstance(jdata.get("aliases"), dict):
                    parent = jdata["aliases"].get(n_clean, {}).get("parent")
                    if parent:
                        entry = icons_map.get(parent)
                if isinstance(entry, dict) and entry.get("body"):
                    vw = entry.get("width") or jdata.get("width") or 24
                    vh = entry.get("height") or jdata.get("height") or 24
                    raw = f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 {vw:g} {vh:g}">{entry["body"]}</svg>'
            except (json.JSONDecodeError, TypeError, ValueError):
                raw = None

        # 2. Fallback directo a SVG / CDN oficial Iconoir
        if not raw:
            url = f"{ICONIFY_BASE_URL}/{urllib.parse.quote(p_clean)}/{urllib.parse.quote(n_clean)}.svg?width=24&height=24"
            raw = cls._http_get_text(url, timeout=timeout)
        if not raw and p_clean == "iconoir":
            raw = cls._http_get_text(
                f"https://cdn.jsdelivr.net/gh/iconoir-icons/iconoir@main/icons/regular/{urllib.parse.quote(n_clean)}.svg",
                timeout=timeout,
            )

        sanitized_neutral = sanitize_svg(raw) if raw else None
        if not sanitized_neutral:
            return None

        cls._write_cached_svg(cache_key, sanitized_neutral)
        return sanitize_svg(sanitized_neutral, color_override=color)

    @classmethod
    def search_iconify(cls,
                       query: str,
                       prefixes: Tuple[str, ...] = ("iconoir", "lucide", "simple-icons", "logos"),
                       limit: int = 10,
                       allow_remote: Optional[bool] = None,
                       timeout: float = 3.0) -> List[str]:
        """Busca íconos compatibles en el endpoint público de Iconify."""
        if not cls.is_remote_enabled(allow_remote) or not query.strip():
            return []
        params = urllib.parse.urlencode({
            "query": query.strip(),
            "prefixes": ",".join(prefixes),
            "limit": max(1, min(50, int(limit))),
        })
        raw = cls._http_get_text(f"{ICONIFY_BASE_URL}/search?{params}", timeout=timeout)
        if not raw:
            return []
        try:
            data = json.loads(raw)
            icons = data.get("icons", [])
            return [str(i) for i in icons if isinstance(i, str)]
        except json.JSONDecodeError:
            return []

    @classmethod
    def has_bundled_brand(cls, brand_id: str) -> bool:
        clean = cls._clean_slug(brand_id)
        if not clean:
            return False
        return (
            (BUNDLED_BRANDS_DIR / f"{clean}.svg").exists()
            or (BUNDLED_BRANDS_DIR / f"{clean}_dark.svg").exists()
            or (BUNDLED_BRANDS_DIR / f"{clean}_mono.svg").exists()
        )

    @classmethod
    def resolve_asset(cls,
                      spec: str,
                      color: str = "#0C0C0C",
                      dark_mode: bool = False,
                      monochrome: bool = False,
                      allow_remote: Optional[bool] = None) -> Optional[str]:
        """
        Resuelve especificaciones `brand:<id>`, `svgl:<slug>`, `iconoir:<name>`,
        `lucide:<name>`, `simple-icons:<name>`, `logos:<name>` o `<brand_id>` directo si está empaquetado.
        """
        raw = str(spec or "").strip()
        if not raw:
            return None

        mono_col = color if monochrome else None

        if ":" in raw:
            prefix, target = raw.split(":", 1)
            p_low = prefix.strip().lower()
            t_clean = cls._clean_slug(target)
        elif cls.has_bundled_brand(raw):
            p_low = "brand"
            t_clean = cls._clean_slug(raw)
        else:
            return None

        svg_raw: Optional[str] = None
        if p_low == "svgl":
            svg_raw = cls.fetch_svgl(t_clean, dark_mode=dark_mode, allow_remote=allow_remote)
        elif p_low in ("iconoir", "lucide", "simple-icons", "logos", "devicon"):
            svg_raw = cls.fetch_iconify(p_low, t_clean, color=color, allow_remote=allow_remote)
        elif p_low == "brand":
            svg_raw = cls._resolve_brand(t_clean, color=color, dark_mode=dark_mode, monochrome=monochrome, allow_remote=allow_remote)

        if not svg_raw:
            return None
        return sanitize_svg(svg_raw, color_override=color, monochrome_color=mono_col)

    @classmethod
    def _resolve_brand(cls,
                       brand_id: str,
                       color: str,
                       dark_mode: bool,
                       monochrome: bool,
                       allow_remote: Optional[bool]) -> Optional[str]:
        meta = BRAND_ASSET_MAP.get(brand_id, {})

        if monochrome:
            mono_bundled = BUNDLED_BRANDS_DIR / f"{brand_id}_mono.svg"
            if mono_bundled.exists():
                return mono_bundled.read_text(encoding="utf-8")
            simple_slug = meta.get("simple") or brand_id
            si = cls.fetch_iconify("simple-icons", simple_slug, color=color, allow_remote=allow_remote)
            if si:
                return si

        if dark_mode:
            p_dark = BUNDLED_BRANDS_DIR / f"{brand_id}_dark.svg"
            if p_dark.exists():
                return p_dark.read_text(encoding="utf-8")
            p_light = BUNDLED_BRANDS_DIR / f"{brand_id}.svg"
            if p_light.exists():
                raw_light = p_light.read_text(encoding="utf-8")
                hexes = re.findall(r"#([0-9A-Fa-f]{6})\b", raw_light)
                all_dark = bool(hexes) and all(
                    (0.2126 * int(h[0:2], 16) + 0.7152 * int(h[2:4], 16) + 0.0722 * int(h[4:6], 16)) < 60.0
                    for h in hexes
                )
                if all_dark:
                    p_mono = BUNDLED_BRANDS_DIR / f"{brand_id}_mono.svg"
                    if p_mono.exists():
                        return sanitize_svg(p_mono.read_text(encoding="utf-8"), color_override="#E2E8F0")
                    return sanitize_svg(raw_light, monochrome_color="#E2E8F0")
                return raw_light
        else:
            p_light = BUNDLED_BRANDS_DIR / f"{brand_id}.svg"
            if p_light.exists():
                return p_light.read_text(encoding="utf-8")

        if meta.get("svgl") or meta.get("svgl_dark"):
            svgl_slug = (meta.get("svgl_dark") if dark_mode else None) or meta.get("svgl") or brand_id
            fetched = cls.fetch_svgl(svgl_slug, dark_mode=dark_mode, allow_remote=allow_remote)
            if fetched:
                return fetched
        else:
            fetched = cls.fetch_svgl(brand_id, dark_mode=dark_mode, allow_remote=allow_remote)
            if fetched:
                return fetched

        if meta.get("logos"):
            lg = cls.fetch_iconify("logos", meta["logos"], allow_remote=allow_remote)
            if lg:
                return lg

        simple_slug = meta.get("simple") or brand_id
        return cls.fetch_iconify("simple-icons", simple_slug, color=color, allow_remote=allow_remote)

    @classmethod
    def resolve_user_asset(cls, source: str) -> Optional[str]:
        """
        Resuelve imágenes/logos locales provistos por el usuario:
        - Ruta directa existente (.png, .jpg, .jpeg, .webp, .svg), con o sin prefijo `file:`
        - Archivo coincidente dentro de `$SKETION_USER_ASSETS_DIR`
        """
        raw = str(source or "").strip()
        if not raw:
            return None
        if raw.lower().startswith("file:"):
            raw = raw[5:].strip()

        allowed_exts = (".png", ".jpg", ".jpeg", ".webp", ".svg")
        if os.path.isfile(raw) and raw.lower().endswith(allowed_exts):
            return os.path.abspath(raw)

        user_dir = os.environ.get("SKETION_USER_ASSETS_DIR", "").strip()
        if user_dir and os.path.isdir(user_dir):
            cand = Path(user_dir) / raw
            if cand.is_file() and cand.suffix.lower() in allowed_exts:
                return str(cand.resolve())
            stem = Path(raw).stem
            if stem:
                for ext in (".svg", ".png", ".jpg", ".jpeg", ".webp"):
                    alt = Path(user_dir) / f"{stem}{ext}"
                    if alt.is_file():
                        return str(alt.resolve())
        return None
