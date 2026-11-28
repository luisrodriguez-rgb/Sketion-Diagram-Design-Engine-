"""
Sincronizador de Pack Curado Offline para Sketion (v12.0)

Descarga, sanitiza y guarda de forma compacta en:
  - assets/brands/<brand_id>.svg (y variantes _dark.svg / _mono.svg)
  - assets/icons/iconoir__<name>.svg

Fuentes públicas sin API Key:
  - SVGL API (https://api.svgl.app)
  - Iconify API (https://api.iconify.design) -> Iconoir & Simple Icons & Logos
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

workspace_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if workspace_dir not in sys.path:
    sys.path.insert(0, workspace_dir)

from render.remote_assets import (
    BRAND_ASSET_MAP,
    BUNDLED_BRANDS_DIR,
    BUNDLED_ICONS_DIR,
    ICONIFY_BASE_URL,
    RemoteAssetResolver,
    SVGL_BASE_URL,
    sanitize_svg,
)

# Catálogo objetivo para el pack offline curado
CURATED_BRANDS: List[str] = [
    "aws", "gcp", "azure", "cloudflare", "digitalocean", "vercel", "netlify",
    "docker", "kubernetes", "terraform", "github", "gitlab",
    "postgresql", "aurora", "redis", "mongodb", "clickhouse", "minio",
    "snowflake", "supabase", "firebase", "neon", "kafka", "rabbitmq", "spark",
    "stripe", "visa", "mastercard", "paypal",
    "prometheus", "grafana", "datadog", "sentry",
    "react", "nextjs", "python", "fastapi", "nodejs", "typescript", "graphql", "nginx",
    "openai", "anthropic", "gemini", "ollama", "n8n",
    "whatsapp", "slack", "figma", "notion", "linear", "tailwind",
]

SVGL_TITLE_OVERRIDES: Dict[str, List[str]] = {
    "aws": ["Amazon Web Services", "AWS"],
    "gcp": ["Google Cloud"],
    "azure": ["Microsoft Azure", "Azure"],
    "cloudflare": ["Cloudflare"],
    "digitalocean": ["DigitalOcean"],
    "vercel": ["Vercel"],
    "netlify": ["Netlify"],
    "docker": ["Docker"],
    "kubernetes": ["Kubernetes"],
    "terraform": ["Terraform"],
    "github": ["GitHub"],
    "gitlab": ["GitLab"],
    "postgresql": ["PostgreSQL"],
    "aurora": ["PostgreSQL"],
    "redis": ["Redis"],
    "mongodb": ["MongoDB"],
    "clickhouse": ["ClickHouse"],
    "supabase": ["Supabase"],
    "firebase": ["Firebase"],
    "neon": ["Neon"],
    "stripe": ["Stripe"],
    "sentry": ["Sentry"],
    "react": ["React"],
    "nextjs": ["Next.js"],
    "python": ["Python"],
    "fastapi": ["FastAPI"],
    "nodejs": ["Node.js"],
    "typescript": ["TypeScript"],
    "graphql": ["GraphQL"],
    "openai": ["OpenAI"],
    "anthropic": ["Anthropic"],
    "gemini": ["Gemini", "Google Gemini"],
    "ollama": ["Ollama"],
    "n8n": ["n8n"],
    "whatsapp": ["WhatsApp"],
    "slack": ["Slack"],
    "figma": ["Figma"],
    "notion": ["Notion"],
    "linear": ["Linear"],
    "tailwind": ["Tailwind CSS"],
}

CURATED_ICONOIR_ICONS: List[str] = [
    "brain",
    "shield-check",
    "database",
    "cloud",
    "cpu",
    "lock",
    "server",
    "user",
    "credit-card",
    "heart",
    "flash",
    "graph-up",
    "rocket",
    "check-circle",
]


def _load_svgl_catalog() -> Dict[str, Dict[str, Optional[str]]]:
    raw = RemoteAssetResolver._http_get_text(SVGL_BASE_URL, timeout=8.0)
    index: Dict[str, Dict[str, Optional[str]]] = {}
    if not raw:
        return index
    try:
        items = json.loads(raw)
    except json.JSONDecodeError:
        return index
    if not isinstance(items, list):
        return index

    for item in items:
        title = str(item.get("title", "")).strip()
        if not title:
            continue
        route = item.get("route")
        light_url: Optional[str] = None
        dark_url: Optional[str] = None
        if isinstance(route, dict):
            light_url = route.get("light") or route.get("dark")
            dark_url = route.get("dark")
        elif isinstance(route, str):
            light_url = route
        index[title.lower()] = {"light": light_url, "dark": dark_url}
    return index


def sync_all(force: bool = False) -> None:
    BUNDLED_BRANDS_DIR.mkdir(parents=True, exist_ok=True)
    BUNDLED_ICONS_DIR.mkdir(parents=True, exist_ok=True)

    missing_brands = [
        bid for bid in CURATED_BRANDS
        if force or not (BUNDLED_BRANDS_DIR / f"{bid}.svg").exists() or not (BUNDLED_BRANDS_DIR / f"{bid}_mono.svg").exists()
    ]
    svgl_catalog = _load_svgl_catalog() if missing_brands else {}
    if svgl_catalog:
        print(f"[*] Catalogo SVGL cargado: {len(svgl_catalog)} marcas disponibles.")

    ok_brands = sum(1 for bid in CURATED_BRANDS if (BUNDLED_BRANDS_DIR / f"{bid}.svg").exists())
    ok_mono = sum(1 for bid in CURATED_BRANDS if (BUNDLED_BRANDS_DIR / f"{bid}_mono.svg").exists())
    for bid in missing_brands:
        meta = BRAND_ASSET_MAP.get(bid, {})
        light_svg: Optional[str] = None
        dark_svg: Optional[str] = None

        # 1. Intentar desde catalogo SVGL oficial (exact title match)
        for cand_title in SVGL_TITLE_OVERRIDES.get(bid, [bid]):
            entry = svgl_catalog.get(cand_title.lower())
            if entry:
                if entry.get("light"):
                    light_svg = sanitize_svg(RemoteAssetResolver._http_get_text(entry["light"], timeout=6.0) or "")
                if entry.get("dark") and entry["dark"] != entry.get("light"):
                    dark_svg = sanitize_svg(RemoteAssetResolver._http_get_text(entry["dark"], timeout=6.0) or "")
                break

        # 2. Respaldo via Iconify `logos` si no estaba en SVGL
        if not light_svg and meta.get("logos"):
            light_svg = RemoteAssetResolver.fetch_iconify("logos", meta["logos"], allow_remote=True, timeout=6.0)

        # 3. Variante monocromatica pura desde `simple-icons` (chroma == 0 garantizado)
        simple_slug = meta.get("simple") or bid
        mono_svg = RemoteAssetResolver.fetch_iconify("simple-icons", simple_slug, allow_remote=True, timeout=6.0)
        if not light_svg and mono_svg:
            light_svg = sanitize_svg(mono_svg, color_override="#0F172A")

        if light_svg and (force or not (BUNDLED_BRANDS_DIR / f"{bid}.svg").exists()):
            (BUNDLED_BRANDS_DIR / f"{bid}.svg").write_text(light_svg, encoding="utf-8")
            ok_brands += 1
        if dark_svg and (force or not (BUNDLED_BRANDS_DIR / f"{bid}_dark.svg").exists()):
            (BUNDLED_BRANDS_DIR / f"{bid}_dark.svg").write_text(dark_svg, encoding="utf-8")
        if mono_svg and (force or not (BUNDLED_BRANDS_DIR / f"{bid}_mono.svg").exists()):
            (BUNDLED_BRANDS_DIR / f"{bid}_mono.svg").write_text(mono_svg, encoding="utf-8")
            ok_mono += 1

    ok_icons = 0
    icons_csv = ",".join(CURATED_ICONOIR_ICONS)
    batch_raw = RemoteAssetResolver._http_get_text(
        f"{ICONIFY_BASE_URL}/iconoir.json?icons={icons_csv}",
        timeout=10.0,
    )
    batch_icons = {}
    batch_w, batch_h = 24, 24
    if batch_raw:
        try:
            j = json.loads(batch_raw)
            batch_icons = j.get("icons") or {}
            batch_w = j.get("width") or 24
            batch_h = j.get("height") or 24
        except json.JSONDecodeError:
            batch_icons = {}

    for icon_name in CURATED_ICONOIR_ICONS:
        raw_ic: Optional[str] = None
        entry = batch_icons.get(icon_name)
        if isinstance(entry, dict) and entry.get("body"):
            vw = entry.get("width") or batch_w
            vh = entry.get("height") or batch_h
            raw_ic = f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 {vw:g} {vh:g}">{entry["body"]}</svg>'
        else:
            raw_ic = RemoteAssetResolver._http_get_text(
                f"https://cdn.jsdelivr.net/gh/iconoir-icons/iconoir@main/icons/regular/{icon_name}.svg",
                timeout=6.0,
            )
        sanitized_ic = sanitize_svg(raw_ic or "")
        if sanitized_ic:
            (BUNDLED_ICONS_DIR / f"iconoir__{icon_name}.svg").write_text(sanitized_ic, encoding="utf-8")
            ok_icons += 1

    total_kb = sum(
        p.stat().st_size
        for d in (BUNDLED_BRANDS_DIR, BUNDLED_ICONS_DIR)
        for p in d.glob("*.svg")
    ) / 1024.0
    print(f"[OK] Marcas color: {ok_brands}/{len(CURATED_BRANDS)} | Mono: {ok_mono} | Iconoir: {ok_icons}/{len(CURATED_ICONOIR_ICONS)} | Peso total: {total_kb:.1f} KB")


if __name__ == "__main__":
    sync_all()
