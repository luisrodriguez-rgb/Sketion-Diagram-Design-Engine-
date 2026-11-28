FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SKETION_OFFLINE=1 \
    HOST=0.0.0.0 \
    PORT=8765

# librsvg2-bin habilita exportación PNG nativa de alta resolución en Linux
RUN apt-get update && apt-get install -y --no-install-recommends librsvg2-bin \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml setup.py sketion_cli.py sketion_mcp_server.py ./
COPY sketion ./sketion
COPY adapters ./adapters
COPY composition ./composition
COPY design ./design
COPY export ./export
COPY layout ./layout
COPY render ./render
COPY repair ./repair
COPY semantic ./semantic
COPY validation ./validation
COPY visual_intelligence ./visual_intelligence
COPY assets ./assets
COPY docs/gallery/showcase_v11 ./docs/gallery/showcase_v11

RUN python3 sketion_cli.py viewer --output /app/docs/viewer/index.html

EXPOSE 8765
CMD ["sh", "-c", "python3 sketion_cli.py viewer --output /app/docs/viewer/index.html --host ${HOST:-0.0.0.0} --port ${PORT:-8765} --serve"]
