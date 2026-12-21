"""KENZO AI CORE — MCP Streamable HTTP layer (read/audit only).

The integrated FastAPI endpoint and standalone proxy expose the same
read-only tool allowlist. No MCP tool can write to the automation.
"""

import hmac
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

ToolExecutor = Callable[[str, dict[str, Any]], Any]

TOOLS: list[dict[str, Any]] = [
    {
        "name": "kenzo_health",
        "description": "Health check do KENZO AI CORE (leitura).",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "kenzo_list_inventory",
        "description": "Lista inventário persistido (leitura).",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "kenzo_list_automation_map",
        "description": (
            "Lista os componentes conhecidos da automação, com status de evidência "
            "confirmado, inferido ou não recuperado (leitura)."
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "kenzo_list_memories",
        "description": "Lista memórias, filtro opcional memory_id (leitura).",
        "inputSchema": {
            "type": "object",
            "properties": {"memory_id": {"type": "string"}},
            "additionalProperties": False,
        },
    },
    {
        "name": "kenzo_run_audit",
        "description": (
            "Executa auditoria determinística sobre inventário cadastrado; "
            "não altera a automação."
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
]

_TOOL_NAMES = {tool["name"] for tool in TOOLS}


def _validate_args(name: str, args: dict[str, Any]) -> None:
    if name not in _TOOL_NAMES:
        raise ValueError(f"ferramenta desconhecida: {name}")
    allowed = {"memory_id"} if name == "kenzo_list_memories" else set()
    unexpected = set(args) - allowed
    if unexpected:
        raise ValueError(f"argumentos não suportados para {name}: {sorted(unexpected)}")
    memory_id = args.get("memory_id")
    if memory_id is not None and not isinstance(memory_id, str):
        raise ValueError("memory_id deve ser texto")


def local_call_tool(name: str, args: dict[str, Any], db_path: Path) -> Any:
    """Execute a read/audit tool against the local store (integrated mode)."""
    from kenzo_ai_core import __version__
    from kenzo_ai_core.automation_map import list_current_components
    from kenzo_ai_core.memory import list_memories
    from kenzo_ai_core.orchestrator import Orchestrator
    from kenzo_ai_core.storage import list_inventory

    _validate_args(name, args)
    if name == "kenzo_health":
        return {"status": "healthy", "version": __version__, "readonly": True}
    if name == "kenzo_list_inventory":
        return [item.model_dump() for item in list_inventory(db_path)]
    if name == "kenzo_list_automation_map":
        return [item.model_dump() for item in list_current_components(db_path)]
    if name == "kenzo_list_memories":
        records = list_memories(db_path, args.get("memory_id") or None)
        return [record.model_dump() for record in records]
    report = Orchestrator().run_inventory_audit(list_inventory(db_path))
    return report.model_dump()


def _upstream(method: str, path: str) -> Any:
    base = os.environ.get("KENZO_CORE_UPSTREAM", "http://127.0.0.1:8000").rstrip("/")
    request = urllib.request.Request(
        base + path,
        method=method,
        data=b"" if method == "POST" else None,
        headers={"Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return json.loads(response.read().decode() or "null")
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"upstream HTTP {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"upstream indisponível: {type(exc).__name__}") from exc


def proxy_call_tool(name: str, args: dict[str, Any]) -> Any:
    """Execute a read/audit tool via the REST API (standalone mode)."""
    _validate_args(name, args)
    if name == "kenzo_health":
        return _upstream("GET", "/health")
    if name == "kenzo_list_inventory":
        return _upstream("GET", "/api/v1/inventory")
    if name == "kenzo_list_automation_map":
        return _upstream("GET", "/api/v1/automation/components")
    if name == "kenzo_list_memories":
        memory_id = args.get("memory_id")
        suffix = f"?memory_id={urllib.parse.quote(memory_id)}" if memory_id else ""
        return _upstream("GET", "/api/v1/memories" + suffix)
    return _upstream("POST", "/api/v1/audit")


def handle_rpc(msg: dict[str, Any], executor: ToolExecutor) -> dict[str, Any] | None:
    """Handle one JSON-RPC message; returns None for notifications."""
    method = msg.get("method")
    msg_id = msg.get("id")
    params = msg.get("params") or {}
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": params.get("protocolVersion", "2025-03-26"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "KENZO AI CORE", "version": "0.3.0-automation-map"},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        try:
            data = executor(params.get("name", ""), params.get("arguments") or {})
        except (ValueError, RuntimeError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [{"type": "text", "text": str(exc)}],
                    "isError": True,
                },
            }
        structured = data if isinstance(data, dict) else {"items": data}
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}],
                "structuredContent": structured,
                "isError": False,
            },
        }
    if msg_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"método não suportado: {method}"},
    }


def bearer_authorized(authorization: str, token: str) -> bool:
    """Constant-time Bearer check; empty token never authorizes."""
    if not token:
        return False
    return authorization.startswith("Bearer ") and hmac.compare_digest(
        authorization[len("Bearer ") :], token
    )


class Handler(BaseHTTPRequestHandler):
    """Standalone HTTP handler (proxy mode)."""

    def _send(self, code: int, obj: dict[str, Any]) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _authorized(self) -> bool:
        allow_anon = os.environ.get("KENZO_MCP_ALLOW_ANONYMOUS_LOCAL") == "1"
        if allow_anon and self.client_address[0] in ("127.0.0.1", "::1"):
            return True
        token = os.environ.get("KENZO_MCP_BEARER_TOKEN", "")
        return bearer_authorized(self.headers.get("Authorization", ""), token)

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send(200, {"status": "healthy", "mcp": "/mcp", "readonly": True})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self) -> None:
        if self.path != "/mcp":
            self._send(404, {"error": "not found"})
            return
        if not self._authorized():
            self._send(401, {"error": "unauthorized"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            msg = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            self._send(
                400,
                {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": "parse error"},
                },
            )
            return
        response = handle_rpc(msg, proxy_call_tool)
        if response is None:
            self.send_response(202)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self._send(200, response)

    def log_message(self, format: str, *args: Any) -> None:
        pass


def main() -> None:
    port = int(os.environ.get("PORT", "8010"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
