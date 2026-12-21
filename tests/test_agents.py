import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient

from kenzo_ai_core.contracts import InventoryItem
from kenzo_ai_core.main import app
from kenzo_ai_core.orchestrator import Orchestrator
from kenzo_ai_core.storage import list_inventory, save_inventory_item


def test_guardian_blocks_duplicate_identifiers() -> None:
    item = InventoryItem(id="m1", name="Module 1")
    report = Orchestrator().run_inventory_audit([item, item])
    assert report.status == "blocked"
    assert report.findings[0].severity == "critical"


def test_auditor_reports_missing_baseline_details() -> None:
    item = InventoryItem(id="m1", name="Module 1")
    report = Orchestrator().run_inventory_audit([item])
    codes = {finding.code for finding in report.findings}
    assert report.status == "completed"
    assert "INVENTORY_DESCRIPTION_MISSING" in codes
    assert "BASELINE_NOT_VERIFIED" in codes


def test_auditor_warns_when_inventory_is_empty() -> None:
    report = Orchestrator().run_inventory_audit([])
    assert report.status == "completed"
    assert report.findings[0].code == "INVENTORY_EMPTY"


def test_inventory_storage_is_persistent_and_does_not_overwrite(tmp_path: Path) -> None:
    db = tmp_path / "inventory.db"
    item = InventoryItem(id="m1", name="Module 1")
    save_inventory_item(item, db)
    assert list_inventory(db) == [item]
    try:
        save_inventory_item(item, db)
    except sqlite3.IntegrityError:
        pass
    else:
        raise AssertionError("Duplicate IDs must not overwrite an existing inventory item")


def test_inventory_api_uses_database(tmp_path: Path, monkeypatch) -> None:
    import kenzo_ai_core.main as main_module
    monkeypatch.setattr(main_module, "DB_PATH", tmp_path / "api.db")
    client = TestClient(app)
    response = client.post("/api/v1/inventory", json={"id": "api1", "name": "API module"})
    assert response.status_code == 201
    assert client.get("/api/v1/inventory").json()[0]["id"] == "api1"
