from pathlib import Path

from kenzo_ai_core.assistant_context import build_assistant_context
from kenzo_ai_core.automation_map import save_component
from kenzo_ai_core.contracts import (
    AutomationComponentInput,
    InventoryItem,
    MemoryRecordInput,
)
from kenzo_ai_core.memory import save_memory
from kenzo_ai_core.storage import save_inventory_item


def test_context_uses_latest_provenance_and_excludes_sensitive_memories(
    tmp_path: Path,
) -> None:
    db_path = tmp_path / "kenzo.db"
    save_component(
        AutomationComponentInput(
            component_id="crm-agendamento",
            name="Fluxo de agendamento",
            description="Encaminha leads para o CRM.",
            evidence_status="inferred",
            evidence_source="Relato do proprietário; ainda não validado no MUSE.",
            environment="muse",
        ),
        db_path,
    )
    save_inventory_item(
        InventoryItem(
            id="crm",
            name="Agendamento CRM",
            description="Registro de agendamentos e leads.",
            verified=False,
        ),
        db_path,
    )
    save_memory(
        MemoryRecordInput(
            memory_id="regra-crm",
            content="Versão antiga da regra de agendamento.",
            source="Notas do projeto",
            status="inferred",
            domain="automação",
            access_scope=["orchestrator"],
        ),
        db_path,
    )
    save_memory(
        MemoryRecordInput(
            memory_id="regra-crm",
            content="Versão atual: validar o lead antes do encaminhamento.",
            source="Decisão registrada",
            status="confirmed",
            domain="automação",
            access_scope=["assistant"],
        ),
        db_path,
    )
    save_memory(
        MemoryRecordInput(
            memory_id="segredo",
            content="CONTEUDO_SENSIVEL_NAO_DEVE_APARECER",
            source="Cofre",
            status="confirmed",
            sensitivity="sensitive",
            access_scope=["assistant"],
        ),
        db_path,
    )
    save_memory(
        MemoryRecordInput(
            memory_id="privada",
            content="MEMORIA_FORA_DO_ESCOPO",
            source="Privado",
            access_scope=["owner_only"],
        ),
        db_path,
    )

    context = build_assistant_context(
        "Como funciona o agendamento CRM?",
        "A automação usa um formulário.",
        db_path,
    )

    assert "[INFERRED] Fluxo de agendamento" in context
    assert "[NÃO VERIFICADO] Agendamento CRM" in context
    assert "Versão atual: validar o lead" in context
    assert "Versão antiga da regra" not in context
    assert "CONTEUDO_SENSIVEL_NAO_DEVE_APARECER" not in context
    assert "MEMORIA_FORA_DO_ESCOPO" not in context
    assert "não verificado independentemente" in context


def test_context_is_explicit_when_core_has_no_registered_records(
    tmp_path: Path,
) -> None:
    context = build_assistant_context("Audite a automação.", "", tmp_path / "empty.db")

    assert "Nenhum componente cadastrado" in context
    assert "Inventário sem registros" in context
    assert "Nenhuma memória elegível" in context
    assert "não comprova acesso ao MUSE ativo" in context
