"""Evidence-aware automation map persistence and API tests."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from kenzo_ai_core.automation_map import (
    list_component_history,
    list_current_components,
    save_component,
)
from kenzo_ai_core.contracts import AutomationComponentInput
from kenzo_ai_core.main import app


def component(**overrides) -> AutomationComponentInput:
    values = {
        "component_id": "central",
        "name": "Central de Marketing",
        "component_type": "module",
        "description": "Componente principal informado pelo usuário.",
        "evidence_status": "inferred",
        "evidence_source": "Contexto anterior fornecido pelo usuário; aguarda exportação do MUSE.",
        "environment": "muse",
    }
    values.update(overrides)
    return AutomationComponentInput(**values)


def test_confirmed_component_requires_evidence_source() -> None:
    with pytest.raises(ValidationError):
        component(evidence_status="confirmed", evidence_source="")


def test_component_versions_are_appended_not_overwritten(tmp_path: Path) -> None:
    db_path = tmp_path / "automation.db"
    first = save_component(component(), db_path)
    second = save_component(
        component(description="Descrição revisada, mantendo a versão anterior."),
        db_path,
    )

    assert first.version == 1
    assert second.version == 2
    assert [item.version for item in list_component_history("central", db_path)] == [1, 2]
    assert list_current_components(db_path)[0].description == (
        "Descrição revisada, mantendo a versão anterior."
    )


def test_api_creates_and_lists_evidence_aware_components(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import kenzo_ai_core.main as main_module

    monkeypatch.setattr(main_module, "DB_PATH", tmp_path / "api.db")
    monkeypatch.setattr(main_module.settings, "environment", "development")
    monkeypatch.setattr(main_module.settings, "api_bearer_token", "")
    client = TestClient(app)

    payload = component().model_dump()
    response = client.post("/api/v1/automation/components", json=payload)
    assert response.status_code == 201
    assert response.json()["version"] == 1
    assert response.json()["evidence_status"] == "inferred"

    listing = client.get("/api/v1/automation/components")
    assert listing.status_code == 200
    assert listing.json()[0]["component_id"] == "central"

    history = client.get("/api/v1/automation/components?component_id=central")
    assert [item["version"] for item in history.json()] == [1]


def test_api_rejects_confirmed_component_without_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import kenzo_ai_core.main as main_module

    monkeypatch.setattr(main_module, "DB_PATH", tmp_path / "api-invalid.db")
    monkeypatch.setattr(main_module.settings, "environment", "development")
    monkeypatch.setattr(main_module.settings, "api_bearer_token", "")
    client = TestClient(app)

    payload = component().model_dump()
    payload["evidence_status"] = "confirmed"
    payload["evidence_source"] = ""
    response = client.post("/api/v1/automation/components", json=payload)
    assert response.status_code == 422
