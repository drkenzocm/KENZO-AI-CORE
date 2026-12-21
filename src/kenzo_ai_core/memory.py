"""Versioned SQLite storage for the KENZO Memory Palace."""

import sqlite3
from contextlib import closing
from pathlib import Path

from kenzo_ai_core.contracts import MemoryRecord, MemoryRecordInput


def save_memory(record: MemoryRecordInput, db_path: Path) -> MemoryRecord:
    """Append a new version; prior versions remain available for audit."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS memories "
            "(memory_id TEXT NOT NULL, version INTEGER NOT NULL, payload TEXT NOT NULL, "
            "PRIMARY KEY (memory_id, version))"
        )
        with connection:
            row = connection.execute(
                "SELECT COALESCE(MAX(version), 0) FROM memories WHERE memory_id = ?",
                (record.memory_id,),
            ).fetchone()
            version = int(row[0]) + 1
            stored = MemoryRecord(**record.model_dump(), version=version)
            connection.execute(
                "INSERT INTO memories (memory_id, version, payload) VALUES (?, ?, ?)",
                (stored.memory_id, stored.version, stored.model_dump_json()),
            )
    return stored


def list_memories(db_path: Path, memory_id: str | None = None) -> list[MemoryRecord]:
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS memories "
            "(memory_id TEXT NOT NULL, version INTEGER NOT NULL, payload TEXT NOT NULL, "
            "PRIMARY KEY (memory_id, version))"
        )
        if memory_id:
            rows = connection.execute(
                "SELECT payload FROM memories WHERE memory_id = ? ORDER BY version",
                (memory_id,),
            ).fetchall()
        else:
            rows = connection.execute(
                "SELECT payload FROM memories ORDER BY memory_id, version"
            ).fetchall()
    return [MemoryRecord.model_validate_json(row[0]) for row in rows]
