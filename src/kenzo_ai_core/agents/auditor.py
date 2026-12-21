"""Auditor agent: identifies documentation and verification gaps."""

from kenzo_ai_core.contracts import AuditFinding, InventoryItem


class AuditorAgent:
    name = "auditor"

    def audit(self, items: list[InventoryItem]) -> list[AuditFinding]:
        findings: list[AuditFinding] = []
        if not items:
            findings.append(AuditFinding(
                code="INVENTORY_EMPTY", severity="warning", item_id="__inventory__",
                message="No automation capabilities have been registered yet; the automation itself has not been audited.",
                recommendation="Populate the inventory from an authoritative MUSE export or verified module documentation before making improvement decisions.",
            ))
            return findings
        for item in items:
            if not item.description.strip():
                findings.append(AuditFinding(
                    code="INVENTORY_DESCRIPTION_MISSING", severity="warning",
                    item_id=item.id, message="Capability has no description.",
                    recommendation="Document its purpose and expected behavior before changing it.",
                ))
            if not item.acceptance_criteria:
                findings.append(AuditFinding(
                    code="ACCEPTANCE_CRITERIA_MISSING", severity="warning",
                    item_id=item.id, message="Capability has no acceptance criteria.",
                    recommendation="Define observable criteria so future improvements can be regression-tested.",
                ))
            if not item.verified:
                findings.append(AuditFinding(
                    code="BASELINE_NOT_VERIFIED", severity="info",
                    item_id=item.id, message="Current behavior has not yet been verified.",
                    recommendation="Confirm the live behavior and record evidence before approving changes.",
                ))
            if item.active and not item.outputs:
                findings.append(AuditFinding(
                    code="OUTPUTS_UNDOCUMENTED", severity="warning",
                    item_id=item.id, message="Active capability has no documented outputs.",
                    recommendation="Record its outputs and downstream consumers.",
                ))
        return findings
