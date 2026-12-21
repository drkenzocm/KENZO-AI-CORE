"""Build a provenance-aware, privacy-filtered context for assistant consultations."""

import re
from pathlib import Path
from typing import Any

from kenzo_ai_core.automation_map import list_current_components
from kenzo_ai_core.memory import list_memories
from kenzo_ai_core.storage import list_inventory

MAX_CONTEXT_CHARS = 10_000
MAX_RECORD_CHARS = 1_500
STOP_WORDS = {
    "para", "com", "uma", "umas", "uns", "dos", "das", "que", "por",
    "como", "qual", "quais", "sobre", "mais", "menos", "meu", "minha",
    "seu", "sua", "the", "and", "for", "with", "from", "this", "that",
}


def _terms(value: str) -> set[str]:
    return {
        term for term in re.findall(r"[a-zA-ZÀ-ÿ0-9_]{3,}", value.lower())
        if term not in STOP_WORDS
    }


def _score(record: dict[str, Any], terms: set[str]) -> int:
    if not terms:
        return 0
    haystack = " ".join(str(value) for value in record.values()).lower()
    return sum(1 for term in terms if term in haystack)


def _rank(records: list[dict[str, Any]], terms: set[str], limit: int) -> list[dict[str, Any]]:
    ranked = sorted(
        records,
        key=lambda record: (-_score(record, terms), str(record.get("component_id") or record.get("memory_id") or record.get("id") or "")),
    )
    matches = [record for record in ranked if _score(record, terms) > 0]
    return (matches or ranked)[:limit]


def _latest_memory_records(records: list[Any]) -> list[dict[str, Any]]:
    latest: dict[str, Any] = {}
    for record in records:
        if record.sensitivity == "sensitive" or record.status == "obsolete":
            continue
        if not {"assistant", "orchestrator"}.intersection(record.access_scope):
            continue
        current = latest.get(record.memory_id)
        if current is None or record.version > current.version:
            latest[record.memory_id] = record
    return [record.model_dump() for record in latest.values()]


def build_assistant_context(
    prompt: str,
    user_context: str,
    db_path: Path,
) -> str:
    """Return bounded context from Core records, excluding sensitive memories."""
    terms = _terms(prompt)
    components = [
        item.model_dump()
        for item in list_current_components(db_path)
    ]
    inventory = [
        item.model_dump()
        for item in list_inventory(db_path)
    ]
    memories = _latest_memory_records(list_memories(db_path))

    sections = [
        "SISTEMA-ALVO: CLINICA MARKETING MESTRE UNIVERSAL / evolução planejada KENZO OS.",
        "LIMITE DE EVIDÊNCIA: o banco contém somente registros cadastrados no KENZO AI CORE; isso não comprova acesso ao MUSE ativo.",
        "Use os rótulos CONFIRMADO, INFERIDO, NÃO RECUPERADO ou NÃO VERIFICADO conforme o registro. Nunca transforme inferência em confirmação.",
    ]

    selected_components = _rank(components, terms, 6)
    sections.append("MAPA MESTRE — componentes registrados:")
    if selected_components:
        for record in selected_components:
            status = str(record.get("evidence_status", "not_recovered")).upper()
            sections.append(
                f"- [{status}] {record.get('name')} ({record.get('component_id')}); "
                f"fonte: {record.get('evidence_source') or 'não informada'}; "
                f"descrição: {record.get('description', '')}"
            )
    else:
        sections.append("- Nenhum componente cadastrado; estrutura real não recuperada.")

    selected_inventory = _rank(inventory, terms, 5)
    sections.append("INVENTÁRIO FUNCIONAL — capacidades cadastradas:")
    if selected_inventory:
        for record in selected_inventory:
            status = "VERIFICADO" if record.get("verified") else "NÃO VERIFICADO"
            sections.append(
                f"- [{status}] {record.get('name')} ({record.get('id')}); "
                f"descrição: {record.get('description', '')}"
            )
    else:
        sections.append("- Inventário sem registros; não afirmar que a automação está vazia.")

    selected_memories = _rank(memories, terms, 6)
    sections.append("CASTELO DE MEMÓRIA — última versão acessível de cada memória:")
    if selected_memories:
        for record in selected_memories:
            status = str(record.get("status", "unverified")).upper()
            sections.append(
                f"- [{status}] {record.get('memory_id')} v{record.get('version')}; "
                f"domínio: {record.get('domain')}; fonte: {record.get('source')}; "
                f"conteúdo: {record.get('content', '')}"
            )
    else:
        sections.append("- Nenhuma memória elegível para consulta foi encontrada.")

    if user_context.strip():
        sections.append(
            "CONTEXTO ADICIONAL INFORMADO NESTA SOLICITAÇÃO — não verificado independentemente: "
            + user_context.strip()[:2_000]
        )

    result = "\n".join(sections)
    return result[:MAX_CONTEXT_CHARS]
