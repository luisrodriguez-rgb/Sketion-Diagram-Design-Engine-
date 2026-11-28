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
| **Brand & Vector Asset Catalog** | v12.0 | **IN PROGRESS** | 80+ marcas en [`brand_registry.py`](visual_intelligence/brand_registry.py), 155+ íconos locales y `RemoteAssetResolver` conectado a **SVGL** (`api.svgl.app`) + **Iconify/Iconoir** (`api.iconify.design`) con pack curado offline en [`assets/brands/`](assets/brands) y [`assets/icons/`](assets/icons) ([`render/remote_assets.py`](render/remote_assets.py)). |
| **Exporters (SVG + Excalidraw + Miro)** | v12.0 | **CERTIFIED** | SVG puro con aislamiento de IDs `<defs>` y `.excalidraw` con imágenes SVG embebidas en base64 ([`export/svg_exporter.py`](export/svg_exporter.py)). |
| **E2E Regression CI & Adversarial Gates** | v12.0 | **CERTIFIED** | Suite CI offline ([`tests/test_regression_ci.py`](tests/test_regression_ci.py)) + 10 gates adversariales ([`tests/holdout/adversarial_holdout.py`](tests/holdout/adversarial_holdout.py)) + Holdout de 160 prompts ([`tests/holdout/holdout_runner.py`](tests/holdout/holdout_runner.py)). |
| **Production SDK & Unified CLI** | v12.0 | **PRODUCTION READY** | SDK Python (`render`, `compose`, `RemoteAssetResolver`) y CLI con `--mode`, `--style`, `--remote-assets` y `--adversarial` ([`sketion_cli.py`](sketion_cli.py)). |
| **Human Blind Eval & Failure Taxonomy UI** | v10.1-v10.3 | **PENDING** | Enum `F01..F12` y `DesignAdvantageScore` definidos en [`validation/failure_taxonomy.py`](validation/failure_taxonomy.py); falta herramienta A/B humana y dashboard interactivo (ver `v12.3`). |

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
v12.0 (En curso): Logos reales SVGL + Iconify/Iconoir + Imágenes del usuario + Formas polimórficas nuevas
   |
v12.1: Adaptadores de entrada real (SQL/Prisma -> ER, Docker/K8s YAML -> Infra, Markdown/CSV -> Diagramas)
   |
v12.2: Nuevos arquetipos (C4 Model, Customer Journey, Bento KPI) + Storyboards multi-tablero + PNG/PDF/Dual Theme
   |
v12.3: Visor HTML interactivo + Evaluador humano A/B (F01-F12 / DAS) + Servidor MCP & limpieza legacy
```

### `v11.1` — Coherencia Técnica y Ajuste de Lienzo (Completado)
- Compactación automática de ancho en `_solve_swimlane()` para eliminar colas vacías a la derecha (`F09_EXCESSIVE_WHITESPACE`).
- Actualización de [`sketion_cli.py`](sketion_cli.py) para soportar `compose`, selección de tema `--style`, `--remote-assets` y `--adversarial`.
- Eliminación de rutas absolutas locales en [`tests/holdout/holdout_runner.py`](tests/holdout/holdout_runner.py).

### `v12.0` — Catálogo Visual Vivo: APIs Vectoriales, Logos Reales y Formas Polimórficas
- **Fase A (Integrada):** [`RemoteAssetResolver`](render/remote_assets.py) conectado a **SVGL** (`https://api.svgl.app`, variantes light/dark) e **Iconify** (`https://api.iconify.design` para **Iconoir**, **Lucide**, **Simple Icons** y **Logos**), caché en disco, sanitización anti-XSS, recolorizado automático a `chroma == 0` en modo `MONO`, pack curado offline en `assets/brands/` y `assets/icons/`, más aislamiento de `<defs>` en [`export/svg_exporter.py`](export/svg_exporter.py).
- **Fase B (Siguiente):**
  - Exponer soporte directo de `logo_path` / `image` del usuario en payloads y `--assets` en el CLI para branding empresarial personalizado.
  - Ampliar el vocabulario polimórfico conectado a `compose()` y `LayoutSolver`: **hexágono** (microservicios/APIs), **nube** (servicios externos/SaaS), **documento** (contratos/políticas), **carpeta/paquete** (repositorios), **mockup móvil/navegador** (UX/producto), **tarjeta KPI con sparkline/delta** y **callouts numerados**.
  - Conectar primitivas existentes subutilizadas (`add_uml_class`, `add_kanban_board`, `add_code_block`, `add_chevron_ribbon`, `add_k8s_node`) al selector semántico y publicar paquetes `.excalidrawlib` en `assets/libraries/`.

### `v12.1` — Adaptadores de Entrada Real ("Trae tus Datos")
Generar diagramas directamente desde artefactos existentes sin redactar prompts manuales:
- **SQL DDL / Prisma Schema -> `ER_DATA_MODEL`** automático detectando `PK`, `FK` y cardinalidades.
- **`docker-compose.yml` / Kubernetes YAML / OpenAPI -> `architecture` / `sequence` / `security`**.
- **Markdown / CSV / JSON tabular -> `Tree`, `Gantt`, `Quadrant`, `Radar`, `Org Chart`, `Value Chain`**.
- **Escáner de repositorio -> Mapa de módulos y dependencias**.

### `v12.2` — Organización Avanzada y Exportación Listas para Compartir
- **Nuevos arquetipos:** C4 Model (Contexto/Contenedor/Componente), Customer Journey Map (con curva emocional), Bento KPI Dashboard y Tabla Comparativa.
- **Paginación multi-tablero (Storyboard):** partición automática cuando un sistema supera ~16–20 nodos en vistas enlazadas (Resumen Ejecutivo -> Flujo Detallado -> Datos).
- **Exportación multicanal:** PNG de alta resolución sin dependencias pesadas externas, PDF vectorial, tema dual claro/oscuro (`<picture>`) para GitHub READMEs y salida Mermaid.

### `v12.3` — Validación Humana A/B, Servidor MCP y Limpieza Legacy
- **Visor local + Protocolo A/B (`v10.1`–`v10.3`):** aplicación web estática para inspeccionar diagramas, alternar estilos (`BLUEPRINT`/`MONO`/`TECH`/`EDITORIAL`), revisar `explain()` y registrar preferencias humanas junto con la taxonomía `F01..F12` en [`validation/failure_taxonomy.py`](validation/failure_taxonomy.py).
- **Servidor MCP nativo de Sketion:** exponer `compose`, `render` y búsqueda de íconos Iconify/SVGL como herramientas directas para agentes e IDEs.
- **Consolidación del repositorio:** archivar carpetas legacy redundantes (`engines/`, `rendering/`, `templates/`) detrás de un `pyproject.toml` instalable.
