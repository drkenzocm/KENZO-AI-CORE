from pathlib import Path

from kenzo_ai_core.contracts import MemoryRecordInput
from kenzo_ai_core.memory import list_memories, save_memory


def test_memory_palace_keeps_versions(tmp_path: Path) -> None:
    db = tmp_path / "memory.db"
    first = MemoryRecordInput(
        memory_id="decision-1", content="Initial decision", source="user approval",
        status="confirmed", domain="governance",
    )
    second = MemoryRecordInput(
        memory_id="decision-1", content="Revised decision", source="user approval",
        status="confirmed", domain="governance",
    )
    saved_first = save_memory(first, db)
    saved_second = save_memory(second, db)
    history = list_memories(db, "decision-1")
    assert saved_first.version == 1
    assert saved_second.version == 2
    assert [item.content for item in history] == ["Initial decision", "Revised decision"]


def test_memory_palace_preserves_provenance(tmp_path: Path) -> None:
    db = tmp_path / "memory.db"
    record = MemoryRecordInput(
        memory_id="source-1", content="A verified fact", source="docs/manual.md",
        status="confirmed", domain="documentation",
    )
    saved = save_memory(record, db)
    assert saved.source == "docs/manual.md"
    assert saved.status == "confirmed"
