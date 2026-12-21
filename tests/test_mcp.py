"""MCP endpoint tests: integrated mode, auth, and production lock-down."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import kenzo_ai_core.main as main_module
from kenzo_ai_core.main import app
from kenzo_ai_core.mcp_server import handle_rpc, local_call_tool

TOKEN = "test-token-local"
AUTH = {"Authorization": f"Bearer {TOKEN}"}


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setattr(main_module, "DB_PATH", tmp_path / "mcp.db")
    monkeypatch.setattr(main_module.settings, "environment", "development")
    monkeypatch.setattr(main_module.settings, "api_bearer_token", "")
    monkeypatch.setattr(main_module.settings, "mcp_bearer_token", TOKEN)
    monkeypatch.setattr(main_module.settings, "mcp_allow_anonymous_local", False)
    return TestClient(app)


def rpc(client: TestClient, payload: dict, headers: dict | None = None):
    return client.post("/mcp", json=payload, headers=headers if headers is not None else AUTH)


def test_mcp_initialize_and_tools_list(client: TestClient) -> None:
    init = rpc(client, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert init.status_code == 200
    assert init.json()["result"]["serverInfo"]["name"] == "KENZO AI CORE"

    tools = rpc(client, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    names = [tool["name"] for tool in tools.json()["result"]["tools"]]
    assert names == [
        "kenzo_health",
        "kenzo_list_inventory",
        "kenzo_list_automation_map",
        "kenzo_list_memories",
        "kenzo_run_audit",
    ]


def test_mcp_health_and_audit_tools(client: TestClient) -> None:
    health = rpc(
        client,
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "kenzo_health", "arguments": {}},
        },
    )
    assert health.json()["result"]["structuredContent"]["status"] == "healthy"
    assert health.json()["result"]["isError"] is False

    audit = rpc(
        client,
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "kenzo_run_audit", "arguments": {}},
        },
    )
    structured = audit.json()["result"]["structuredContent"]
    assert structured["status"] == "completed"
    assert structured["preservation_status"] == "no_change_performed"
    # Empty inventory must warn explicitly, never claim the automation was audited.
    assert structured["findings"][0]["code"] == "INVENTORY_EMPTY"


def test_mcp_list_tools_wrap_items(client: TestClient) -> None:
    created = client.post("/api/v1/inventory", json={"id": "m1", "name": "Module 1"})
    assert created.status_code == 201

    listing = rpc(
        client,
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "kenzo_list_inventory", "arguments": {}},
        },
    )
    items = listing.json()["result"]["structuredContent"]["items"]
    assert [item["id"] for item in items] == ["m1"]


def test_mcp_rejects_wrong_token_and_unknown_tool(client: TestClient) -> None:
    denied = rpc(
        client,
        {"jsonrpc": "2.0", "id": 6, "method": "tools/list"},
        headers={"Authorization": "Bearer wrong"},
    )
    assert denied.status_code == 401

    unknown = rpc(
        client,
        {
            "jsonrpc": "2.0",
            "id": 7,
            "method": "tools/call",
            "params": {"name": "kenzo_delete_everything", "arguments": {}},
        },
    )
    assert unknown.json()["result"]["isError"] is True


def test_mcp_notification_returns_202(client: TestClient) -> None:
    response = rpc(client, {"jsonrpc": "2.0", "method": "notifications/initialized"})
    assert response.status_code == 202


def test_mcp_without_token_is_closed(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main_module.settings, "mcp_bearer_token", "")
    response = rpc(client, {"jsonrpc": "2.0", "id": 8, "method": "tools/list"}, headers={})
    assert response.status_code == 503


def test_api_requires_token_when_configured(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(main_module.settings, "api_bearer_token", TOKEN)
    assert client.get("/api/v1/inventory").status_code == 401
    assert client.get("/api/v1/inventory", headers=AUTH).status_code == 200
    # Health stays public for deployment probes.
    assert client.get("/health").status_code == 200


def test_production_without_token_closes_api(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(main_module.settings, "environment", "production")
    monkeypatch.setattr(main_module.settings, "api_bearer_token", "")
    assert client.post("/api/v1/inventory", json={"id": "x", "name": "X"}).status_code == 503
    assert client.get("/api/v1/memories").status_code == 503
    assert client.get("/health").status_code == 200


def test_handle_rpc_rejects_unexpected_arguments(tmp_path: Path) -> None:
    response = handle_rpc(
        {
            "jsonrpc": "2.0",
            "id": 9,
            "method": "tools/call",
            "params": {"name": "kenzo_health", "arguments": {"write": True}},
        },
        lambda name, args: local_call_tool(name, args, tmp_path / "args.db"),
    )
    assert response is not None
    assert response["result"]["isError"] is True


def test_mcp_lists_automation_map_readonly_tool(client: TestClient) -> None:
    tools = rpc(client, {"jsonrpc": "2.0", "id": 10, "method": "tools/list"})
    names = [tool["name"] for tool in tools.json()["result"]["tools"]]
    assert "kenzo_list_automation_map" in names

    result = rpc(
        client,
        {
            "jsonrpc": "2.0",
            "id": 11,
            "method": "tools/call",
            "params": {"name": "kenzo_list_automation_map", "arguments": {}},
        },
    )
    assert result.json()["result"]["isError"] is False
    assert result.json()["result"]["structuredContent"]["items"] == []
