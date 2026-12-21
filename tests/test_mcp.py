import json, os, sys, threading, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "kenzo_ai_core"))
os.environ["KENZO_MCP_BEARER_TOKEN"] = "test-token-local"
import mcp_server as m
from http.server import ThreadingHTTPServer

# mock upstream
m.upstream = lambda method, path: {"status":"healthy"} if path=="/health" else []

def rpc(payload, token="test-token-local"):
    req = urllib.request.Request(f"http://127.0.0.1:{port}/mcp", data=json.dumps(payload).encode(),
        headers={"Content-Type":"application/json","Authorization":f"Bearer {token}"}, method="POST")
    with urllib.request.urlopen(req, timeout=5) as r: return json.loads(r.read())

srv = ThreadingHTTPServer(("127.0.0.1",0), m.Handler); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
try:
    assert rpc({"jsonrpc":"2.0","id":1,"method":"initialize","params":{}})["result"]["serverInfo"]["name"]=="KENZO AI CORE"
    tools = rpc({"jsonrpc":"2.0","id":2,"method":"tools/list"})["result"]["tools"]
    assert [t["name"] for t in tools]==["kenzo_health","kenzo_list_inventory","kenzo_list_memories","kenzo_run_audit"]
    out = rpc({"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"kenzo_health","arguments":{}}})
    assert out["result"]["structuredContent"]=={"status":"healthy"}
    try:
        rpc({"jsonrpc":"2.0","id":4,"method":"tools/list"}, token="errado"); raise AssertionError("auth falhou")
    except urllib.error.HTTPError as e: assert e.code==401
    print("OK 4 checks: initialize, tools/list, tools/call health, auth 401")
finally:
    srv.shutdown()
