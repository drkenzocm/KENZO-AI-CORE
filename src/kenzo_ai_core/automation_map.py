"""Versioned, evidence-aware inventory of the user's target automation."""

import sqlite3
from contextlib import closing
from pathlib import Path

from kenzo_ai_core.contracts import AutomationComponent, AutomationComponentInput


def _connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.execute(
        "CREATE TABLE IF NOT EXISTS automation_components ("
        "component_id TEXT NOT NULL, version INTEGER NOT NULL, payload TEXT NOT NULL, "
        "PRIMARY KEY (component_id, version))"
    )
    return connection


def save_component(
    component: AutomationComponentInput, db_path: Path
) -> AutomationComponent:
    """Append a version; never overwrite or delete an earlier component record."""
    with closing(_connect(db_path)) as connection:
        with connection:
            row = connection.execute(
                "SELECT COALESCE(MAX(version), 0) FROM automation_components "
                "WHERE component_id = ?",
                (component.component_id,),
            ).fetchone()
            version = int(row[0]) + 1
            stored = AutomationComponent(**component.model_dump(), version=version)
            connection.execute(
                "INSERT INTO automation_components "
                "(component_id, version, payload) VALUES (?, ?, ?)",
                (stored.component_id, stored.version, stored.model_dump_json()),
            )
    return stored


def list_current_components(db_path: Path) -> list[AutomationComponent]:
    """Return only the latest version of each component, preserving its history."""
    with closing(_connect(db_path)) as connection:
        rows = connection.execute(
            "SELECT payload FROM automation_components AS current "
            "WHERE version = (SELECT MAX(version) FROM automation_components "
            "AS history WHERE history.component_id = current.component_id) "
            "ORDER BY component_id"
        ).fetchall()
    return [AutomationComponent.model_validate_json(row[0]) for row in rows]


def list_component_history(
    component_id: str, db_path: Path
) -> list[AutomationComponent]:
    """Return every immutable version for one component."""
    with closing(_connect(db_path)) as connection:
        rows = connection.execute(
            "SELECT payload FROM automation_components "
            "WHERE component_id = ? ORDER BY version",
            (component_id,),
        ).fetchall()
    return [AutomationComponent.model_validate_json(row[0]) for row in rows]
