"""Guardian agent: validates inventory integrity before an audit."""

from kenzo_ai_core.contracts import InventoryItem


class GuardianAgent:
    name = "guardian"

    def validate_inventory(self, items: list[InventoryItem]) -> list[str]:
        errors: list[str] = []
        seen: set[str] = set()
        for item in items:
            if item.id in seen:
                errors.append(f"Duplicate inventory identifier: {item.id}")
            seen.add(item.id)
            if not item.name.strip():
                errors.append(f"Inventory item {item.id} has no name")
        return errors
