<div align="center">

<img src="../assets/logo.png" alt="Sketion Official Logo" width="130"/>

# Sketion Visual Showcase Gallery (v11.0 GA)

**Catálogo Canónico de los 27 Tipos Visuales de Diagram Design & Arquitectura Editorial y Muestrario v11.0.**  
*Todos los diagramas son generados por el motor de forma 100% autónoma y exportados en formato vectorial web estándar (`.svg`) y editable nativo (`.excalidraw`).*

</div>

---

## 0. Muestrario Destacado Sketion v11.0 (`showcase_v11/`)

Ejemplos end-to-end generados con la arquitectura **Sketion v11.0 GA** (estética BLUEPRINT dark, MONO acromático estricto, Swimlane con `ManhattanRouter`, retención 100% en prompts densos, dominios no-software y modelo ER con carriles U-drop dedicados):

| # | Escenario / Dominio | Motor / Tema | Artefactos |
| :--- | :--- | :--- | :--- |
| **01** | **Fintech Zero-Trust Core** | `SECURITY_BARRIER` + `BLUEPRINT` (`#0B1120`) | [SVG](showcase_v11/01_blueprint_fintech_zero_trust.svg) · [Excalidraw](showcase_v11/01_blueprint_fintech_zero_trust.excalidraw) |
| **02** | **Router Polimórfico Multi-Forma** | `LayoutSolver(HIERARCHICAL)` + `MONO` | [SVG](showcase_v11/02_mono_polymorphic_solver.svg) · [Excalidraw](showcase_v11/02_mono_polymorphic_solver.excalidraw) |
| **03** | **Triage Clínico por Carriles** | `LayoutSolver(SWIMLANE)` + `ManhattanRouter` | [SVG](showcase_v11/03_swimlane_clinical_manhattan.svg) · [Excalidraw](showcase_v11/03_swimlane_clinical_manhattan.excalidraw) |
| **04** | **Ecosistema Salud (14 Entidades)** | `render({"prompt": ...})` retención 100% | [SVG](showcase_v11/04_dense_clinical_14_entities.svg) · [Excalidraw](showcase_v11/04_dense_clinical_14_entities.excalidraw) |
| **05** | **Cadena de Valor Café Especial** | `VALUE_CHAIN` (no-software) + `audience="operations"` | [SVG](showcase_v11/05_coffee_value_chain_non_tech.svg) · [Excalidraw](showcase_v11/05_coffee_value_chain_non_tech.excalidraw) |
| **06** | **Modelo Relacional Clínico (ER)** | `ER_DATA_MODEL` + U-drop `track_y` | [SVG](showcase_v11/06_er_clinical_relationships.svg) · [Excalidraw](showcase_v11/06_er_clinical_relationships.excalidraw) |
| **07** | **Logos Vectoriales Reales (SVGL + Iconoir)** | `RemoteAssetResolver` + `TECH` (`v12.0`) | [SVG](showcase_v11/07_real_logos_svgl_iconoir.svg) · [Excalidraw](showcase_v11/07_real_logos_svgl_iconoir.excalidraw) |
| **08** | **Formas Polimórficas + PNG de Usuario** | Hexágono, Nube, Doc, Carpeta, Mockups, KPI + `logo.png` (`v12.0`) | [SVG](showcase_v11/08_polymorphic_shapes_and_user_assets.svg) · [Excalidraw](showcase_v11/08_polymorphic_shapes_and_user_assets.excalidraw) |
| **09** | **Docker Compose -> Topología Cloud** | `sketion.from_source(docker_compose)` + `BLUEPRINT` (`v12.1`) | [SVG](showcase_v11/09_adapter_docker_compose_infra.svg) · [Excalidraw](showcase_v11/09_adapter_docker_compose_infra.excalidraw) |
| **10** | **Escáner AST de Repositorio** | `sketion.from_source(".", "repo")` + `folder` DAG (`v12.1`) | [SVG](showcase_v11/10_adapter_repo_architecture_map.svg) · [Excalidraw](showcase_v11/10_adapter_repo_architecture_map.excalidraw) |
| **11** | **C4 Container Architecture** | `archetype="c4_model"` + `ManhattanRouter` + `BLUEPRINT` (`v12.2`) | [SVG](showcase_v11/11_c4_container_blueprint.svg) · [Excalidraw](showcase_v11/11_c4_container_blueprint.excalidraw) |
| **12** | **Customer Journey Map** | `archetype="customer_journey"` + Curva Emocional (`v12.2`) | [SVG](showcase_v11/12_customer_journey_map.svg) · [Excalidraw](showcase_v11/12_customer_journey_map.excalidraw) |
| **13** | **Executive Bento KPI Dashboard** | `archetype="bento_kpi"` + Sparklines + Segment Mix (`v12.2`) | [SVG](showcase_v11/13_bento_kpi_dashboard.svg) · [Excalidraw](showcase_v11/13_bento_kpi_dashboard.excalidraw) |
| **14** | **Terraform HCL -> AWS Cloud** | `sketion.from_source(terraform)` + `BLUEPRINT` (`v12.4`) | [SVG](showcase_v11/14_adapter_terraform_aws_cloud.svg) · [Excalidraw](showcase_v11/14_adapter_terraform_aws_cloud.excalidraw) |

<p align="center">
  <img src="showcase_v11/01_blueprint_fintech_zero_trust.svg" alt="01 Fintech Zero-Trust BLUEPRINT" width="49%"/>
  <img src="showcase_v11/02_mono_polymorphic_solver.svg" alt="02 Polymorphic Solver MONO" width="49%"/>
</p>
<p align="center">
  <img src="showcase_v11/03_swimlane_clinical_manhattan.svg" alt="03 Clinical Swimlane ManhattanRouter" width="49%"/>
  <img src="showcase_v11/04_dense_clinical_14_entities.svg" alt="04 Dense 14 Entities Clinical" width="49%"/>
</p>
<p align="center">
  <img src="showcase_v11/05_coffee_value_chain_non_tech.svg" alt="05 Specialty Coffee Value Chain" width="49%"/>
  <img src="showcase_v11/06_er_clinical_relationships.svg" alt="06 Clinical ER Data Model" width="49%"/>
</p>
<p align="center">
  <img src="showcase_v11/07_real_logos_svgl_iconoir.svg" alt="07 Real Brand Logos SVGL and Iconoir" width="49%"/>
  <img src="showcase_v11/08_polymorphic_shapes_and_user_assets.svg" alt="08 Polymorphic Shapes and User PNG Assets" width="49%"/>
</p>
<p align="center">
  <img src="showcase_v11/09_adapter_docker_compose_infra.svg" alt="09 Docker Compose Real Input Adapter BLUEPRINT" width="49%"/>
  <img src="showcase_v11/10_adapter_repo_architecture_map.svg" alt="10 Python AST Repository Architecture Map" width="49%"/>
</p>
<p align="center">
  <img src="showcase_v11/11_c4_container_blueprint.svg" alt="11 C4 Container Model BLUEPRINT" width="49%"/>
  <img src="showcase_v11/12_customer_journey_map.svg" alt="12 Customer Journey Map with Emotion Curve" width="49%"/>
</p>
<p align="center">
  <img src="showcase_v11/13_bento_kpi_dashboard.svg" alt="13 Executive Bento KPI Dashboard" width="49%"/>
  <img src="showcase_v11/14_adapter_terraform_aws_cloud.svg" alt="14 Terraform HCL AWS Cloud Architecture BLUEPRINT" width="49%"/>
</p>

---

## 1. Arquitectura y Sistemas de Información

### 01. Architecture (Components + Connections)
> **Propósito:** Diagrama de bloques estructurado en VPC con zonas de red Ingress, Core Hero, Microservicios y Base de Datos ACID.  
> [Descargar `.excalidraw`](27_types/01_architecture.excalidraw) · [Ver Vectorial `.svg`](27_types/01_architecture.svg)

<p align="center">
  <img src="27_types/01_architecture.svg" alt="01 Architecture" width="100%"/>
</p>

---

### 19. High-Level (End-to-End Stack on a Cluster)
> **Propósito:** Visión macro end-to-end de una plataforma completa orquestada sobre un clúster Kubernetes Multi-AZ.  
> [Descargar `.excalidraw`](27_types/19_high_level.excalidraw) · [Ver Vectorial `.svg`](27_types/19_high_level.svg)

<p align="center">
  <img src="27_types/19_high_level.svg" alt="19 High Level" width="100%"/>
</p>

---

### 13. Layer Stack (Stacked Abstractions)
> **Propósito:** Pila de capas de abstracción funcionales con franja Hero para el motor transaccional.  
> [Descargar `.excalidraw`](27_types/13_layer_stack.excalidraw) · [Ver Vectorial `.svg`](27_types/13_layer_stack.svg)

<p align="center">
  <img src="27_types/13_layer_stack.svg" alt="13 Layer Stack" width="100%"/>
</p>

---

### 09. Nested (Hierarchy by Containment)
> **Propósito:** Jerarquía estricta por contención de cajas anidadas con sangría visual perimetral.  
> [Descargar `.excalidraw`](27_types/09_nested.excalidraw) · [Ver Vectorial `.svg`](27_types/09_nested.svg)

<p align="center">
  <img src="27_types/09_nested.svg" alt="09 Nested" width="100%"/>
</p>

---

### 18. IT Current-State (Legacy vs Modernization Target)
> **Propósito:** Análisis de transformación digital contrastando el panorama Legacy on-premise frente al Target Cloud.  
> [Descargar `.excalidraw`](27_types/18_it_current_state.excalidraw) · [Ver Vectorial `.svg`](27_types/18_it_current_state.svg)

<p align="center">
  <img src="27_types/18_it_current_state.svg" alt="18 IT Current State" width="100%"/>
</p>

---

## 2. Flujo, Procesos y Lógica de Ejecución

### 02. Flowchart (Decision Logic & Branching)
> **Propósito:** Lógica condicional de negocio con bifurcaciones Sí/No mediante rombos de decisión.  
> [Descargar `.excalidraw`](27_types/02_flowchart.excalidraw) · [Ver Vectorial `.svg`](27_types/02_flowchart.svg)

<p align="center">
  <img src="27_types/02_flowchart.svg" alt="02 Flowchart" width="100%"/>
</p>

---

### 03. Sequence (Messages Over Time)
> **Propósito:** Mensajería temporal asíncrona y llamadas sincrónicas entre líneas de vida verticales.  
> [Descargar `.excalidraw`](27_types/03_sequence.excalidraw) · [Ver Vectorial `.svg`](27_types/03_sequence.svg)

<p align="center">
  <img src="27_types/03_sequence.svg" alt="03 Sequence" width="100%"/>
</p>

---

### 04. State Machine (States + Transitions)
> **Propósito:** Estados finitos de un ciclo de vida con transiciones ordenadas, bucles de reintento y fallback.  
> [Descargar `.excalidraw`](27_types/04_state_machine.excalidraw) · [Ver Vectorial `.svg`](27_types/04_state_machine.svg)

<p align="center">
  <img src="27_types/04_state_machine.svg" alt="04 State Machine" width="100%"/>
</p>

---

### 07. Swimlane (Cross-Functional Flow)
> **Propósito:** Flujo de proceso multi-rol distribuido horizontalmente a través de carriles de responsabilidad.  
> [Descargar `.excalidraw`](27_types/07_swimlane.excalidraw) · [Ver Vectorial `.svg`](27_types/07_swimlane.svg)

<p align="center">
  <img src="27_types/07_swimlane.svg" alt="07 Swimlane" width="100%"/>
</p>

---

### 22. Process (Multi-Actor Sequential Workflow)
> **Propósito:** Cadena secuencial de pasos de extremo a extremo con hitos de validación intermedios.  
> [Descargar `.excalidraw`](27_types/22_process.excalidraw) · [Ver Vectorial `.svg`](27_types/22_process.svg)

<p align="center">
  <img src="27_types/22_process.svg" alt="22 Process" width="100%"/>
</p>

---

## 3. Datos, Almacenamiento e Integración

### 05. ER / Data Model (Entities + Fields)
> **Propósito:** Esquema de entidades de base de datos relacional con columnas tipadas, llaves PK/FK y relaciones.  
> [Descargar `.excalidraw`](27_types/05_er_data_model.excalidraw) · [Ver Vectorial `.svg`](27_types/05_er_data_model.svg)

<p align="center">
  <img src="27_types/05_er_data_model.svg" alt="05 ER Data Model" width="100%"/>
</p>

---

### 23. Medallion (Bronze -> Silver -> Gold Lakehouse)
> **Propósito:** Arquitectura Lakehouse de ingestión multi-capa con conectores en arco superior.  
> [Descargar `.excalidraw`](27_types/23_medallion.excalidraw) · [Ver Vectorial `.svg`](27_types/23_medallion.svg)

<p align="center">
  <img src="27_types/23_medallion.svg" alt="23 Medallion" width="100%"/>
</p>

---

### 24. Data Flow (Role-Scoped Pipeline Steps)
> **Propósito:** Pasos de transformación de datos acotados por carril de rol de ingeniería.  
> [Descargar `.excalidraw`](27_types/24_data_flow.excalidraw) · [Ver Vectorial `.svg`](27_types/24_data_flow.svg)

<p align="center">
  <img src="27_types/24_data_flow.svg" alt="24 Data Flow" width="100%"/>
</p>

---

### 25. DP Integration (Sources -> Core -> Consumers)
> **Propósito:** Topología de integración de fuentes de datos hacia el núcleo de procesamiento y consumidores finales.  
> [Descargar `.excalidraw`](27_types/25_dp_integration.excalidraw) · [Ver Vectorial `.svg`](27_types/25_dp_integration.svg)

<p align="center">
  <img src="27_types/25_dp_integration.svg" alt="25 DP Integration" width="100%"/>
</p>

---

### 26. DP Security Matrix (Role-Based Access Matrix)
> **Propósito:** Matriz tabular de permisos de acceso con chips de color por rol (Admin, Write, Read, None).  
> [Descargar `.excalidraw`](27_types/26_dp_security_matrix.excalidraw) · [Ver Vectorial `.svg`](27_types/26_dp_security_matrix.svg)

<p align="center">
  <img src="27_types/26_dp_security_matrix.svg" alt="26 DP Security Matrix" width="100%"/>
</p>

---

## 4. Estrategia, Negocio y Jerarquía

### 12. Venn (3-Set Overlap & Intersection Core)
> **Propósito:** Solapamiento de 3 conjuntos circulares con núcleo central Hero de producto enviable.  
> [Descargar `.excalidraw`](27_types/12_venn.excalidraw) · [Ver Vectorial `.svg`](27_types/12_venn.svg)

<p align="center">
  <img src="27_types/12_venn.svg" alt="12 Venn" width="100%"/>
</p>

---

### 14. Pyramid / Funnel (Ranked Hierarchy & Drop-Off)
> **Propósito:** Jerarquía piramidal escalonada con porcentajes de conversión y cúspide Hero.  
> [Descargar `.excalidraw`](27_types/14_pyramid_funnel.excalidraw) · [Ver Vectorial `.svg`](27_types/14_pyramid_funnel.svg)

<p align="center">
  <img src="27_types/14_pyramid_funnel.svg" alt="14 Pyramid Funnel" width="100%"/>
</p>

---

### 15. Consultant 2x2 (Scenario Matrix with Named Cells)
> **Propósito:** Matriz de 4 cuadrantes con celdas nombradas para toma de decisiones y evaluación de riesgo.  
> [Descargar `.excalidraw`](27_types/15_consultant_2x2.excalidraw) · [Ver Vectorial `.svg`](27_types/15_consultant_2x2.svg)

<p align="center">
  <img src="27_types/15_consultant_2x2.svg" alt="15 Consultant 2x2" width="100%"/>
</p>

---

### 08. Quadrant (Two-Axis Positioning)
> **Propósito:** Posicionamiento en ejes continuos X * Y (Impacto vs Esfuerzo) con grupos de puntos.  
> [Descargar `.excalidraw`](27_types/08_quadrant.excalidraw) · [Ver Vectorial `.svg`](27_types/08_quadrant.svg)

<p align="center">
  <img src="27_types/08_quadrant.svg" alt="08 Quadrant" width="100%"/>
</p>

---

### 17. Loop (Flywheel Growth Stations)
> **Propósito:** Estaciones orbitales continuas alrededor de un centro de crecimiento (Product-Led Growth).  
> [Descargar `.excalidraw`](27_types/17_loop_flywheel.excalidraw) · [Ver Vectorial `.svg`](27_types/17_loop_flywheel.svg)

<p align="center">
  <img src="27_types/17_loop_flywheel.svg" alt="17 Loop Flywheel" width="100%"/>
</p>

---

### 10. Tree (Parent -> Children Hierarchy)
> **Propósito:** Desglose taxonómico ortogonal ramificado desde el nodo raíz hacia las hojas.  
> [Descargar `.excalidraw`](27_types/10_tree.excalidraw) · [Ver Vectorial `.svg`](27_types/10_tree.svg)

<p align="center">
  <img src="27_types/10_tree.svg" alt="10 Tree" width="100%"/>
</p>

---

### 11. Org Chart (Ownership & Reporting Routing)
> **Propósito:** Estructura organizativa de liderazgo ejecutivo, directores y líderes de equipo.  
> [Descargar `.excalidraw`](27_types/11_org_chart.excalidraw) · [Ver Vectorial `.svg`](27_types/11_org_chart.svg)

<p align="center">
  <img src="27_types/11_org_chart.svg" alt="11 Org Chart" width="100%"/>
</p>

---

### 27. Value Chain (Porter Enterprise Value Flow)
> **Propósito:** Cadena de valor empresarial con actividades primarias y bloque terminal de margen de beneficio.  
> [Descargar `.excalidraw`](27_types/27_value_chain.excalidraw) · [Ver Vectorial `.svg`](27_types/27_value_chain.svg)

<p align="center">
  <img src="27_types/27_value_chain.svg" alt="27 Value Chain" width="100%"/>
</p>

---

## 5. Analítica, Métricas y Planificación

### 06. Timeline (Events on an Axis)
> **Propósito:** Hitos, entregables y fases sobre una línea de tiempo horizontal continua.  
> [Descargar `.excalidraw`](27_types/06_timeline.excalidraw) · [Ver Vectorial `.svg`](27_types/06_timeline.svg)

<p align="center">
  <img src="27_types/06_timeline.svg" alt="06 Timeline" width="100%"/>
</p>

---

### 20. Gantt (Tasks & Calendar Phases with Milestone Gate)
> **Propósito:** Cronograma de proyectos con barras de semanas, dependencias y rombo de pase a producción.  
> [Descargar `.excalidraw`](27_types/20_gantt.excalidraw) · [Ver Vectorial `.svg`](27_types/20_gantt.svg)

<p align="center">
  <img src="27_types/20_gantt.svg" alt="20 Gantt" width="100%"/>
</p>

---

### 16. Radar / Spider (Multi-Axis Polar Comparison)
> **Propósito:** Polígono polar de evaluación de competencias y capacidades multidimensionales en 5 ejes.  
> [Descargar `.excalidraw`](27_types/16_radar_spider.excalidraw) · [Ver Vectorial `.svg`](27_types/16_radar_spider.svg)

<p align="center">
  <img src="27_types/16_radar_spider.svg" alt="16 Radar Spider" width="100%"/>
</p>

---

### 21. Scatter Plot (Distribution & Trendline)
> **Propósito:** Gráfico de dispersión de datos con puntos discretos y línea de regresión punteada.  
> [Descargar `.excalidraw`](27_types/21_scatter_plot.excalidraw) · [Ver Vectorial `.svg`](27_types/21_scatter_plot.svg)

<p align="center">
  <img src="27_types/21_scatter_plot.svg" alt="21 Scatter Plot" width="100%"/>
</p>

---

## Primitivas Semánticas Especializadas ([`shapes/`](shapes/))
Muestrario de los 12 componentes visuales aislados:
* [Cilindro de Base de Datos](shapes/shape_01_database_cylinder.svg) · [Tubería Kafka](shapes/shape_02_streaming_pipe.svg) · [Barrera WAF](shapes/shape_03_security_barrier_waf.svg) · [Pastilla de Actor](shapes/shape_04_actor_pill.svg) · [Rombo de Decisión](shapes/shape_05_decision_diamond.svg) · [Tarjeta Hero](shapes/shape_06_hero_card.svg) · [Tarjeta KPI](shapes/shape_07_kpi_metric_card.svg) · [Paso de Embudo](shapes/shape_08_conversion_funnel_step.svg) · [Control de Acción](shapes/shape_09_action_affordance_button.svg) · [Límite VPC](shapes/shape_10_vpc_container_boundary.svg) · [Callout de Alerta](shapes/shape_11_alert_risk_callout.svg) · [Tarjeta Quad](shapes/shape_12_quad_card_standard.svg).
