"""Typed contracts shared by KENZO AI CORE components."""

from typing import Literal

from pydantic import BaseModel, Field


class InventoryItem(BaseModel):
    """A documented capability in the user's automation."""

    id: str = Field(min_length=1, max_length=120)
    name: str = Field(min_length=1, max_length=200)
    category: str = Field(default="general", max_length=100)
    description: str = Field(default="", max_length=4000)
    inputs: list[str] = Field(default_factory=list)
    outputs: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    acceptance_criteria: list[str] = Field(default_factory=list)
    owner: str = Field(default="", max_length=120)
    active: bool = True
    verified: bool = False


class AuditFinding(BaseModel):
    code: str
    severity: Literal["info", "warning", "critical"]
    item_id: str
    message: str
    recommendation: str


class AuditReport(BaseModel):
    status: Literal["completed", "blocked"]
    items_audited: int
    findings: list[AuditFinding] = Field(default_factory=list)
    agents: list[str] = Field(default_factory=list)
    preservation_status: Literal["no_change_performed"] = "no_change_performed"


class MemoryRecordInput(BaseModel):
    """A durable, sourced memory entry; secrets must never be stored here."""

    memory_id: str = Field(min_length=1, max_length=120)
    content: str = Field(min_length=1, max_length=12000)
    kind: str = Field(default="knowledge", max_length=80)
    source: str = Field(min_length=1, max_length=1000)
    status: Literal["confirmed", "inferred", "unverified", "obsolete", "contested"] = "unverified"
    domain: str = Field(default="general", max_length=120)
    sensitivity: Literal["public", "internal", "sensitive"] = "internal"
    related_ids: list[str] = Field(default_factory=list)
    access_scope: list[str] = Field(default_factory=lambda: ["orchestrator"])


class MemoryRecord(MemoryRecordInput):
    version: int = Field(ge=1)
