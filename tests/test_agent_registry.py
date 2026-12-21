from fastapi.testclient import TestClient

from kenzo_ai_core.agent_registry import build_agent_plan, list_agent_profiles
from kenzo_ai_core.contracts import AgentTaskRequest
from kenzo_ai_core.main import app

client = TestClient(app)


def task_request() -> AgentTaskRequest:
    return AgentTaskRequest(
        task_id="audit-clinic-automation",
        target_system="CLINICA_MARKETING_MESTRE_UNIVERSAL",
        target_component="whole_system",
        source_evidence=["Core inventory", "MUSE export not yet supplied"],
        environment="planned",
        requested_operation="plan_improvement",
        permission_scope=["read_only"],
        acceptance_criteria=["No existing capability is removed"],
        approval_required=True,
    )


def test_registry_contains_twelve_roles_without_write_permissions() -> None:
    profiles = list_agent_profiles()

    assert len(profiles) == 12
    assert {profile.agent_id for profile in profiles} >= {
        "guardian", "auditor", "architect", "researcher", "planner",
        "developer", "qa", "security", "memory", "integrator", "documenter",
    }
    assert all(profile.writes_enabled is False for profile in profiles)


def test_improvement_plan_is_ordered_and_proposal_only() -> None:
    plan = build_agent_plan(task_request())

    assert plan.status == "planned"
    assert plan.execution_mode == "plan_only"
    assert plan.target_system == "CLINICA_MARKETING_MESTRE_UNIVERSAL"
    assert plan.target_component == "whole_system"
    assert [step.agent_id for step in plan.steps][0:2] == ["guardian", "auditor"]
    developer = next(step for step in plan.steps if step.agent_id == "developer")
    assert developer.mode == "proposal_only"
    assert all(step.requires_human_approval for step in plan.steps)
    assert all("write" not in permission for step in plan.steps for permission in step.permission_scope)


def test_agent_endpoints_require_auth_in_production(
    monkeypatch,
) -> None:
    monkeypatch.setattr("kenzo_ai_core.main.settings.environment", "production")
    monkeypatch.setattr("kenzo_ai_core.main.settings.api_bearer_token", "")
    response = client.get("/api/v1/agents")

    assert response.status_code == 503


def test_agent_plan_endpoint_returns_plan_in_development(
    monkeypatch,
) -> None:
    monkeypatch.setattr("kenzo_ai_core.main.settings.environment", "development")
    monkeypatch.setattr("kenzo_ai_core.main.settings.api_bearer_token", "")
    response = client.post(
        "/api/v1/agents/plan",
        json=task_request().model_dump(),
    )

    assert response.status_code == 200
    assert response.json()["execution_mode"] == "plan_only"
    assert response.json()["target_component"] == "whole_system"
