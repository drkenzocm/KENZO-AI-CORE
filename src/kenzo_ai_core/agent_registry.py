"""Read-only role registry and deterministic multi-agent task planner."""

from kenzo_ai_core.contracts import (
    AgentPlan,
    AgentPlanStep,
    AgentProfile,
    AgentTaskRequest,
)

AGENT_PROFILES = [
    AgentProfile(
        agent_id="guardian",
        name="Guardião de Funcionalidades",
        responsibility="Verificar integridade do inventário e proteger capacidades existentes.",
        allowed_operations=["inspect_inventory", "validate_integrity"],
        permission_scope=["read_inventory", "read_automation_map"],
    ),
    AgentProfile(
        agent_id="auditor",
        name="Auditor",
        responsibility="Identificar lacunas, riscos, dependências e critérios de aceitação.",
        allowed_operations=["audit", "analyze_gaps"],
        permission_scope=["read_inventory", "read_automation_map", "read_audit_history"],
    ),
    AgentProfile(
        agent_id="architect",
        name="Arquiteto",
        responsibility="Avaliar arquitetura, compatibilidade e impactos de mudanças propostas.",
        allowed_operations=["analyze_architecture", "design_options"],
        permission_scope=["read_architecture", "read_automation_map"],
    ),
    AgentProfile(
        agent_id="researcher",
        name="Pesquisador",
        responsibility="Pesquisar evidências e documentação relevante, sem elevar inferências a fatos.",
        allowed_operations=["research", "verify_sources"],
        permission_scope=["read_provided_sources", "read_public_sources"],
    ),
    AgentProfile(
        agent_id="priority_strategist",
        name="Estrategista de Prioridades",
        responsibility="Priorizar oportunidades por impacto, risco, esforço e dependências.",
        allowed_operations=["prioritize", "score_opportunities"],
        permission_scope=["read_proposals", "read_audit_history"],
    ),
    AgentProfile(
        agent_id="planner",
        name="Planejador",
        responsibility="Transformar melhorias aprováveis em etapas e critérios verificáveis.",
        allowed_operations=["plan", "define_acceptance_criteria"],
        permission_scope=["read_task_context", "read_acceptance_criteria"],
    ),
    AgentProfile(
        agent_id="developer",
        name="Desenvolvedor",
        responsibility="Preparar propostas técnicas e alterações isoladas para revisão.",
        allowed_operations=["prepare_patch_proposal", "explain_implementation"],
        permission_scope=["read_source_code", "prepare_proposal"],
    ),
    AgentProfile(
        agent_id="qa",
        name="QA e Testes",
        responsibility="Definir e avaliar testes, regressão e validação contra a linha de base.",
        allowed_operations=["design_tests", "validate_results"],
        permission_scope=["read_source_code", "read_test_results"],
    ),
    AgentProfile(
        agent_id="security",
        name="Segurança",
        responsibility="Analisar privacidade, autenticação, permissões e riscos de integração.",
        allowed_operations=["security_review", "privacy_review"],
        permission_scope=["read_security_configuration", "read_integration_metadata"],
    ),
    AgentProfile(
        agent_id="memory",
        name="Agente de Memória",
        responsibility="Recuperar memórias elegíveis e apontar proveniência, versão e escopo.",
        allowed_operations=["retrieve_memory", "check_provenance"],
        permission_scope=["read_eligible_memories"],
    ),
    AgentProfile(
        agent_id="integrator",
        name="Integrador",
        responsibility="Avaliar viabilidade e requisitos de conectores, sem executar conexões.",
        allowed_operations=["assess_integration", "map_dependencies"],
        permission_scope=["read_integration_metadata", "read_public_api_docs"],
    ),
    AgentProfile(
        agent_id="documenter",
        name="Documentador",
        responsibility="Consolidar resultados, decisões, evidências e pendências.",
        allowed_operations=["document", "summarize"],
        permission_scope=["read_task_results", "prepare_documentation"],
    ),
]

_PROFILE_BY_ID = {profile.agent_id: profile for profile in AGENT_PROFILES}

_WORKFLOWS = {
    "audit": ["guardian", "auditor", "security", "memory", "documenter"],
    "analyze": ["researcher", "architect", "security", "documenter"],
    "research": ["researcher", "documenter"],
    "plan_improvement": [
        "guardian",
        "auditor",
        "researcher",
        "priority_strategist",
        "architect",
        "planner",
        "developer",
        "qa",
        "security",
        "memory",
        "documenter",
    ],
    "assess_integration": [
        "architect",
        "researcher",
        "security",
        "integrator",
        "qa",
        "documenter",
    ],
}


def list_agent_profiles() -> list[AgentProfile]:
    """Return role definitions; these profiles are not autonomous workers yet."""
    return list(AGENT_PROFILES)


def build_agent_plan(task: AgentTaskRequest) -> AgentPlan:
    """Create a bounded plan with no write or external-execution permissions."""
    steps = []
    for agent_id in _WORKFLOWS[task.requested_operation]:
        profile = _PROFILE_BY_ID[agent_id]
        mode = "proposal_only" if agent_id == "developer" else "read_only"
        steps.append(
            AgentPlanStep(
                agent_id=agent_id,
                purpose=profile.responsibility,
                permission_scope=profile.permission_scope,
                mode=mode,
                requires_human_approval=True,
            )
        )
    return AgentPlan(
        task_id=task.task_id,
        target_system=task.target_system,
        target_component=task.target_component,
        environment=task.environment,
        steps=steps,
    )
