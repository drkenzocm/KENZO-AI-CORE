from fastapi.testclient import TestClient

from kenzo_ai_core.main import app

client = TestClient(app)


def test_root_serves_pwa_to_browsers_and_json_to_api_clients() -> None:
    html = client.get("/", headers={"Accept": "text/html"})
    assert html.status_code == 200
    assert "KENZO AI CORE" in html.text
    assert 'rel="manifest"' in html.text

    payload = client.get("/").json()
    assert payload["name"] == "KENZO AI CORE"
    assert payload["app"] == "/app"


def test_pwa_shell_manifest_and_service_worker() -> None:
    assert client.get("/app").status_code == 200

    manifest = client.get("/manifest.webmanifest")
    assert manifest.status_code == 200
    data = manifest.json()
    assert data["display"] == "standalone"
    assert data["start_url"] == "/app"
    assert data["icons"]

    sw = client.get("/sw.js")
    assert sw.status_code == 200
    assert "never cache" in sw.text.lower() or "/mcp" in sw.text


def test_pwa_assets_allowlist_blocks_traversal() -> None:
    assert client.get("/app/app.css").status_code == 200
    assert client.get("/app/app.js").status_code == 200
    assert client.get("/app/icon.svg").status_code == 200
    assert client.get("/app/main.py").status_code == 404
    assert client.get("/app/%2e%2e%2fmain.py").status_code in {404, 405}


def test_pwa_js_uses_mcp_readonly_and_session_token() -> None:
    js = client.get("/app/app.js").text
    assert 'fetch("/mcp"' in js
    assert "sessionStorage" in js
    assert "localStorage" not in js
    assert 'fetch("/api/v1/assistant/consult"' in js
    assert "kenzo_api_token" in js
    assert 'fetch("/api/v1/agents"' in js
    assert 'fetch("/api/v1/agents/plan"' in js
