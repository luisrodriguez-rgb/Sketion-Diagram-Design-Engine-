---
name: sketion
description: Motor autónomo de composición visual y generación de diagramas de arquitectura de software, ingeniería de procesos, sistemas complejos, negocios y estrategia en Excalidraw y SVG (v11.0 GA). Úsalo cuando el usuario pida diseñar, generar, diagramar o visualizar arquitecturas, flujos, secuencias, bases de datos o diagramas Excalidraw / SVG.
---

# Sketion Visual Composition Engine (v11.0 GA)

Sketion es un motor de compilación geométrica y diseño editorial para diagramas vectoriales (`.excalidraw`, `.svg` con tipografía `Inter`/`JetBrains Mono` e imágenes embebidas, y `.miro.json`), con **0 emojis**, **ruteo ortogonal Manhattan A*** a 90° sin colisiones, **formas polimórficas reales** y **diversidad topológica estricta**.

---

## MANDATOS INMUTABLES ANTI-PEREZA Y ANTI-MONOTONÍA

> [!CRITICAL]
> 1. **PROHIBIDO EL MOLDE MANUAL REPETITIVO (`add_rect` + barra oscura + viñetas):**
>    Nunca apiles rectángulos idénticos con barras sólidas superiores y listas de texto con coordenadas fijas copiadas de plantillas anteriores. Eso produce diagramas planos idénticos ("hojas de cálculo con bordes").
> 2. **PROHIBIDO EL "BULLET-POINT DUMP":**
>    Máximo **2 líneas de texto por nodo** (1 Título + 1 Subtítulo técnico corto). No metas párrafos ni listas largas de viñetas (`•`, `-`) dentro de las cajas. La explicación extensa va en el chat, no en el lienzo.
> 3. **CERO EMOJIS EN TEXTO, TÍTULOS O CÓDIGO:**
>    Usa íconos vectoriales puros (`add_icon`, `add_quad_card(..., icon=...)`), marcas (`BrandRegistry`) o formas semánticas, jamás emojis Unicode.
> 4. **USA PRIMERO EL MOTOR DECLARATIVO (`LayoutSolver`, `sketion.render`, `sketion.compose`):**
>    Calcula posiciones mediante `LayoutSolver` + `ManhattanRouter` o los motores topológicos antes de recurrir a primitivas manuales.

---

## SELECCIÓN DEL MODO DE GENERACIÓN ÓPTIMO

Elige el punto de entrada según la naturaleza del diagrama solicitado:

### 1. Arquitectura / Flujo / Grafo Custom con Cero Colisiones (`LayoutSolver` + `ManhattanRouter`)
Úsalo cuando tengas nodos y relaciones reales y necesites **formas polimórficas** (`actor`, `security`, `diamond`, `database`, `stream`, `card`) y **flechas ortogonales a 90°** que eviten obstáculos automáticamente sin coordenadas manuales.

```python
import sketion
from sketion import LayoutSolver, LayoutAlgorithm, ExcalidrawScene

solver = LayoutSolver(algorithm=LayoutAlgorithm.HIERARCHICAL, direction="LR", origin_x=80, origin_y=120)

solver.add_node("client", "Portal Web & App", role="actor", shape="actor", layer_index=0)
solver.add_node("waf", "Cloudflare WAF", role="security", shape="security", layer_index=1, description="TLS 1.3 · Rate Limit")
solver.add_node("check", "Stock > 0?", role="decision", shape="diamond", layer_index=2)
solver.add_node("core", "Order Orchestrator", role="service", shape="card", layer_index=3, is_hero=True, description="Saga ACID < 40ms")
solver.add_node("db", "Aurora PostgreSQL", role="database", shape="database", layer_index=4, description="Master-Replica")
solver.add_node("bus", "Kafka Event Bus", role="stream", shape="stream", layer_index=4, description="orders.created, tx.settled")

solver.connect("client", "waf", label="HTTPS")
solver.connect("waf", "check", label="mTLS")
solver.connect("check", "core", label="YES", relation_type="critical")
solver.connect("core", "db", label="SQL :5432")
solver.connect("core", "bus", label="Async Event")

scene = ExcalidrawScene(roughness=0, bg_color="#F8FAFC")
fid = scene.add_frame("Order Processing Architecture", 0, 0, 1600, 900)
solver.render_to_scene(scene, frame_id=fid)
scene.auto_fit_frame(fid, padding=40.0)

sketion.export(scene, "order_arch.excalidraw")
sketion.export(scene, "order_arch.svg", format="svg")
```

### 2. Renderizado por Arquetipo / Audiencia / Tipo Canónico (`sketion.render`)
Soporta los **9 Arquetipos Canónicos** (`matriz`, `board`, `flujo`, `timeline`, `red`, `dashboard`, `cerebro`, `arbol`, `storyboard`), además de los **27 tipos visuales** (`er_data_model`, `flowchart`, `sequence`, `venn`, `radar_spider`, `medallion`, `value_chain`, etc.) y diferenciación real por audiencia (`engineer`, `executive`, `operations`, `auditor`).

```python
import sketion

payload = {
    "title": "Plataforma de Trazabilidad Cafetera",
    "layers": [
        {"name": "1. Origen & Captura", "entities": [
            {"label": "App Caficultor", "role": "actor", "description": "Registro de lotes"},
            {"label": "Gateway API", "role": "security", "description": "OAuth2 + Rate Limit"}
        ]},
        {"name": "2. Procesamiento Central", "entities": [
            {"label": "Motor de Calidad SCA", "role": "service", "is_hero": True, "description": "Scoring y trazabilidad"},
            {"label": "Bus de Eventos Kafka", "role": "stream", "description": "lote.creado, catacion.ok"}
        ]},
        {"name": "3. Persistencia", "entities": [
            {"label": "PostgreSQL Ledger", "role": "database", "description": "Registro inmutable ACID"}
        ]}
    ]
}

res = sketion.render(
    payload=payload,
    archetype="red",        # o "flujo", "cerebro", "matriz", "dashboard", "er_data_model", "auto"
    audience="executive",   # "engineer", "executive", "operations", "auditor"
    aspect_ratio="16:9"
)
res.export("cafetera.excalidraw")
res.export("cafetera.svg", format="svg")
```

### 3. Composición Autónoma desde Prompt + Temas (`sketion.compose`)
Extrae entidades del prompt, selecciona patrón, aplica tema (`TECH`, `NEUTRAL`, `INSTITUTIONAL`, `ENGINEERING`, `EDUCATION`, `MONO`, `BLUEPRINT`) y ejecuta reparación en bucle cerrado.

```python
import sketion
from sketion import VisualStyleType

res = sketion.compose(
    prompt="Pipeline RAG: Ingesta PDF, Chunking, Embeddings, Milvus Vector DB, Guardrails y LLM Gateway",
    domain_hint="software",
    style=VisualStyleType.BLUEPRINT  # Tema oscuro técnico (#0B1120) o TECH / MONO / EDITORIAL
)
res.export("rag_blueprint.excalidraw")
res.export("rag_blueprint.svg", format="svg")
```

### 4. Imágenes Externas, Logos Propios y Primitivas Polimórficas (`ExcalidrawScene`)
Cuando necesites un layout editorial a medida o incrustar un logotipo/imagen externa (`.png`, `.jpg`, `.svg`):
- **Incrustar imagen o logo externo:** `scene.add_image("assets/logo.png", x=60, y=40, w=120, frame_id=fid)`
- **Formas semánticas:** `add_database_cylinder`, `add_streaming_pipe`, `add_security_barrier`, `add_actor_node`, `add_diamond`, `add_quad_card`, `add_technical_node` (todas envuelven texto automáticamente y adaptan el contraste si usas fondo oscuro).

---

## MATRIZ CANÓNICA DE LOS 9 ARQUETIPOS ESPACIALES

| Arquetipo | Casos de Uso | Firma Geométrica Obligatoria |
| :--- | :--- | :--- |
| **`matriz`** | SWOT/FODA, Lean Canvas, RICE, Eisenhower, Dual Split | Cuadrantes 2x2 con ejes ortogonales o Lean Canvas de 9 bloques |
| **`board`** | Kanban, Scrum, Sales Pipelines | Columnas verticales paralelas con límites WIP y badges |
| **`flujo`** | User Journeys, Service Blueprints, SOPs, Secuencias | Carriles horizontales (Swimlanes) con pasos secuenciales |
| **`timeline`** | Roadmaps Q1-Q4, Gantt, Milestones | Espina horizontal central con nodos ancla arriba/abajo |
| **`red`** | Arquitectura Cloud, Microservicios, RAG, C4 | Capas desacopladas con WAF, cilindros DB y tuberías de eventos |
| **`dashboard`** | Cockpits ejecutivos, DORA, Golden Signals | Fila superior de KPI chips + paneles operativos y estado |
| **`cerebro`** | Mind Maps, Hub & Spoke, Ecosistemas | Núcleo central Hero con satélites radiales 360° |
| **`arbol`** | Organigramas, Taxonomías, WBS, Decision Trees | Pirámide top-down con bifurcaciones ortogonales a 90° |
| **`storyboard`** | Pitch Decks, Antes vs Después, Narrativas | Secuencia horizontal de diapositivas con takeaways clave |

---

## REGLAS DE ORO DE DISEÑO Y VERIFICACIÓN OBLIGATORIA

1. **Presupuesto Cromático 90/10:** 90–95% neutros (`#FFFFFF`/`#F8FAFC` en claro o `#0B1120`/`#111827` en `BLUEPRINT`) y 5–10% acento único funcional (ej. `#2563EB`, `#D93829` o `#38BDF8` en oscuro). Prohibido mezclar >4 colores pastel.
2. **Aire Visual (>= 40%):** Deja margen generoso para que las flechas ortogonales viajen sin pisar textos ni bordes.
3. **El Detalle va en la Flecha:** Etiqueta las conexiones (`HTTPS POST`, `gRPC mTLS`, `SQL :5432`) en vez de llenar cajas con párrafos.
4. **Gate de Calidad Obligatorio antes de entregar:**
   - Ejecuta `sketion.validate(archivo_excalidraw)` y verifica `VisualConsistencyEngine.evaluate_scene(...)` (`passed=True`, 0 colisiones, 0 emojis).
   - Siempre que estés en macOS, rasteriza el `.svg` exportado con `qlmanage -t -s 1600 -o <dir> <archivo.svg>` e **inspecciona visualmente el `.png`** antes de dar el diagrama por terminado.
