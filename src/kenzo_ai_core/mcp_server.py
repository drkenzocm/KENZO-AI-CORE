"""KENZO AI CORE — MCP Streamable HTTP layer (read/audit only).

Standalone overlay: proxies a small allowlist of read/audit operations to the
existing KENZO AI CORE REST API. No write tools are exposed.
Auth: Bearer token from env KENZO_MCP_BEARER_TOKEN (required unless
KENZO_MCP_ALLOW_ANONYMOUS_LOCAL=1 for localhost development).
"""
import hmac, json, os, urllib.request, urllib.error, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = os.environ.get("KENZO_CORE_UPSTREAM", "http://127.0.0.1:8000").rstrip("/")
TOKEN = os.environ.get("KENZO_MCP_BEARER_TOKEN", "")
ALLOW_ANON = os.environ.get("KENZO_MCP_ALLOW_ANONYMOUS_LOCAL") == "1"

TOOLS = [
 {"name":"kenzo_health","description":"Health check do KENZO AI CORE (leitura).","inputSchema":{"type":"object","properties":{},"additionalProperties":False}},
 {"name":"kenzo_list_inventory","description":"Lista inventário persistido (leitura).","inputSchema":{"type":"object","properties":{},"additionalProperties":False}},
 {"name":"kenzo_list_memories","description":"Lista memórias, filtro opcional memory_id (leitura).","inputSchema":{"type":"object","properties":{"memory_id":{"type":"string"}},"additionalProperties":False}},
 {"name":"kenzo_run_audit","description":"Executa auditoria determinística sobre inventário cadastrado; não altera automação.","inputSchema":{"type":"object","properties":{},"additionalProperties":False}},
]

def upstream(method, path):
    req = urllib.request.Request(UPSTREAM + path, method=method, data=b"" if method=="POST" else None,
                                 headers={"Accept":"application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode() or "null")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"upstream HTTP {e.code}") from e
    except Exception as e:
        raise RuntimeError(f"upstream indisponível: {type(e).__name__}") from e

def call_tool(name, args):
    args = args or {}
    if name == "kenzo_health": return upstream("GET", "/health")
    if name == "kenzo_list_inventory": return upstream("GET", "/api/v1/inventory")
    if name == "kenzo_list_memories":
        mid = args.get("memory_id")
        return upstream("GET", "/api/v1/memories" + (f"?memory_id={urllib.parse.quote(mid)}" if mid else ""))
    if name == "kenzo_run_audit": return upstream("POST", "/api/v1/audit")
    raise ValueError(f"ferramenta desconhecida: {name}")

def handle_rpc(msg):
    method, mid, params = msg.get("method"), msg.get("id"), msg.get("params") or {}
    if method == "initialize":
        return {"jsonrpc":"2.0","id":mid,"result":{"protocolVersion":params.get("protocolVersion","2025-03-26"),
          "capabilities":{"tools":{}},"serverInfo":{"name":"KENZO AI CORE","version":"0.1.0-mcp-readonly"}}}
    if method == "ping": return {"jsonrpc":"2.0","id":mid,"result":{}}
    if method == "tools/list": return {"jsonrpc":"2.0","id":mid,"result":{"tools":TOOLS}}
    if method == "tools/call":
        try:
            data = call_tool(params.get("name"), params.get("arguments"))
            return {"jsonrpc":"2.0","id":mid,"result":{"content":[{"type":"text","text":json.dumps(data,ensure_ascii=False)}],"structuredContent":data if isinstance(data,(dict,list)) else {"value":data},"isError":False}}
        except Exception as e:
            return {"jsonrpc":"2.0","id":mid,"result":{"content":[{"type":"text","text":str(e)}],"isError":True}}
    if mid is None: return None  # notification
    return {"jsonrpc":"2.0","id":mid,"error":{"code":-32601,"message":f"método não suportado: {method}"}}

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def _authorized(self):
        if ALLOW_ANON and self.client_address[0] in ("127.0.0.1","::1"): return True
        if not TOKEN: return False
        auth = self.headers.get("Authorization","")
        return auth.startswith("Bearer ") and hmac.compare_digest(auth[7:], TOKEN)
    def do_GET(self):
        if self.path == "/health": return self._send(200, {"status":"healthy","mcp":"/mcp","readonly":True})
        return self._send(404, {"error":"not found"})
    def do_POST(self):
        if self.path != "/mcp": return self._send(404, {"error":"not found"})
        if not self._authorized(): return self._send(401, {"error":"unauthorized"})
        try: msg = json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or b"{}")
        except Exception: return self._send(400, {"jsonrpc":"2.0","id":None,"error":{"code":-32700,"message":"parse error"}})
        resp = handle_rpc(msg)
        if resp is None:
            self.send_response(202); self.send_header("Content-Length","0"); self.end_headers(); return
        return self._send(200, resp)
    def log_message(self, *a): pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT","8010"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
