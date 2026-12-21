# KENZO AI CORE — single-service image (REST API + integrated MCP /mcp).
# No secrets in the image: tokens come from the deploy provider's secret store.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    KENZO_ENVIRONMENT=production \
    KENZO_DB_PATH=/data/kenzo_ai_core.db

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install . \
    && useradd --create-home kenzo \
    && mkdir -p /data \
    && chown -R kenzo:kenzo /data /app

USER kenzo
VOLUME ["/data"]
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ.get('PORT','8000')+'/health', timeout=4)"

# PORT is injected by most hosts; default 8000 for local Docker.
CMD ["sh", "-c", "uvicorn kenzo_ai_core.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
