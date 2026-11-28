# Sketion Diagram Design Engine — Hoja de Ruta Estratégica (v11.1 -> v12.3)

**Sketion — Autonomous Diagram Design Engine for Software Architecture, Business Systems, and Complex Flows.**

Este documento refleja el estado real auditado contra el código fuente del repositorio (noviembre 2026) y la hoja de ruta activa para ampliar el catálogo visual, integrar librerías vectoriales externas y multiplicar la adopción práctica del motor.

---

## 1. Estado Real Auditado del Sistema

| Capa / Módulo | Versión | Estado Verificado | Evidencia Real en el Repositorio |
| :--- | :---: | :---: | :--- |
| **Visual Consistency & Validator** | v11.0 | **CERTIFIED** | Rechaza escenas vacías, contrastes WCAG bajos y monocultivos ([`design/consistency.py`](design/consistency.py), [`validation/validator.py`](validation/validator.py)). |
| **27 Canonical Visual Types** | v11.0 | **CERTIFIED** | 27 / 27 renderers conectados dinámicamente al payload del usuario ([`visual_intelligence/visual_types_27.py`](visual_intelligence/visual_types_27.py)). |
| **Polymorphic Layout Solver & Manhattan** | v11.1 | **CERTIFIED** | `LayoutSolver` (`SWIMLANE` ajustado al contenido sin cola vacía, `HIERARCHICAL`, `NETWORK`, `RADIAL`) + `ManhattanRouter` con 0 perforaciones ([`layout/layout_solver.py`](layout/layout_solver.py)). |
| **Themes & Zero-Chroma MONO** | v11.0 | **CERTIFIED** | 7 estilos (`NEUTRAL`, `INSTITUTIONAL`, `TECH`, `ENGINEERING`, `EDUCATION`, `MONO`, `BLUEPRINT`) con `chroma == 0` en `MONO` ([`design/theme_engine.py`](design/theme_engine.py)). |
| **Brand & Vector Asset Catalog** | v12.0 | **CERTIFIED** | 80+ marcas, 155+ íconos locales, pack curado offline (**52** marcas color/`dark`/`mono` + **14** íconos Iconoir), `RemoteAssetResolver` (`SVGL` + `Iconify`), soporte de imágenes locales de usuario y CLI `--assets` ([`render/remote_assets.py`](render/remote_assets.py)). |
| **Polymorphic Shapes & Libraries** | v12.0 | **CERTIFIED** | 7 formas polimórficas nuevas (hexágono, nube cerrada, documento doblado, carpeta con pestaña, mockup navegador/móvil, KPI con sparkline, callout numerado) + 3 librerías `.excalidrawlib` v2 publicadas en [`assets/libraries/`](assets/libraries). |
| **Exporters (SVG + Excalidraw + Miro)** | v12.0 | **CERTIFIED** | Polígonos cerrados rellenos en SVG (`<polygon>`), aislamiento de IDs `<defs>` e imágenes PNG/SVG en `.excalidraw` ([`export/svg_exporter.py`](export/svg_exporter.py)). |
| **Real Input Adapters ("Trae tus Datos")** | v12.1 | **CERTIFIED** | Paquete [`adapters/`](adapters) 100% stdlib: SQL DDL & Prisma -> `ER_DATA_MODEL`, Docker Compose / Kubernetes YAML / OpenAPI -> topología polimórfica, Markdown / CSV -> auto-routing (`Gantt`, `Quadrant`, `Radar`, `Value Chain`, `Tree`) y Escáner AST de repositorios -> mapa de paquetes; expuesto vía `sketion.from_source()` y `sketion_cli.py import`. |
| **Advanced Archetypes & Storyboard** | v12.2 | **CERTIFIED** | 4 arquetipos nuevos (`c4_model`, `customer_journey`, `bento_kpi`, `comparison_table`) con soporte Light/Dark/MONO ([`visual_intelligence/archetypes_v12.py`](visual_intelligence/archetypes_v12.py)) + partición multi-tablero automática `StoryboardComposer` (`Executive -> Core -> Data/Infra` + `STORYBOARD.md`) ([`composition/storyboard_composer.py`](composition/storyboard_composer.py)). |
| **Multichannel Exporters (PDF/PNG/Mermaid/Dual)** | v12.2 | **CERTIFIED** | Exportador PDF 1.4 vectorial 100% stdlib, PNG nativo sin pip, Mermaid (`flowchart LR`) y tema dual `<picture>` para GitHub READMEs ([`export/multichannel_exporters.py`](export/multichannel_exporters.py)). |
| **Market Launch Pack (Terraform/TS-JS/PPTX/CI/Docker)** | v12.4 | **CERTIFIED** | Adaptador Terraform HCL ([`adapters/terraform_adapter.py`](adapters/terraform_adapter.py)), escáner AST multi-lenguaje Python + TypeScript/JavaScript ([`adapters/repo_scanner_adapter.py`](adapters/repo_scanner_adapter.py)), exportador nativo editable PowerPoint `.pptx` 100% stdlib ([`export/pptx_exporter.py`](export/pptx_exporter.py)), GitHub Actions CI multi-OS ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)), PyPI OIDC ([`.github/workflows/publish.yml`](.github/workflows/publish.yml)), GitHub Action reutilizable ([`action.yml`](action.yml)), [`Dockerfile`](Dockerfile) endurecido (256KB + rate-limit) y [`ASSETS_LICENSE.md`](ASSETS_LICENSE.md). |
| **Pro Export & Studio Polish (v13.0)** | v13.0 | **CERTIFIED** | Logos reales PNG/SVG embebidos dentro de `.pptx` (`<p:pic>` + `ppt/media/`) y `.pdf` (`/Image` XObject + `/SMask` stdlib) ([`export/_image_embed_utils.py`](export/_image_embed_utils.py)), adaptador de Minutas/Notas de Reunión ([`adapters/notes_adapter.py`](adapters/notes_adapter.py)), tema puro B&N `OBSIDIAN`, Sketion Studio bilingüe ES/EN con Drag & Drop + carga de logo corporativo + catálogo completo de 53 SVGs y [`DEPLOY.md`](DEPLOY.md). |
| **E2E Regression CI & Adversarial Gates** | v13.0 | **CERTIFIED** | Suite CI offline portable multi-OS de 73 checks ([`tests/test_regression_ci.py`](tests/test_regression_ci.py)) + 10 gates adversariales ([`tests/holdout/adversarial_holdout.py`](tests/holdout/adversarial_holdout.py)) + Holdout de 160 prompts ([`tests/holdout/holdout_runner.py`](tests/holdout/holdout_runner.py)). |
| **Production SDK, CLI & MCP Server** | v12.3 | **PRODUCTION READY** | SDK Python (`render`, `compose`, `from_source`, `StoryboardComposer`, `export_dual_theme`, `generate_viewer_html`), CLI unificado (`generate`, `import`, `viewer`, `eval-report`, `mcp`, `validate`, `benchmark`), servidor MCP stdio nativo ([`sketion_mcp_server.py`](sketion_mcp_server.py)) y empaquetado PEP 621 ([`pyproject.toml`](pyproject.toml)). |
| **Human Blind Eval & Failure Taxonomy UI** | v12.3 | **CERTIFIED** | Visor HTML estático autocontenido ([`docs/viewer/index.html`](docs/viewer/index.html)) generado por [`validation/human_eval_viewer.py`](validation/human_eval_viewer.py): alternador de 4 estilos en vivo, protocolo ciego A/B con `F01..F12` + `DAS`, exportación JSON y agregador `FailureAuditor.summarize_human_eval_report()`. |

---

## 2. Política de Evolución Controlada (Fin del Congelamiento v10.0)

> [!NOTE]
> **EVOLUCIÓN GUIADA POR PRUEBAS ADVERSARIALES (SIN REGRESIONES):**  
> El congelamiento preventivo de v10.0 queda reemplazado tras blindar el motor con CI offline y gates adversariales. Toda nueva forma, logo remoto, adaptador de entrada o arquetipo debe aprobar la suite CI, el benchmark adversarial y la inspección visual PNG antes de llegar a `main`.

---

## 3. Hoja de Ruta de Producto (`v11.1 -> v12.3`)

```text
v11.1 (Done): Tight Swimlane (sin espacio muerto F09) + CLI v12 + Roadmap real
   |
v12.0 (Done): Logos reales SVGL + Iconify/Iconoir + Imágenes locales de usuario + 7 Formas + .excalidrawlib
   |
v12.1 (Done): Adaptadores de entrada real (SQL/Prisma -> ER, Docker/K8s/OpenAPI -> Infra, MD/CSV -> Diagramas, Repo AST)
   |
v12.2 (Done): Nuevos arquetipos (C4 Model, Customer Journey, Bento KPI, Comparison Table) + Storyboards + PNG/PDF/Mermaid/Dual Theme
   |
v12.3 (Done): Visor HTML interactivo + Evaluador humano A/B (F01-F12 / DAS) + Servidor MCP nativo + pyproject.toml (legacy excluido)
   |
v12.4 (Done): Market Launch Pack — Terraform HCL + TS/JS AST + PPTX nativo editable + GitHub Actions CI/PyPI/Action + Dockerfile Studio
```

### `v11.1` — Coherencia Técnica y Ajuste de Lienzo (Completado)
- Compactación automática de ancho en `_solve_swimlane()` para eliminar colas vacías a la derecha (`F09_EXCESSIVE_WHITESPACE`).
- Actualización de [`sketion_cli.py`](sketion_cli.py) para soportar `compose`, selección de tema `--style`, `--remote-assets`, `--assets` y `--adversarial`.
- Eliminación de rutas absolutas locales en [`tests/holdout/holdout_runner.py`](tests/holdout/holdout_runner.py).

### `v12.0` — Catálogo Visual Vivo: APIs Vectoriales, Logos, Imágenes y Formas Polimórficas (Completado)
- **Fase A (Completada):** [`RemoteAssetResolver`](render/remote_assets.py) conectado a **SVGL** (`https://api.svgl.app`, variantes light/dark) e **Iconify** (`https://api.iconify.design` para **Iconoir**, **Lucide**, **Simple Icons** y **Logos**), caché en disco, sanitización anti-XSS, recolorizado automático a `chroma == 0` en modo `MONO`, pack curado offline en `assets/brands/` y `assets/icons/`, más aislamiento de `<defs>` en [`export/svg_exporter.py`](export/svg_exporter.py).
- **Fase B (Completada):**
  - Soporte directo de `image` / `logo_path` de usuario en payloads/nodos y `--assets <dir>` en el CLI con embebido real en `.excalidraw` (`base64`) y SVG.
  - Ampliación polimórfica en [`excalidraw_builder.py`](render/excalidraw_builder.py), [`semantic_shapes.py`](visual_intelligence/semantic_shapes.py), [`visual_composition.py`](visual_intelligence/visual_composition.py) y [`layout_solver.py`](layout/layout_solver.py): **hexágono** (`add_hexagon_node`), **nube cerrada** (`add_cloud_node`), **documento doblado** (`add_document_node`), **carpeta/paquete** (`add_folder_node`), **mockup móvil/navegador** (`add_device_mockup`), **tarjeta KPI con sparkline** (`add_kpi_sparkline_card`), **callout numerado** (`add_callout_pin`), más conexión en `LayoutSolver` para `uml`, `code` y `k8s`.
  - Publicación de 3 librerías oficiales `.excalidrawlib` v2 en [`assets/libraries/`](assets/libraries) mediante [`scripts/generate_excalidraw_libraries.py`](scripts/generate_excalidraw_libraries.py).

### `v12.1` — Adaptadores de Entrada Real ("Trae tus Datos") (Completado)
Generación directa de diagramas certificados desde artefactos existentes sin redactar prompts manuales, usando únicamente la librería estándar de Python (`adapters/`):
- **SQL DDL / Prisma Schema -> `ER_DATA_MODEL`** automático detectando `PK`, `FK`, `ALTER TABLE` y `@relation` ([`adapters/sql_prisma_adapter.py`](adapters/sql_prisma_adapter.py)).
- **`docker-compose.yml` / Kubernetes multi-doc YAML / OpenAPI 3.x-Swagger 2.0 -> Topología polimórfica** (`browser`, `security`, `hexagon`, `queue`, `database`, `document`) ([`adapters/infra_adapter.py`](adapters/infra_adapter.py)).
- **Markdown (tablas y esquemas `#`/bullets) / CSV tabular -> Auto-routing a `Gantt`, `Quadrant`, `Radar`, `Value Chain` o `Tree`** ([`adapters/tabular_markdown_adapter.py`](adapters/tabular_markdown_adapter.py)).
- **Escáner AST de repositorio -> Mapa jerárquico de paquetes (`folder`) y dependencias verificadas** ([`adapters/repo_scanner_adapter.py`](adapters/repo_scanner_adapter.py)).
- **SDK & CLI:** `sketion.from_source(source, ...)`, `sketion.parse_source(...)` y `python3 sketion_cli.py import <fuente> --output <archivo.svg>`.

### `v12.2` — Organización Avanzada y Exportación Lista para Compartir (Completado)
- **Nuevos arquetipos (`visual_intelligence/archetypes_v12.py`):** **C4 Model** (Contexto/Contenedor/Componente con `System Boundary` y `ManhattanRouter`), **Customer Journey Map** (con curva emocional `-2..+2`), **Bento KPI Dashboard** (sparklines + barras de mezcla + callouts) y **Tabla Comparativa** (`comparison_table` con columna Hero recomendada y chips WCAG).
- **Paginación multi-tablero (`composition/storyboard_composer.py`):** `StoryboardComposer` particiona automáticamente arquitecturas densas (>12 nodos) en 3 tableros enlazados con breadcrumb (`Executive Overview -> Core Flow -> Data & Infra`) y exporta índice `STORYBOARD.md`.
- **Exportación multicanal (`export/multichannel_exporters.py`):** **Vector PDF 1.4** 100% puro Python stdlib, **PNG** nativo sin dependencias pip, **Mermaid** (`flowchart LR` `.mmd`) y **Tema Dual claro/oscuro** (`export_dual_theme` + `--dual-theme` con snippet `<picture>` para GitHub READMEs).

### `v12.3` — Validación Humana A/B, Servidor MCP Nativo y Empaquetado Moderno (Completado)
- **Visor local + Protocolo A/B (`v10.1`–`v10.3`):** [`validation/human_eval_viewer.py`](validation/human_eval_viewer.py) genera la aplicación web estática autocontenida [`docs/viewer/index.html`](docs/viewer/index.html) (`python3 sketion_cli.py viewer --serve`) para alternar estilos (`TECH`/`BLUEPRINT`/`MONO`/`INSTITUTIONAL`), inspeccionar `explain()`, ejecutar evaluación ciega A/B con `F01..F12` + `DAS`, exportar JSON y resumirlo con `python3 sketion_cli.py eval-report`.
- **Servidor MCP nativo de Sketion:** [`sketion_mcp_server.py`](sketion_mcp_server.py) (100% Python stdlib JSON-RPC 2.0 sobre stdio, también ejecutable como `sketion-mcp` o `python3 sketion_cli.py mcp`) expone 6 herramientas directas para agentes e IDEs: `sketion_compose`, `sketion_render`, `sketion_import`, `sketion_search_icons`, `sketion_storyboard` y `sketion_validate`.
- **Consolidación del paquete (`pyproject.toml`):** empaquetado PEP 621 moderno en [`pyproject.toml`](pyproject.toml) y [`setup.py`](setup.py) declarando únicamente los módulos activos (`sketion`, `adapters`, `composition`, `design`, `export`, `layout`, `render`, `repair`, `semantic`, `validation`, `visual_intelligence`) y excluyendo directorios legacy (`engines/`, `rendering/`, `architecture/`) del wheel distribuible sin romper los enlaces históricos a `templates/` y `templates_2/`.
