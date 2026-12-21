"""Small SQLite persistence layer for the functional inventory."""

import sqlite3
from contextlib import closing
from pathlib import Path

from kenzo_ai_core.contracts import InventoryItem


DEFAULT_DB = Path("data/kenzo_ai_core.db")


def _connect(db_path: Path = DEFAULT_DB) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.execute(
        "CREATE TABLE IF NOT EXISTS inventory "
        "(item_id TEXT PRIMARY KEY, payload TEXT NOT NULL)"
    )
    return connection


def save_inventory_item(item: InventoryItem, db_path: Path = DEFAULT_DB) -> None:
    """Insert a new item; never silently overwrite an existing capability."""
    with closing(_connect(db_path)) as connection:
        with connection:
            connection.execute(
                "INSERT INTO inventory (item_id, payload) VALUES (?, ?)",
                (item.id, item.model_dump_json()),
            )


def list_inventory(db_path: Path = DEFAULT_DB) -> list[InventoryItem]:
    with closing(_connect(db_path)) as connection:
        rows = connection.execute(
            "SELECT payload FROM inventory ORDER BY item_id"
        ).fetchall()
    return [InventoryItem.model_validate_json(row[0]) for row in rows]
