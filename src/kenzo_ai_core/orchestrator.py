"""Deterministic first-stage multi-agent orchestrator."""

from kenzo_ai_core.agents.auditor import AuditorAgent
from kenzo_ai_core.agents.guardian import GuardianAgent
from kenzo_ai_core.contracts import AuditReport, InventoryItem


class Orchestrator:
    """Coordinates the Guardian and Auditor without making automation changes."""

    def __init__(self) -> None:
        self.guardian = GuardianAgent()
        self.auditor = AuditorAgent()

    def run_inventory_audit(self, items: list[InventoryItem]) -> AuditReport:
        integrity_errors = self.guardian.validate_inventory(items)
        if integrity_errors:
            from kenzo_ai_core.contracts import AuditFinding

            return AuditReport(
                status="blocked", items_audited=0,
                agents=[self.guardian.name, self.auditor.name],
                findings=[AuditFinding(
                    code="INVENTORY_INTEGRITY_FAILURE", severity="critical",
                    item_id="__inventory__", message=error,
                    recommendation="Resolve inventory integrity errors before relying on audit results.",
                ) for error in integrity_errors],
            )
        return AuditReport(
            status="completed", items_audited=len(items),
            agents=[self.guardian.name, self.auditor.name],
            findings=self.auditor.audit(items),
        )
