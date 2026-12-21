"""Typed contracts shared by KENZO AI CORE components."""

from typing import Literal

from pydantic import BaseModel, Field, model_validator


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


class AutomationComponentInput(BaseModel):
    """Evidence-aware description of one component in the target automation."""

    component_id: str = Field(min_length=1, max_length=120)
    target_system: str = Field(
        default="CLINICA_MARKETING_MESTRE_UNIVERSAL", max_length=160
    )
    component_type: Literal[
        "module", "agent", "workflow", "rule", "trigger",
        "integration", "database", "output", "other"
    ] = "other"
    name: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=4000)
    evidence_status: Literal["confirmed", "inferred", "not_recovered"] = "not_recovered"
    evidence_source: str = Field(default="", max_length=1200)
    environment: Literal["muse", "github", "external", "planned", "unknown"] = "unknown"
    inputs: list[str] = Field(default_factory=list)
    outputs: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    triggers: list[str] = Field(default_factory=list)
    rules: list[str] = Field(default_factory=list)
    integrations: list[str] = Field(default_factory=list)
    owner: str = Field(default="", max_length=120)
    active: bool | None = None

    @model_validator(mode="after")
    def confirmed_components_require_evidence(self):
        if self.evidence_status == "confirmed" and not self.evidence_source.strip():
            raise ValueError("confirmed components require evidence_source")
        return self


class AutomationComponent(AutomationComponentInput):
    """Immutable version of an automation component record."""

    version: int = Field(ge=1)


class AssistantRequest(BaseModel):
    """A read-only consultation scoped to the user's automation."""

    prompt: str = Field(min_length=1, max_length=6000)
    context: str = Field(default="", max_length=12000)


class AssistantResponse(BaseModel):
    provider: str
    model: str
    answer: str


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


class AgentTaskRequest(BaseModel):
    """Governed task envelope shared by every specialized agent."""

    task_id: str = Field(min_length=1, max_length=120)
    target_system: str = Field(min_length=1, max_length=160)
    target_component: str = Field(min_length=1, max_length=160)
    source_evidence: list[str] = Field(default_factory=list)
    environment: Literal["muse", "github", "external", "planned", "unknown"]
    requested_operation: Literal[
        "audit", "analyze", "research", "plan_improvement", "assess_integration"
    ]
    permission_scope: list[str] = Field(default_factory=lambda: ["read_only"])
    acceptance_criteria: list[str] = Field(default_factory=list)
    approval_required: bool = True


class AgentProfile(BaseModel):
    """Role and non-escalating permissions for one specialized agent."""

    agent_id: str
    name: str
    responsibility: str
    allowed_operations: list[str]
    permission_scope: list[str]
    writes_enabled: bool = False


class AgentPlanStep(BaseModel):
    """A proposed step in a read-only multi-agent workflow."""

    agent_id: str
    purpose: str
    permission_scope: list[str]
    mode: Literal["read_only", "proposal_only"] = "read_only"
    requires_human_approval: bool = True


class AgentPlan(BaseModel):
    """Deterministic plan; it does not execute agents or modify external systems."""

    task_id: str
    target_system: str
    target_component: str
    environment: str
    status: Literal["planned"] = "planned"
    execution_mode: Literal["plan_only"] = "plan_only"
    steps: list[AgentPlanStep]
