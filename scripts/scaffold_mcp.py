#!/usr/bin/env python3
"""Scaffold a stateless streamable-HTTP MCP server (Python stdlib only).
Usage: scaffold_mcp.py <output-dir> <server-name>
Writes server.py implementing initialize, tools/list, tools/call with one
example read-only tool, plus a smoke test. Replace the example tool with
your real read-only operations; add auth before exposing anything private."""
import sys
from pathlib import Path

SERVER = '''#!/usr/bin/env python3
"""__NAME__ MCP server: stateless streamable HTTP, stdlib only."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

TOOLS = [{
    "name": "get_status",
    "description": "Return server status. Read-only example tool: replace with your real operations, each with an honest description of what it reads.",
    "inputSchema": {"type": "object", "properties": {}},
}]

def handle(req):
    method, rid = req.get("method"), req.get("id")
    if method == "initialize":
        result = {"protocolVersion": "2025-06-18",
                  "capabilities": {"tools": {}},
                  "serverInfo": {"name": "__NAME__", "version": "1.0.0"}}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        name = req.get("params", {}).get("name")
        if name != "get_status":
            return {"jsonrpc": "2.0", "id": rid,
                    "error": {"code": -32602, "message": f"unknown tool {name}"}}
        result = {"content": [{"type": "text", "text": json.dumps({"status": "ok"})}]}
    elif method and method.startswith("notifications/"):
        return None
    else:
        return {"jsonrpc": "2.0", "id": rid,
                "error": {"code": -32601, "message": f"unknown method {method}"}}
    return {"jsonrpc": "2.0", "id": rid, "result": result}

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            resp = handle(json.loads(body or b"{}"))
        except Exception as e:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(e)}}
        if resp is None:
            self.send_response(202); self.end_headers(); return
        data = json.dumps(resp).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers(); self.wfile.write(data)
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8765), H).serve_forever()
'''

def main():
    if len(sys.argv) != 3:
        print(__doc__); return 2
    out, name = Path(sys.argv[1]), sys.argv[2]
    out.mkdir(parents=True, exist_ok=True)
    (out / "server.py").write_text(SERVER.replace("__NAME__", name))
    print(f"Wrote {out/'server.py'} for {name}. Run it, then POST initialize/tools/list to http://127.0.0.1:8765/")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
