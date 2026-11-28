<div align="center">

<img src="assets/logo.png" alt="Sketion Official Logo" width="160"/>

# Sketion Diagram Design Engine (v13.0)

**Motor autónomo empresarial de diseño y composición visual de diagramas de arquitectura de software, infraestructura, sistemas complejos, negocios y estrategia.**  
*Produce lienzos vectoriales editoriales con cero colisiones, 100% libres de emojis, con reconocimiento automático de marcas, 20 patrones de composición, 27 tipos visuales + 4 arquetipos avanzados (`C4`, `Customer Journey`, `Bento KPI`, `Comparison Table`), 8 temas (incluyendo `OBSIDIAN` B&N y `MONO` `chroma == 0`), 10 adaptadores reales (SQL, Prisma, Docker, K8s, Terraform, OpenAPI, Minutas, MD, CSV, Repo AST Python/TS/JS) y exportación nativa a `.excalidraw`, `.svg`, `.pdf`, `.pptx`, `.png`, `.mmd` y `.miro.json`.*

[![GitHub Actions CI](https://github.com/luisrodriguez-rgb/Sketion-Diagram-Design-Engine-/actions/workflows/ci.yml/badge.svg)](https://github.com/luisrodriguez-rgb/Sketion-Diagram-Design-Engine-/actions/workflows/ci.yml)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![CI Tests](https://img.shields.io/badge/CI%20Tests-73%2F73%20PASS-brightgreen.svg)](tests/test_regression_ci.py)
[![Visual Consistency](https://img.shields.io/badge/VCS%20holdout-99.3%2F100-success.svg)](design/consistency.py)
[![27 Visual Types](https://img.shields.io/badge/Canonical%20Types-27%20Supported-purple.svg)](docs/gallery/README.md)
[![20 Composition Patterns](https://img.shields.io/badge/Composition%20Patterns-20%20Structural-blue.svg)](composition/composition_patterns.py)
[![Baseline Benchmark](https://img.shields.io/badge/vs%20flat--box%20baseline-50%2F50-orange.svg)](tests/holdout/comparative_benchmark.py)

</div>

---

## Muestrario Visual Destacado Sketion v11.0 (Generated SVGs)

Todos los diagramas abajo fueron generados directamente por el motor (`VCS >= 99.1`, `0` errores WCAG, `0` colisiones) e inspeccionados en `.svg` y `.excalidraw`:

<div align="center">

### 1. Fintech Zero-Trust & Bypass Seguro (`compose` + `BLUEPRINT` `#0B1120`)
<p align="center">
  <img src="docs/gallery/showcase_v11/01_blueprint_fintech_zero_trust.svg" alt="Fintech Zero-Trust Blueprint Dark Diagram" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/01_blueprint_fintech_zero_trust.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/01_blueprint_fintech_zero_trust.excalidraw)

---

### 2. Router Polimórfico Multi-Forma (`LayoutSolver(HIERARCHICAL)` + `MONO` Acromático)
<p align="center">
  <img src="docs/gallery/showcase_v11/02_mono_polymorphic_solver.svg" alt="Strict Achromatic Mono Polymorphic Layout Solver" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/02_mono_polymorphic_solver.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/02_mono_polymorphic_solver.excalidraw)

---

### 3. Triage Clínico por Carriles (`LayoutSolver(SWIMLANE)` + `ManhattanRouter`)
<p align="center">
  <img src="docs/gallery/showcase_v11/03_swimlane_clinical_manhattan.svg" alt="Clinical Triage Swimlane ManhattanRouter" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/03_swimlane_clinical_manhattan.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/03_swimlane_clinical_manhattan.excalidraw)

---

### 4. Ecosistema Clínico Denso de 14 Entidades (`render({"prompt": ...})` Retención 100%)
<p align="center">
  <img src="docs/gallery/showcase_v11/04_dense_clinical_14_entities.svg" alt="Dense 14 Entities Clinical Ecosystem" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/04_dense_clinical_14_entities.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/04_dense_clinical_14_entities.excalidraw)

---

### 5. Dominio No-Software: Cadena de Valor de Café Especial (`VALUE_CHAIN` + `audience="operations"`)
<p align="center">
  <img src="docs/gallery/showcase_v11/05_coffee_value_chain_non_tech.svg" alt="Specialty Coffee Value Chain Diagram" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/05_coffee_value_chain_non_tech.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/05_coffee_value_chain_non_tech.excalidraw)

---

### 6. Modelo Relacional Clínico PK/FK con Carriles U-Drop (`ER_DATA_MODEL`)
<p align="center">
  <img src="docs/gallery/showcase_v11/06_er_clinical_relationships.svg" alt="Clinical ER Data Model Diagram" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/06_er_clinical_relationships.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/06_er_clinical_relationships.excalidraw)

---

### 7. Logos Vectoriales Reales: SVGL + Iconify + Iconoir (`TECH` v12.0)
<p align="center">
  <img src="docs/gallery/showcase_v11/07_real_logos_svgl_iconoir.svg" alt="Real Vector Brand Logos SVGL and Iconoir Diagram" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/07_real_logos_svgl_iconoir.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/07_real_logos_svgl_iconoir.excalidraw)

---

### 8. Formas Polimórficas v12.0 & Assets Locales del Usuario (`INSTITUTIONAL`)
<p align="center">
  <img src="docs/gallery/showcase_v11/08_polymorphic_shapes_and_user_assets.svg" alt="Polymorphic Shapes Cloud Hexagon Document Folder Mockups KPI and Local PNG Logo" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/08_polymorphic_shapes_and_user_assets.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/08_polymorphic_shapes_and_user_assets.excalidraw) · Librerías Excalidraw v2 en [`assets/libraries/`](assets/libraries)

---

### 9. Adaptador Real `docker-compose.yml` -> Topología Cloud (`v12.1` + `BLUEPRINT`)
<p align="center">
  <img src="docs/gallery/showcase_v11/09_adapter_docker_compose_infra.svg" alt="Docker Compose to Cloud Topology Blueprint Diagram" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/09_adapter_docker_compose_infra.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/09_adapter_docker_compose_infra.excalidraw)

---

### 10. Adaptador Real Escáner AST de Repositorio -> Mapa de Módulos Sketion (`v12.1`)
<p align="center">
  <img src="docs/gallery/showcase_v11/10_adapter_repo_architecture_map.svg" alt="Sketion Codebase Python AST Module Dependency Map" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/10_adapter_repo_architecture_map.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/10_adapter_repo_architecture_map.excalidraw)

---

### 11. Arquetipo C4 Container Model con `ManhattanRouter` (`v12.2` + `BLUEPRINT`)
<p align="center">
  <img src="docs/gallery/showcase_v11/11_c4_container_blueprint.svg" alt="C4 Container Architecture Blueprint Dark Diagram" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/11_c4_container_blueprint.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/11_c4_container_blueprint.excalidraw)

---

### 12. Customer Journey Map con Curva Emocional (`v12.2` + `TECH`)
<p align="center">
  <img src="docs/gallery/showcase_v11/12_customer_journey_map.svg" alt="Customer Journey Map with Emotion Curve Diagram" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/12_customer_journey_map.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/12_customer_journey_map.excalidraw)

---

### 13. Executive Bento KPI Dashboard (`v12.2` + `INSTITUTIONAL`)
<p align="center">
  <img src="docs/gallery/showcase_v11/13_bento_kpi_dashboard.svg" alt="Executive Bento KPI Dashboard with Sparklines and Breakdown Bars" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/13_bento_kpi_dashboard.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/13_bento_kpi_dashboard.excalidraw)

---

### 14. Adaptador Real Terraform HCL (`.tf`) -> Arquitectura Cloud AWS (`v12.4` + `BLUEPRINT`)
<p align="center">
  <img src="docs/gallery/showcase_v11/14_adapter_terraform_aws_cloud.svg" alt="Terraform HCL to AWS Cloud Architecture Blueprint Diagram" width="100%"/>
</p>

[Ver SVG](docs/gallery/showcase_v11/14_adapter_terraform_aws_cloud.svg) · [Abrir Excalidraw](docs/gallery/showcase_v11/14_adapter_terraform_aws_cloud.excalidraw)

---

**[Explorar el catálogo completo de los 27 tipos visuales + Muestrario v11/v12](docs/gallery/README.md)**

</div>

---

## ¿Qué es Sketion y qué problema resuelve?

Los generadores tradicionales de diagramas (incluyendo los plugins estándar de LLMs) suelen fallar en 4 aspectos críticos:
1. **Monotonía Rectangular ("Monocultivo Visual"):** Dibujan todas las entidades como rectángulos idénticos. Una base de datos Postgres, una cola Kafka, un firewall y un usuario se ven exactamente iguales.
2. **Amontonamiento y Colisiones:** Los textos se cortan, las flechas atraviesan etiquetas y los marcos gigantes dejan un 70% de espacio vacío en blanco.
3. **Uso de Emojis Infantiles:** Utilizan emojis decorativos en lugar de iconografía vectorial técnica y sobria.
4. **Falta de Jerarquía de Información:** No existe distinción entre el componente nuclear (**Hero**) y los servicios auxiliares o metadatos.

**Sketion resuelve esto transformando el proceso en un problema de diseño editorial y compilación geométrica determinista.**

```text
                               SKETION DESIGN ENGINE PIPELINE
                                              │
      PROMPT / RAW SPEC                      │
             │                               │
             ▼                               │
  ┌───────────────────────┐                  │
  │ 1. SEMANTIC & INTENT  │ ─── Extrae entidades, roles, marcas y clasifica la intención
  └──────────┬────────────┘     en uno de los 27 tipos visuales canónicos.
             ▼                               │
  ┌───────────────────────┐                  │
  │ 2. DESIGN SYSTEM      │ ─── Aplica escalas formales de tipografía (Hero/Card/Body/Mono),
  └──────────┬────────────┘     espaciado matemático y 155+ íconos vectoriales puros.
             ▼                               │
  ┌───────────────────────┐                  │
  │ 3. POLYMORPHIC SHAPES │ ─── Asigna formas reales: Cilindros para BD, Tuberías para colas,
  └──────────┬────────────┘     Barreras para WAFs, Rombos para decisión, Pastillas para actores.
             ▼                               │
  ┌───────────────────────┐                  │
  │ 4. SPATIAL GEOMETRY   │ ─── Ruteo ortogonal a 90°, zonas verticales anti-colisión
  └──────────┬────────────┘     y auto-fit perimetral ceñido (margen de 35px exactos).
             ▼                               │
  ┌───────────────────────┐                  │
  │ 5. EXPORT & EXPLAIN   │ ─── Genera .excalidraw editable, .svg vectorial web estándar
  └───────────────────────┘     y la traza explicable de diseño (result.explain()).
```

---

## Blueprints Arquitectónicos del Motor (Excalidraw & SVG)

Hemos generado la documentación visual completa del funcionamiento del motor en dos niveles de profundidad:

<div align="center">

### 1. Diagrama de Arquitectura Técnica Integral (Para Desarrolladores)
*Pipeline de 6 etapas, modelo de contenido tipado, ruteo ortogonal Manhattan A*, 4 puertos magnéticos perimetrales, 20 patrones y SDK Python.*

[**Abrir SVG Técnico (`docs/sketion_engine_architecture.svg`)**](docs/sketion_engine_architecture.svg) · [**Descargar Editable (`docs/sketion_engine_architecture.excalidraw`)**](docs/sketion_engine_architecture.excalidraw)

---

### 2. Guía Visual Intuitiva (Para Todo Público / Negocios)
*El viaje de una idea en 4 pasos, comparativa visual Antes vs Después y catálogo de superpoderes explicados de forma clara y sin tecnicismos.*

[**Abrir SVG No Técnico (`docs/sketion_guia_no_tecnica.svg`)**](docs/sketion_guia_no_tecnica.svg) · [**Descargar Editable (`docs/sketion_guia_no_tecnica.excalidraw`)**](docs/sketion_guia_no_tecnica.excalidraw)

</div>

---

## Arquitectura del Sistema (Pipeline Unificado Sketion v11.0 GA)

```text
                                 SKETION DIAGRAM DESIGN ENGINE (v11.0 GA)
                                                    │
                 ┌──────────────────────────────────┴──────────────────────────────────┐
                 │                                                                     │
          SEMANTIC & IR CORE                                                LAYOUT & COMPOSITION ENGINE
                 │                                                                     │
      ┌──────────┴──────────┐                                               ┌──────────┴──────────┐
  ContentModel        Retrieval                                         LayoutSolver         ManhattanRouter
  (Nodes/Actors/      (Reference                                        (Sugiyama,           (A* 90°, Ports,
   Rels/Metrics)       Compositions)                                     Radial, Tree)        Zero-Collision)
                 │                                                                     │
                 └──────────────────────────────────┬──────────────────────────────────┘
                                                    │
                                         DESIGN & THEME ENGINE
                                 (8 Temas HSL + 0 Emojis + Inter Font)
                                                    │
                                         VALIDATION & VCS REPAIR
                                 (VCS medido + Closed-Loop Repair certificado solo si pasa)
                                                    │
                                         DUAL VECTOR SERIALIZER
                                 (.excalidraw JSON + .svg Vectorial Puro)
```

---

## Catálogo de los 27 Tipos Visuales Nativos

Inspirado en la taxonomía visual de **Diagram Design**, Sketion soporta 27 familias geométricas distintas. Cada tipo posee un motor de renderizado especializado:

* [**Acceder a la Galería Visual Completa en SVG (`docs/gallery/README.md`)**](docs/gallery/README.md)

| N° | Tipo Canónico | Estructura Geométrica | Vista Vectorial | Archivo Editable |
| :---: | :--- | :--- | :---: | :---: |
| **01** | **`architecture`** | VPC, Gateway Ingress, Core Hero, Servicios y BD | [01_architecture.svg](docs/gallery/27_types/01_architecture.svg) | [`.excalidraw`](docs/gallery/27_types/01_architecture.excalidraw) |
| **02** | **`flowchart`** | Bifurcación condicional Sí/No con rombos | [02_flowchart.svg](docs/gallery/27_types/02_flowchart.svg) | [`.excalidraw`](docs/gallery/27_types/02_flowchart.excalidraw) |
| **03** | **`sequence`** | Líneas de vida verticales y paso de mensajes | [03_sequence.svg](docs/gallery/27_types/03_sequence.svg) | [`.excalidraw`](docs/gallery/27_types/03_sequence.excalidraw) |
| **04** | **`state_machine`** | Estados finitos con bucles de reintento y fallback | [04_state_machine.svg](docs/gallery/27_types/04_state_machine.svg) | [`.excalidraw`](docs/gallery/27_types/04_state_machine.excalidraw) |
| **05** | **`er_data_model`** | Tablas relacionales con campos PK/FK y conectores | [05_er_data_model.svg](docs/gallery/27_types/05_er_data_model.svg) | [`.excalidraw`](docs/gallery/27_types/05_er_data_model.excalidraw) |
| **06** | **`timeline`** | Eje temporal continuo con hitos y entregables | [06_timeline.svg](docs/gallery/27_types/06_timeline.svg) | [`.excalidraw`](docs/gallery/27_types/06_timeline.excalidraw) |
| **07** | **`swimlane`** | Carriles multi-rol horizontales para handoffs | [07_swimlane.svg](docs/gallery/27_types/07_swimlane.svg) | [`.excalidraw`](docs/gallery/27_types/07_swimlane.excalidraw) |
| **08** | **`quadrant`** | Plano cartesiano 2x2 (Impacto vs Esfuerzo) | [08_quadrant.svg](docs/gallery/27_types/08_quadrant.svg) | [`.excalidraw`](docs/gallery/27_types/08_quadrant.excalidraw) |
| **09** | **`nested`** | Cajas anidadas con jerarquía por contención | [09_nested.svg](docs/gallery/27_types/09_nested.svg) | [`.excalidraw`](docs/gallery/27_types/09_nested.excalidraw) |
| **10** | **`tree`** | Árbol taxonómico ortogonal Padre -> Hijos | [10_tree.svg](docs/gallery/27_types/10_tree.svg) | [`.excalidraw`](docs/gallery/27_types/10_tree.excalidraw) |
| **11** | **`org_chart`** | Organigrama de liderazgo y estructura de equipos | [11_org_chart.svg](docs/gallery/27_types/11_org_chart.svg) | [`.excalidraw`](docs/gallery/27_types/11_org_chart.excalidraw) |
| **12** | **`venn`** | 3 Círculos intersectados con núcleo Hero central | [12_venn.svg](docs/gallery/27_types/12_venn.svg) | [`.excalidraw`](docs/gallery/27_types/12_venn.excalidraw) |
| **13** | **`layer_stack`** | Capas de abstracción apiladas con franja Hero | [13_layer_stack.svg](docs/gallery/27_types/13_layer_stack.svg) | [`.excalidraw`](docs/gallery/27_types/13_layer_stack.excalidraw) |
| **14** | **`pyramid_funnel`** | Pirámide de valor escalonada con drop-off | [14_pyramid_funnel.svg](docs/gallery/27_types/14_pyramid_funnel.svg) | [`.excalidraw`](docs/gallery/27_types/14_pyramid_funnel.excalidraw) |
| **15** | **`consultant_2x2`** | Matriz de 4 escenarios con celdas nombradas | [15_consultant_2x2.svg](docs/gallery/27_types/15_consultant_2x2.svg) | [`.excalidraw`](docs/gallery/27_types/15_consultant_2x2.excalidraw) |
| **16** | **`radar_spider`** | Polígono polar de evaluación multidimensional | [16_radar_spider.svg](docs/gallery/27_types/16_radar_spider.svg) | [`.excalidraw`](docs/gallery/27_types/16_radar_spider.excalidraw) |
| **17** | **`loop_flywheel`** | Estaciones orbitales alrededor de un núcleo PLG | [17_loop_flywheel.svg](docs/gallery/27_types/17_loop_flywheel.svg) | [`.excalidraw`](docs/gallery/27_types/17_loop_flywheel.excalidraw) |
| **18** | **`it_current_state`** | Mapa de modernización Legacy vs Target Cloud | [18_it_current_state.svg](docs/gallery/27_types/18_it_current_state.svg) | [`.excalidraw`](docs/gallery/27_types/18_it_current_state.excalidraw) |
| **19** | **`high_level`** | Visión macro sobre clúster Kubernetes EKS | [19_high_level.svg](docs/gallery/27_types/19_high_level.svg) | [`.excalidraw`](docs/gallery/27_types/19_high_level.excalidraw) |
| **20** | **`gantt`** | Calendario de fases y tareas con Milestone Gate | [20_gantt.svg](docs/gallery/27_types/20_gantt.svg) | [`.excalidraw`](docs/gallery/27_types/20_gantt.excalidraw) |
| **21** | **`scatter_plot`** | Dispersión de puntos con línea de regresión | [21_scatter_plot.svg](docs/gallery/27_types/21_scatter_plot.svg) | [`.excalidraw`](docs/gallery/27_types/21_scatter_plot.excalidraw) |
| **22** | **`process`** | Flujo secuencial de pasos de extremo a extremo | [22_process.svg](docs/gallery/27_types/22_process.svg) | [`.excalidraw`](docs/gallery/27_types/22_process.excalidraw) |
| **23** | **`medallion`** | Ingesta Lakehouse (Bronze -> Silver -> Gold) | [23_medallion.svg](docs/gallery/27_types/23_medallion.svg) | [`.excalidraw`](docs/gallery/27_types/23_medallion.excalidraw) |
| **24** | **`data_flow`** | Pipeline de datos con carriles de rol técnico | [24_data_flow.svg](docs/gallery/27_types/24_data_flow.svg) | [`.excalidraw`](docs/gallery/27_types/24_data_flow.excalidraw) |
| **25** | **`dp_integration`** | Fuentes -> Núcleo de Plataforma -> Consumidores | [25_dp_integration.svg](docs/gallery/27_types/25_dp_integration.svg) | [`.excalidraw`](docs/gallery/27_types/25_dp_integration.excalidraw) |
| **26** | **`dp_security_matrix`** | Matriz de permisos RBAC con chips de acceso | [26_dp_security_matrix.svg](docs/gallery/27_types/26_dp_security_matrix.svg) | [`.excalidraw`](docs/gallery/27_types/26_dp_security_matrix.excalidraw) |
| **27** | **`value_chain`** | Cadena de valor de Porter con margen de ganancia | [27_value_chain.svg](docs/gallery/27_types/27_value_chain.svg) | [`.excalidraw`](docs/gallery/27_types/27_value_chain.excalidraw) |

---

## Morfología de Componentes Semánticos (12+ Formas)

Sketion no limita los componentes a cajas estándar; utiliza una rica biblioteca de **formas semánticas especializadas**:

| Componente | Muestra Vectorial | Casos de Uso Típicos |
| :--- | :---: | :--- |
| **Cilindro de Base de Datos** | [shape_01_database_cylinder.svg](docs/gallery/shapes/shape_01_database_cylinder.svg) | PostgreSQL, MySQL, Redis, ClickHouse, Aurora, S3. |
| **Tubería de Streaming** | [shape_02_streaming_pipe.svg](docs/gallery/shapes/shape_02_streaming_pipe.svg) | Apache Kafka, RabbitMQ, Amazon SQS, EventBridge. |
| **Barrera Zero-Trust / WAF** | [shape_03_security_barrier_waf.svg](docs/gallery/shapes/shape_03_security_barrier_waf.svg) | Cloudflare WAF, Envoy mTLS Gateway, Firewalls. |
| **Pastilla de Actor / Cliente** | [shape_04_actor_pill.svg](docs/gallery/shapes/shape_04_actor_pill.svg) | Aplicaciones Web SPA, Apps Móviles, Dispositivos IoT, Usuarios. |
| **Rombo de Decisión** | [shape_05_decision_diamond.svg](docs/gallery/shapes/shape_05_decision_diamond.svg) | Reglas de negocio, scoring de riesgo, validadores de stock. |
| **Tarjeta Hero** | [shape_06_hero_card.svg](docs/gallery/shapes/shape_06_hero_card.svg) | El núcleo transaccional, Saga Orchestrator, motor central. |
| **Tarjeta de Métrica / KPI** | [shape_07_kpi_metric_card.svg](docs/gallery/shapes/shape_07_kpi_metric_card.svg) | SLAs de infraestructura, P99 Latency, tasas de conversión. |
| **Paso de Embudo (Funnel)** | [shape_08_conversion_funnel_step.svg](docs/gallery/shapes/shape_08_conversion_funnel_step.svg) | Etapas de onboarding, conversión de ventas, checkout. |
| **Control de Acción (Affordance)** | [shape_09_action_affordance_button.svg](docs/gallery/shapes/shape_09_action_affordance_button.svg) | Endpoints de API (`POST /v1/charge`), triggers de despliegue. |
| **Límite de Contenedor (VPC)** | [shape_10_vpc_container_boundary.svg](docs/gallery/shapes/shape_10_vpc_container_boundary.svg) | Subredes privadas, clústeres de Kubernetes, fronteras cloud. |

---

> [!IMPORTANT]
> ### GUIA MAESTRA DE INTEGRACION Y USO PASO A PASO
> **¿Quieres aprender a integrar y ejecutar Sketion en tu entorno favorito?**  
> Hemos preparado una guía completa paso a paso con recetas listas para usar en cualquier plataforma:
> 
> **[ABRIR GUIA DE USO UNIVERSAL (GUIA_DE_USO_UNIVERSAL.md)](GUIA_DE_USO_UNIVERSAL.md)**
> 
> * **100% Gratuito vs Planes Pro:** Descubre cómo ejecutar el motor en local con 0 costo de API o tokens frente a integraciones web.
> * **Python SDK y CLI Local:** Renderizado determinista con cálculo de coordenadas a 90°, márgenes perimetrales y auto-reparación.
> * **Integración en IDEs:** Configuración en **Antigravity IDE, Cursor, Windsurf y VS Code**.
> * **Integración en Web LLMs:** Instrucciones para **Claude Projects (Anthropic)** y **Custom GPTs (OpenAI)** con Code Interpreter.
> * **Biblioteca Central de Plantillas (62):** Explora las 62 plantillas curadas en SVG y Excalidraw en [**templates/README.md**](templates/README.md) (Estudio, Ingeniería, Software & IA, Negocios, Diseño & UX, Productividad).
> * **Biblioteca de Expansión v2 (150):** Accede a las 150 plantillas especializadas y benchmark estructural en [**templates_2/README.md**](templates_2/README.md) (C4 Nivel 1-3, Zero-Trust, Multi-Agente, SAFe, OEE, SPC). ¡Ecosistema total de **212 plantillas vectoriales puras**!
> * **Recetas de Prompts Listas:** Plantillas preparadas para copiar, pegar y generar diagramas en segundos.

---

## Instalación y Uso Rápido

### Instalación como Paquete de Python
```bash
git clone https://github.com/luisrodriguez-rgb/Sketion-Diagram-Design-Engine-.git
cd "Sketion-Diagram-Design-Engine-"
pip install -e .
```

---

## 1. Uso Programático con el SDK de Python

```python
import sketion
from design.theme_engine import ThemeEngine, VisualStyleType

# A. Composición autónoma desde lenguaje natural + tema visual
#    Estilos oficiales: NEUTRAL (EDITORIAL), INSTITUTIONAL, TECH, ENGINEERING, EDUCATION, MONO, BLUEPRINT
comp = sketion.compose(
    prompt=(
        "Arquitectura Fintech Zero-Trust: Cloudflare WAF filtra tráfico y lo envía a API Gateway, "
        "que enruta al Core de Pagos para publicar eventos en Kafka y persistir en Aurora Ledger DB."
    ),
    style=VisualStyleType.BLUEPRINT,
)
print(f"VCS={comp.vcs_score:.1f} | certified={comp.loop_report.is_certified}")
comp.export("fintech_blueprint.excalidraw")
comp.export("fintech_blueprint.svg", format="svg")

# B. Renderizado directo de cualquiera de los 27 tipos visuales con payload estructurado
er_res = sketion.render(
    payload={
        "title": "Modelo Relacional Clínico",
        "entities": [
            {"name": "pacientes", "fields": [("id", "UUID [PK]"), ("documento", "VARCHAR(32)")]},
            {"name": "citas", "is_hero": True, "fields": [("id", "UUID [PK]"), ("paciente_id", "UUID [FK]")]},
        ],
        "relationships": [
            {"from": "pacientes", "to": "citas", "cardinality": "1:N agenda"},
        ],
    },
    archetype=sketion.VisualType27.ER_DATA_MODEL,
    audience="engineer",
)
print(er_res.explain())
er_res.export("modelo_clinico.svg", format="svg")

# C. Layout polimórfico por carriles (SWIMLANE + ManhattanRouter)
palette = ThemeEngine.get_palette(VisualStyleType.INSTITUTIONAL)
scene = sketion.ExcalidrawScene(roughness=0, bg_color=palette.background)
fid = scene.add_frame("TRIAGE CLINICO", 20.0, 20.0, 1400.0, 620.0)
solver = sketion.LayoutSolver(algorithm=sketion.LayoutAlgorithm.SWIMLANE, origin_x=60.0, origin_y=90.0)
solver.add_node("pac", "Recepción Urgencias", role="actor", shape="actor", layer_index=0, group="ADMISION", description="Validación EPS")
solver.add_node("tri", "Comité Triaje IA", role="service", is_hero=True, badge="HERO TRIAGE", layer_index=1, group="EVALUACION", description="Prioridad I-V")
solver.connect("pac", "tri", label="clasificar")
solver.render_to_scene(scene, frame_id=fid, theme=palette)
scene.auto_fit_frame(fid, padding=42.0)
sketion.export(scene, "triage_swimlane.svg", format="svg")
# D. Adaptadores de Entrada Real v12.1 ("Trae tus Datos"): SQL, Prisma, Docker Compose, K8s, OpenAPI, MD, CSV o Repo AST
dc_res = sketion.from_source("docker-compose.yml", style=VisualStyleType.BLUEPRINT, output="infra.svg")
er_sql = sketion.from_source("schema.sql", output="er_from_sql.svg")
repo_map = sketion.from_source(".", source_type="repo", output="repo_ast.svg")

# E. Arquetipos v12.2 (C4 Model, Customer Journey, Bento KPI, Comparison Table) + Exportación Multicanal
c4_res = sketion.render(payload={"system_name": "PayFlow Core"}, archetype="c4_model", style=VisualStyleType.BLUEPRINT)
c4_res.export("payflow_c4.pdf")    # PDF 1.4 vectorial (100% stdlib)
c4_res.export("payflow_c4.pptx")   # PowerPoint 16:9 nativo editable (100% stdlib OpenXML)
c4_res.export("payflow_c4.png")    # PNG de alta resolución
c4_res.export("payflow_c4.mmd")    # Mermaid flowchart LR
tf_res = sketion.from_source("main.tf", style=VisualStyleType.BLUEPRINT, output="aws_infra.svg")
dual = sketion.export_dual_theme(
    lambda st: sketion.render(payload={"system_name": "PayFlow Core"}, archetype="c4_model", style=st),
    output_stem="docs/payflow_c4",
)
```

---

## 2. Uso desde la Línea de Comandos (CLI 2.0)

```bash
# Generar un diagrama desde prompt con reporte de explicabilidad:
python3 sketion_cli.py generate "Cloud-Native Payments Platform" --output payments.excalidraw --explain

# Exportar variante dual claro/oscuro (<picture> para GitHub README) o PDF/PNG/Mermaid:
python3 sketion_cli.py generate "PayFlow Platform" --archetype c4_model --dual-theme --output docs/payflow.svg
python3 sketion_cli.py import docker-compose.yml --style blueprint --output infra.pdf --explain
python3 sketion_cli.py import . --type repo --output repo_map.mmd

# Generar y exportar directamente como gráfico vectorial SVG:
python3 sketion_cli.py generate payload.json --output diagram.svg --audience executive

# Ejecutar el Grand Blind Holdout (160 prompts ciegos en 8 dominios):
python3 sketion_cli.py benchmark --holdout

# Ejecutar el benchmark comparativo contra Excalidraw Text-to-Diagram:
python3 sketion_cli.py benchmark --comparative

# Ejecutar la suite completa de Integración Continua (CI):
python3 sketion_cli.py benchmark --ci

# Validar y medir el score de calidad de cualquier archivo .excalidraw:
python3 sketion_cli.py validate payments.excalidraw

# Abrir el visor HTML interactivo + evaluador humano ciego A/B (F01-F12 / DAS):
python3 sketion_cli.py viewer --output docs/viewer/index.html --serve

# Agregar resultados exportados desde el evaluador humano A/B:
python3 sketion_cli.py eval-report sketion_human_ab_evaluations.json

# Iniciar el servidor MCP nativo (stdio JSON-RPC 2.0, cero dependencias pip):
python3 sketion_cli.py mcp
```

### 3. Integración como Servidor MCP Nativo (Antigravity, Cursor, Claude Desktop)

```json
{
  "mcpServers": {
    "sketion": {
      "command": "python3",
      "args": ["/ruta/a/Sketion-Diagram-Design-Engine-/sketion_mcp_server.py"]
    }
  }
}
```

Herramientas expuestas: `sketion_compose`, `sketion_render`, `sketion_import`, `sketion_search_icons`, `sketion_storyboard` y `sketion_validate`.

### 4. GitHub Action Reutilizable y Deploy Docker de Sketion Studio

```yaml
# .github/workflows/diagrams.yml — Auto-actualiza diagramas en cada PR
- name: Generate Architecture Diagram with Sketion
  uses: luisrodriguez-rgb/Sketion-Diagram-Design-Engine-@main
  with:
    source: docker-compose.yml # o main.tf, schema.prisma, . (Python/TS/JS AST)
    style: blueprint
    dual_theme: "true"
    output: docs/architecture.svg
```

```bash
# Levantar Sketion Studio (Live Playground + Galería + Evaluador A/B) en Docker:
docker build -t sketion-studio . && docker run -p 8765:8765 sketion-studio
```

---

## Certificación Cuantitativa y Benchmarks Auditados

| Dimensión de Calidad | Resultado Medido (2026-11-28) | Fuente |
| :--- | :---: | :---: |
| **Grand Blind Holdout (160 prompts sintéticos, 8 dominios)** | 160 / 160 pasan VCS >= 85 y `validate_scene` · VCS medio 99.32 · 5.481 elementos | `tests/holdout/holdout_runner.py` |
| **Comparativa vs baseline de cajas planas (no humana)** | 50 / 50 casos ganados con evaluadores automáticos · diversidad estructural 34.4 vs 12.0 | `tests/holdout/comparative_benchmark.py` |
| **Retención semántica (holdout)** | 805 / 805 entidades presentes en el lienzo | `tests/holdout/holdout_runner.py` |
| **Velocidad de renderizado** | 1.32 s para 160 diagramas (0.008 s / diagrama) | `tests/holdout/holdout_runner.py` |
| **Adversarial Holdout (negativo + positivo)** | 10 / 10 gates aprobados (27/27 tipos, MONO chroma=0, router 0 perforaciones/colapsos, >=95% retención) | `tests/holdout/adversarial_holdout.py` |
| **Suite de regresión CI** | 73 / 73 checks aprobados offline (27/27 tipos, MONO chroma=0, OBSIDIAN B&N, SVGL/Iconify, 7 formas v12.0, 10 adaptadores incl. Terraform/Minutas/Python+TS+JS AST, 4 arquetipos v12.2, PDF/PPTX con logos reales embebidos, Sketion Studio Drag&Drop + MCP + CI/Docker/Action v13.0) | `tests/test_regression_ci.py` |
| **27 tipos visuales** | 27 / 27 renderers consumen dinámicamente el payload del usuario (entidades, pasos, ejes, sets o prompt) | `visual_intelligence/visual_types_27.py` |

> [!NOTE]
> Estas métricas provienen de evaluadores automáticos del propio motor (VCS, `validate_scene`, PatternAuthenticity, DiversityJudge). No existe todavía una evaluación ciega con personas; cualquier cifra de "preferencia humana" anterior fue retirada.

---

## Documentación Adicional

* [**DEPLOY.md**](DEPLOY.md): Guía de despliegue público de Sketion Studio (Docker, Render, Railway, Hugging Face Spaces), publicación PyPI OIDC y GitHub Action.
* [**ASSETS_LICENSE.md**](ASSETS_LICENSE.md): Licencias y atribución de íconos Iconoir y logos vectoriales de marcas de terceros.
* [**SKETION_10_GA_CERTIFICATION.md**](docs/SKETION_10_GA_CERTIFICATION.md): Reporte oficial de auditoría cuantitativa, protocolos y certificación de producto.
* [**ROADMAP.md**](ROADMAP.md): Hoja de ruta estratégica completa y matriz de certificación de módulos (v11.0).
* [**GUIA_DE_USO_UNIVERSAL.md**](GUIA_DE_USO_UNIVERSAL.md): Guía maestra de integración en Antigravity IDE, Cursor, Claude Code y Web LLMs.
* [**docs/gallery/README.md**](docs/gallery/README.md): Galería visual interactiva con los 27 tipos en formato SVG.

---

## Licencia

MIT License — Desarrollado por el equipo de Sketion.
