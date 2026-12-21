"""HTTP application entry point."""

from fastapi import FastAPI

from kenzo_ai_core import __version__
from kenzo_ai_core.config import settings

app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description="Núcleo modular de inteligência artificial do ecossistema KENZO OS.",
)


@app.get("/", tags=["system"])
def root() -> dict[str, str]:
    """Return basic service identity."""
    return {
        "name": settings.app_name,
        "version": __version__,
        "environment": settings.environment,
        "status": "running",
    }


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    """Liveness check for deployment and monitoring."""
    return {"status": "healthy"}
