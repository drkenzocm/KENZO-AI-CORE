"""HTTP application entry point."""

import sqlite3
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response

from kenzo_ai_core import __version__
from kenzo_ai_core.agent_registry import build_agent_plan, list_agent_profiles
from kenzo_ai_core.assistant_context import build_assistant_context
from kenzo_ai_core.automation_map import (
    list_component_history,
    list_current_components,
    save_component,
)
from kenzo_ai_core.config import settings
from kenzo_ai_core.contracts import (
    AgentPlan,
    AgentProfile,
    AgentTaskRequest,
    AssistantRequest,
    AssistantResponse,
    AuditReport,
    AutomationComponent,
    AutomationComponentInput,
    InventoryItem,
    MemoryRecord,
    MemoryRecordInput,
)
from kenzo_ai_core.llm import LLMNotConfigured, LLMProviderError, generate_completion
from kenzo_ai_core.mcp_server import bearer_authorized, handle_rpc, local_call_tool
from kenzo_ai_core.memory import list_memories, save_memory
from kenzo_ai_core.orchestrator import Orchestrator
from kenzo_ai_core.storage import list_inventory, save_inventory_item

app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description="Núcleo modular de inteligência artificial do ecossistema KENZO OS.",
)

# Local persistent store; override with KENZO_DB_PATH (mounted volume in deploy).
DB_PATH = Path(settings.db_path)


def _is_production() -> bool:
    return settings.environment.strip().lower() in {"production", "prod"}


def require_api_auth(request: Request) -> None:
    """Protect /api/v1/*: token when configured; closed in production without one."""
    token = settings.api_bearer_token
    if token:
        if not bearer_authorized(request.headers.get("authorization", ""), token):
            raise HTTPException(status_code=401, detail="unauthorized")
        return
    if _is_production():
        raise HTTPException(
            status_code=503,
            detail="API token not configured; set KENZO_API_BEARER_TOKEN in the secret store.",
        )
    # Local development without a token stays open, as before.


STATIC_DIR = Path(__file__).parent / "static"


@app.get("/", tags=["system"], include_in_schema=False)
def root(request: Request) -> Response:
    """Browsers get the PWA; API clients keep the JSON identity."""
    if "text/html" in request.headers.get("accept", ""):
        return FileResponse(STATIC_DIR / "index.html", media_type="text/html")
    return JSONResponse(
        {
            "name": settings.app_name,
            "version": __version__,
            "environment": settings.environment,
            "status": "running",
            "app": "/app",
        }
    )


@app.get("/app", tags=["app"], include_in_schema=False)
def pwa_index() -> FileResponse:
    """Serve the installable PWA shell (computer and smartphone)."""
    return FileResponse(STATIC_DIR / "index.html", media_type="text/html")


@app.get("/manifest.webmanifest", tags=["app"], include_in_schema=False)
def pwa_manifest() -> FileResponse:
    return FileResponse(
        STATIC_DIR / "manifest.webmanifest", media_type="application/manifest+json"
    )


@app.get("/sw.js", tags=["app"], include_in_schema=False)
def pwa_service_worker() -> FileResponse:
    """Service worker at root scope; it never caches API/MCP responses."""
    return FileResponse(
        STATIC_DIR / "sw.js",
        media_type="application/javascript",
        headers={"Service-Worker-Allowed": "/"},
    )


@app.get("/app/{asset}", tags=["app"], include_in_schema=False)
def pwa_asset(asset: str) -> FileResponse:
    """Serve only the known PWA assets (no path traversal, no directory listing)."""
    allowed = {
        "app.css": "text/css",
        "app.js": "application/javascript",
        "icon.svg": "image/svg+xml",
    }
    if asset not in allowed:
        raise HTTPException(status_code=404, detail="asset not found")
    return FileResponse(STATIC_DIR / asset, media_type=allowed[asset])


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    """Liveness check for deployment and monitoring."""
    return {"status": "healthy"}


@app.get(
    "/api/v1/agents",
    response_model=list[AgentProfile],
    tags=["agents"],
    dependencies=[Depends(require_api_auth)],
)
def get_agent_profiles() -> list[AgentProfile]:
    """List the 12 specialized role profiles and their restricted permissions."""
    return list_agent_profiles()


@app.post(
    "/api/v1/agents/plan",
    response_model=AgentPlan,
    tags=["agents"],
    dependencies=[Depends(require_api_auth)],
)
def create_agent_plan(task: AgentTaskRequest) -> AgentPlan:
    """Build a read-only multi-agent plan; this endpoint does not execute agents."""
    return build_agent_plan(task)


@app.post(
    "/api/v1/assistant/consult",
    response_model=AssistantResponse,
    tags=["assistant"],
    dependencies=[Depends(require_api_auth)],
)
def consult_assistant(request: AssistantRequest) -> AssistantResponse:
    """Consult the configured model; this endpoint cannot modify the automation."""
    try:
        context = build_assistant_context(request.prompt, request.context, DB_PATH)
        answer, model = generate_completion(request.prompt, context)
    except LLMNotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except LLMProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return AssistantResponse(provider=settings.llm_provider, model=model, answer=answer)


@app.post(
    "/api/v1/inventory",
    response_model=InventoryItem,
    status_code=201,
    tags=["inventory"],
    dependencies=[Depends(require_api_auth)],
)
def create_inventory_item(item: InventoryItem) -> InventoryItem:
    """Register a capability without overwriting an existing inventory record."""
    try:
        save_inventory_item(item, DB_PATH)
    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=409,
            detail="This inventory ID already exists. Existing capability was not changed.",
        ) from exc
    return item


@app.get(
    "/api/v1/inventory",
    response_model=list[InventoryItem],
    tags=["inventory"],
    dependencies=[Depends(require_api_auth)],
)
def get_inventory() -> list[InventoryItem]:
    """Return the persisted functional inventory."""
    return list_inventory(DB_PATH)


@app.post(
    "/api/v1/automation/components",
    response_model=AutomationComponent,
    status_code=201,
    tags=["automation-map"],
    dependencies=[Depends(require_api_auth)],
)
def create_automation_component(
    component: AutomationComponentInput,
) -> AutomationComponent:
    """Append a versioned component record with its evidence status."""
    return save_component(component, DB_PATH)


@app.get(
    "/api/v1/automation/components",
    response_model=list[AutomationComponent],
    tags=["automation-map"],
    dependencies=[Depends(require_api_auth)],
)
def get_automation_components(
    component_id: str | None = None,
) -> list[AutomationComponent]:
    """List current components, or full version history for one component."""
    if component_id:
        return list_component_history(component_id, DB_PATH)
    return list_current_components(DB_PATH)


@app.post(
    "/api/v1/audit",
    response_model=AuditReport,
    tags=["agents"],
    dependencies=[Depends(require_api_auth)],
)
def run_audit() -> AuditReport:
    """Run the Guardian and Auditor against the saved inventory; performs no edits."""
    return Orchestrator().run_inventory_audit(list_inventory(DB_PATH))


@app.post(
    "/api/v1/memories",
    response_model=MemoryRecord,
    status_code=201,
    tags=["memory"],
    dependencies=[Depends(require_api_auth)],
)
def create_memory(record: MemoryRecordInput) -> MemoryRecord:
    """Append a versioned record to the Memory Palace."""
    return save_memory(record, DB_PATH)


@app.get(
    "/api/v1/memories",
    response_model=list[MemoryRecord],
    tags=["memory"],
    dependencies=[Depends(require_api_auth)],
)
def get_memories(memory_id: str | None = None) -> list[MemoryRecord]:
    """List memory history; optionally filter by stable memory ID."""
    return list_memories(DB_PATH, memory_id)


@app.get("/mcp", tags=["mcp"], include_in_schema=False)
def mcp_get() -> JSONResponse:
    """Streamable HTTP without server-initiated SSE: GET is not supported."""
    return JSONResponse(status_code=405, content={"error": "method not allowed; use POST /mcp"})


@app.post("/mcp", tags=["mcp"], include_in_schema=False)
async def mcp_endpoint(request: Request) -> Response:
    """MCP Streamable HTTP endpoint exposing only read/audit tools."""
    token = settings.mcp_bearer_token or settings.api_bearer_token
    client_host = request.client.host if request.client else ""
    anonymous_local = (
        settings.mcp_allow_anonymous_local
        and not _is_production()
        and client_host in {"127.0.0.1", "::1", "testclient"}
    )
    if not anonymous_local:
        if not token:
            return JSONResponse(
                status_code=503,
                content={
                    "error": "MCP token not configured; "
                    "set KENZO_MCP_BEARER_TOKEN in the secret store."
                },
            )
        if not bearer_authorized(request.headers.get("authorization", ""), token):
            return JSONResponse(status_code=401, content={"error": "unauthorized"})
    try:
        msg: Any = await request.json()
    except ValueError:
        return JSONResponse(
            status_code=400,
            content={
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": "parse error"},
            },
        )
    if not isinstance(msg, dict):
        return JSONResponse(
            status_code=400,
            content={
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "invalid request"},
            },
        )
    response = handle_rpc(msg, lambda name, args: local_call_tool(name, args, DB_PATH))
    if response is None:  # notification
        return Response(status_code=202)
    return JSONResponse(content=response)
