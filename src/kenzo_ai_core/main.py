"""HTTP application entry point."""

import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException

from kenzo_ai_core import __version__
from kenzo_ai_core.config import settings
from kenzo_ai_core.contracts import AuditReport, InventoryItem
from kenzo_ai_core.orchestrator import Orchestrator
from kenzo_ai_core.storage import list_inventory, save_inventory_item

app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description="Núcleo modular de inteligência artificial do ecossistema KENZO OS.",
)

# Local persistent store for the first operational inventory capability.
DB_PATH = Path("data/kenzo_ai_core.db")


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


@app.post("/api/v1/inventory", response_model=InventoryItem, status_code=201, tags=["inventory"])
def create_inventory_item(item: InventoryItem) -> InventoryItem:
    """Register a capability without overwriting an existing inventory record."""
    try:
        save_inventory_item(item, DB_PATH)
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=409,
            detail="This inventory ID already exists. Existing capability was not changed.",
        ) from exc
    return item


@app.get("/api/v1/inventory", response_model=list[InventoryItem], tags=["inventory"])
def get_inventory() -> list[InventoryItem]:
    """Return the persisted functional inventory."""
    return list_inventory(DB_PATH)


@app.post("/api/v1/audit", response_model=AuditReport, tags=["agents"])
def run_audit() -> AuditReport:
    """Run the Guardian and Auditor against the saved inventory; performs no edits."""
    return Orchestrator().run_inventory_audit(list_inventory(DB_PATH))
