# Sketion v13.0 — Public Launch & Deployment Guide

Guía paso a paso para publicar **`sketion`** en PyPI (`pip install sketion`), desplegar **Sketion Studio** en una URL pública gratuita y habilitar la GitHub Action reutilizable.

---

## 1. Desplegar Sketion Studio en la Web (Cero Instalación para Usuarios)

El repositorio incluye un [`Dockerfile`](Dockerfile) ligero (`python:3.12-slim` + `librsvg2-bin` + protección `256 KB` y rate-limit `60 req/min` en `/api/generate`).

### A. Prueba local en Docker
```bash
docker build -t sketion-studio .
docker run -p 8765:8765 sketion-studio
# Abrir http://127.0.0.1:8765/index.html
```

### B. Render / Railway / Fly.io (Deploy en 1 minuto)
1. Crea un nuevo **Web Service** conectado a `luisrodriguez-rgb/Sketion-Diagram-Design-Engine-`.
2. Selecciona **Environment: Docker** (detecta automáticamente `./Dockerfile`).
3. Define el health check en `/api/health` (responde `200 {"status":"ok"}`).
4. Al desplegar, cualquier persona podrá arrastrar archivos `.sql`, `.tf`, `.csv`, `docker-compose.yml` o minutas `.txt`, subir el logo de su empresa y descargar `.svg`, `.excalidraw`, `.pdf`, `.pptx` o `.mmd` desde el navegador.

### C. Hugging Face Spaces (Gratis)
1. Crea un Space con SDK **Docker**.
2. En `README.md` del Space agrega `app_port: 8765` en el frontmatter YAML y apunta al `Dockerfile` del repositorio.

---

## 2. Publicar `sketion` en PyPI (`pip install sketion`)

El flujo [`.github/workflows/publish.yml`](.github/workflows/publish.yml) utiliza **PyPI Trusted Publishing (OIDC)** sin necesidad de guardar tokens secretos:

1. Crea una cuenta en [pypi.org](https://pypi.org) -> **Account Settings -> Publishing -> Add a new pending publisher**:
   - **PyPI Project Name:** `sketion`
   - **Owner:** `luisrodriguez-rgb`
   - **Repository:** `Sketion-Diagram-Design-Engine-`
   - **Workflow name:** `publish.yml`
   - **Environment name:** `pypi`
2. Crea y empuja el tag de lanzamiento desde este repo:
   ```bash
   git tag -a v13.0.0 -m "Sketion v13.0.0 — Autonomous Diagram Design Engine"
   git push origin v13.0.0
   ```
3. GitHub Actions ejecutará automáticamente la suite CI (`73/73` checks + `10/10` adversarial gates), construirá el wheel (`pyproject.toml`) y publicará en PyPI.

---

## 3. Usar Sketion como GitHub Action en Cualquier Repositorio

Cualquier equipo puede añadir esto en `.github/workflows/diagrams.yml`:

```yaml
name: Auto-Update Architecture Diagrams
on: [push]
jobs:
  diagrams:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: luisrodriguez-rgb/Sketion-Diagram-Design-Engine-@main
        with:
          source: docker-compose.yml   # o main.tf, schema.prisma, . (Python/TS/JS AST)
          style: obsidian
          dual_theme: "true"
          output: docs/architecture.svg
```
