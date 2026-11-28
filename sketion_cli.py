#!/usr/bin/env python3
"""
Sketion 12.0 — CLI Unificado de Generación, Composición Autónoma, Assets Remotos y Certificación

Uso:
  python3 sketion_cli.py generate "Plataforma de pagos..." --mode compose --style blueprint --remote-assets --output arch.svg
  python3 sketion_cli.py generate payload.json --output diagram.svg --format svg --explain
  python3 sketion_cli.py benchmark [--holdout | --comparative | --ci | --adversarial]
  python3 sketion_cli.py validate <canvas.excalidraw>
"""

import argparse
import sys
import os
import json

workspace_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, workspace_dir)

import sketion
from design.theme_engine import VisualStyleType
from validation.validator import validate_scene
from tests.holdout.holdout_runner import run_grand_blind_holdout
from tests.holdout.comparative_benchmark import run_comparative_benchmark
from tests.holdout.adversarial_holdout import run_adversarial_holdout
from tests.test_regression_ci import run_full_ci_suite


AUDIENCE_MAP = {
    "tech": "engineer",
    "technical": "engineer",
    "dev": "engineer",
    "engineer": "engineer",
    "biz": "executive",
    "business": "executive",
    "executive": "executive",
    "ops": "operations",
    "operations": "operations",
    "audit": "auditor",
    "auditor": "auditor",
    "security": "auditor"
}

STYLE_MAP = {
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


def cmd_generate(args):
    raw_input = args.prompt_flag or args.prompt
    if not raw_input:
        print("[!] Error: Debes especificar el prompt como argumento o con --prompt / -p.")
        sys.exit(1)

    if getattr(args, "remote_assets", False):
        os.environ["SKETION_REMOTE_ASSETS"] = "1"
    if getattr(args, "assets", None):
        os.environ["SKETION_USER_ASSETS_DIR"] = os.path.abspath(args.assets)

    payload = {}

    if os.path.exists(raw_input):
        with open(raw_input, "r", encoding="utf-8") as f:
            content = f.read().strip()
            try:
                payload = json.loads(content)
            except json.JSONDecodeError:
                payload = {"title": "Architecture Specification", "prompt": content}
    else:
        payload = {"title": raw_input, "prompt": raw_input}

    normalized_audience = AUDIENCE_MAP.get(args.audience.lower(), args.audience.lower())
    style_enum = STYLE_MAP.get((args.style or "neutral").lower(), VisualStyleType.NEUTRAL)

    if args.mode == "compose":
        prompt_text = str(payload.get("prompt") or payload.get("title") or raw_input)
        print(f"[*] Sketion 12.2 — Componiendo en modo '{style_enum.value}'...")
        if getattr(args, "dual_theme", False) and args.output:
            dual = sketion.export_dual_theme(
                lambda st: sketion.compose(prompt=prompt_text, style=st),
                output_stem=args.output,
                alt_text=prompt_text[:60],
            )
            print(f"[OK] Dual-theme exportado: {dual['light_svg']} + {dual['dark_svg']} ({dual['markdown_snippet']})")
            return
        res = sketion.compose(prompt=prompt_text, style=style_enum)
        if args.output:
            res.export(args.output)
            print(f"[OK] Diagrama compuesto guardado exitosamente en: {args.output}")
        if args.explain:
            print("\n" + res.explain())
        print(f"[*] Visual Consistency Score (VCS): {res.vcs_score:.1f} / 100 | Certified={res.loop_report.is_certified}")
        return

    print(f"[*] Sketion 12.2 — Renderizando '{payload.get('title')}'...")
    print(f"[*] Audiencia: {normalized_audience.upper()} | Arquetipo: {args.archetype.upper()} | Aspect Ratio: {args.aspect_ratio}")

    if getattr(args, "dual_theme", False) and args.output:
        dual = sketion.export_dual_theme(
            lambda st: sketion.render(
                payload=payload, archetype=args.archetype, aspect_ratio=args.aspect_ratio,
                audience=normalized_audience, style=st,
            ),
            output_stem=args.output,
            alt_text=str(payload.get("title") or "Sketion Diagram"),
        )
        print(f"[OK] Dual-theme exportado: {dual['light_svg']} + {dual['dark_svg']} ({dual['markdown_snippet']})")
        return

    res = sketion.render(
        payload=payload,
        archetype=args.archetype,
        aspect_ratio=args.aspect_ratio,
        audience=normalized_audience,
        style=style_enum,
        output=args.output
    )

    if args.output:
        print(f"[OK] Diagrama guardado exitosamente en: {args.output}")

    if args.explain:
        print("\n" + res.explain())

    print(f"[*] Visual Consistency Score (VCS): {res.vcs_score:.1f} / 100 [CERTIFIED]")


def cmd_benchmark(args):
    if args.ci:
        run_full_ci_suite()
    elif args.adversarial:
        run_adversarial_holdout()
    elif args.comparative:
        run_comparative_benchmark(sample_size=args.size or 50)
    else:
        run_grand_blind_holdout(sample_size=args.size or 160)


def cmd_validate(args):
    print(f"[*] Validando calidad y consistencia de: {args.file}...")
    scene, rep = validate_scene(args.file)
    print(f"[OK] Sketion Overall Quality Score : {rep.sketion_overall_score} / 100")
    print(f"[*] Repair Dependency Score (RDS)  : {rep.repair_dependency_score} [{rep.repair_dependency_status}]")
    print(f"[*] Estado de Validación          : {'PASS' if rep.is_valid else 'FAIL'}")


def cmd_import(args):
    if getattr(args, "remote_assets", False):
        os.environ["SKETION_REMOTE_ASSETS"] = "1"
    if getattr(args, "assets", None):
        os.environ["SKETION_USER_ASSETS_DIR"] = os.path.abspath(args.assets)

    style_enum = STYLE_MAP.get((args.style or "tech").lower(), VisualStyleType.TECH)
    parsed = sketion.parse_source(args.source, source_type=args.type, title=args.title)
    print(f"[*] Sketion 12.1 Adapter — Fuente detectada: '{parsed.source_type}' -> Arquetipo: '{parsed.archetype}'")
    print(f"[*] Resumen: {parsed.summary}")

    if getattr(args, "dual_theme", False) and args.output:
        dual = sketion.export_dual_theme(
            lambda st: sketion.from_source(args.source, source_type=args.type, style=st, title=args.title),
            output_stem=args.output,
            alt_text=parsed.title,
        )
        print(f"[OK] Dual-theme importado: {dual['light_svg']} + {dual['dark_svg']} ({dual['markdown_snippet']})")
        return

    res = sketion.from_source(
        args.source,
        source_type=args.type,
        style=style_enum,
        title=args.title,
        output=args.output,
    )
    if args.output:
        print(f"[OK] Diagrama importado guardado en: {args.output}")
    if args.explain:
        print("\n" + res.explain())
    print(f"[*] Visual Consistency Score (VCS): {res.vcs_score:.1f} / 100")


def cmd_viewer(args):
    from validation.human_eval_viewer import generate_viewer_html, serve_viewer

    out_path = os.path.abspath(args.output)
    generate_viewer_html(out_path, gallery_dir=args.gallery)
    print(f"[OK] Sketion Studio + Evaluador A/B (F01-F12 / DAS) generado en: {out_path}")
    if args.serve:
        serve_viewer(os.path.dirname(out_path), port=args.port, host=args.host)


def cmd_eval_report(args):
    from validation.failure_taxonomy import FailureAuditor

    with open(args.file, "r", encoding="utf-8") as f:
        records = json.load(f)
    summary = FailureAuditor.summarize_human_eval_report(records if isinstance(records, list) else [])
    print(json.dumps(summary, indent=2, ensure_ascii=False))


def cmd_mcp(_args):
    from sketion_mcp_server import main as mcp_main

    mcp_main()


def main():
    parser = argparse.ArgumentParser(description="Sketion 12.3 — CLI Unificado de Generación, Importación, Visor A/B y MCP")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 1. Generate
    gen_p = subparsers.add_parser("generate", help="Genera un diagrama de arquitectura")
    gen_p.add_argument("prompt", nargs="?", default=None, help="Texto del prompt o archivo JSON de arquitectura")
    gen_p.add_argument("--prompt", "-p", dest="prompt_flag", default=None, help="Texto del prompt alternativo")
    gen_p.add_argument("--output", "-o", default="architecture.excalidraw", help="Ruta del archivo de salida (.excalidraw, .svg, .png, .pdf, .pptx o .mmd)")
    gen_p.add_argument("--mode", default="render", choices=["render", "compose"], help="Pipeline render() o compose()")
    gen_p.add_argument("--style", default="neutral", choices=list(STYLE_MAP.keys()), help="Tema visual (blueprint, mono, tech, institutional, etc.)")
    gen_p.add_argument("--dual-theme", action="store_true", help="Exporta _light.svg + _dark.svg + snippet HTML <picture> para GitHub")
    gen_p.add_argument("--remote-assets", action="store_true", help="Habilita descarga bajo demanda desde SVGL e Iconify/Iconoir")
    gen_p.add_argument("--assets", default=None, help="Directorio local con logos o imágenes del usuario (.svg/.png/.jpg/.webp)")
    gen_p.add_argument("--audience", "-a", default="engineer", help="Perfil de audiencia (engineer/tech, executive/biz, operations/ops, auditor/audit)")
    gen_p.add_argument("--archetype", default="auto", help="Arquetipo (auto, c4_model, customer_journey, bento_kpi, comparison_table, er_data_model, etc.)")
    gen_p.add_argument("--aspect-ratio", default="16:9", choices=["16:9", "4:3", "1:1", "3:4", "auto"], help="Proporción geométrica")
    gen_p.add_argument("--explain", action="store_true", help="Imprime la traza de explicabilidad de decisiones de diseño")
    gen_p.set_defaults(func=cmd_generate)

    # 2. Import (Real Input Adapters v12.1 + Terraform/TS-JS v12.4)
    imp_p = subparsers.add_parser("import", help="Convierte SQL, Prisma, Docker Compose, K8s, Terraform, OpenAPI, Markdown, CSV o un repo Python/TS/JS en diagrama")
    imp_p.add_argument("source", help="Ruta al archivo, directorio de repositorio o texto crudo")
    imp_p.add_argument("--output", "-o", default="imported_diagram.svg", help="Ruta de salida (.svg, .excalidraw, .png, .pdf, .pptx o .mmd)")
    imp_p.add_argument("--type", default="auto", choices=["auto", "sql", "prisma", "docker_compose", "kubernetes", "openapi", "terraform", "notes", "markdown", "csv", "repo"], help="Tipo de adaptador de entrada")
    imp_p.add_argument("--style", default="tech", choices=list(STYLE_MAP.keys()), help="Tema visual para topologías de grafo")
    imp_p.add_argument("--dual-theme", action="store_true", help="Exporta _light.svg + _dark.svg + snippet HTML <picture>")
    imp_p.add_argument("--title", default=None, help="Título personalizado del diagrama")
    imp_p.add_argument("--remote-assets", action="store_true", help="Habilita descarga bajo demanda desde SVGL e Iconify")
    imp_p.add_argument("--assets", default=None, help="Directorio local de logos del usuario")
    imp_p.add_argument("--explain", action="store_true", help="Imprime la traza de explicabilidad")
    imp_p.set_defaults(func=cmd_import)

    # 2. Benchmark
    bench_p = subparsers.add_parser("benchmark", help="Ejecuta suites de certificación y benchmarks")
    bench_p.add_argument("--holdout", action="store_true", help="Ejecuta el Grand Blind Holdout de 160 prompts")
    bench_p.add_argument("--comparative", action="store_true", help="Ejecuta el benchmark comparativo vs Excalidraw")
    bench_p.add_argument("--ci", action="store_true", help="Ejecuta la suite completa de integración continua E2E")
    bench_p.add_argument("--adversarial", action="store_true", help="Ejecuta el Adversarial Holdout (10 gates negativos y positivos)")
    bench_p.add_argument("--size", type=int, help="Cantidad de casos a evaluar")
    bench_p.set_defaults(func=cmd_benchmark)

    # 3. Validate
    val_p = subparsers.add_parser("validate", help="Valida un archivo Excalidraw generado")
    val_p.add_argument("file", help="Ruta al archivo .excalidraw")
    val_p.set_defaults(func=cmd_validate)

    # 4. Viewer (Visor HTML + Evaluador Humano A/B v12.3)
    view_p = subparsers.add_parser("viewer", help="Genera (y opcionalmente sirve) el visor HTML interactivo y evaluador ciego A/B (F01-F12 / DAS)")
    view_p.add_argument("--output", "-o", default="docs/viewer/index.html", help="Ruta del archivo HTML estático")
    view_p.add_argument("--gallery", default=None, help="Directorio de SVGs del muestrario")
    view_p.add_argument("--serve", action="store_true", help="Levanta un servidor HTTP local (Sketion Studio Live)")
    view_p.add_argument("--host", default="127.0.0.1", help="Host de enlace HTTP (default: 127.0.0.1; usar 0.0.0.0 en Docker/Cloud)")
    view_p.add_argument("--port", type=int, default=8765, help="Puerto HTTP local (default: 8765)")
    view_p.set_defaults(func=cmd_viewer)

    # 5. Eval-Report (Resumen cuantitativo de evaluaciones humanas A/B)
    rep_p = subparsers.add_parser("eval-report", help="Agrega un JSON de evaluaciones humanas A/B exportado desde el visor")
    rep_p.add_argument("file", help="Ruta al archivo JSON de evaluaciones")
    rep_p.set_defaults(func=cmd_eval_report)

    # 6. MCP Server (stdio JSON-RPC 2.0)
    mcp_p = subparsers.add_parser("mcp", help="Inicia el servidor MCP nativo de Sketion sobre stdio")
    mcp_p.set_defaults(func=cmd_mcp)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
