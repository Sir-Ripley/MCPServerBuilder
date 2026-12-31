#!/usr/bin/env python3
"""Smoke test: scaffold generates a server that answers initialize."""
import json, pathlib, subprocess, sys, tempfile, time, urllib.request
script = pathlib.Path(__file__).parent.parent / "scripts" / "scaffold_mcp.py"
with tempfile.TemporaryDirectory() as d:
    subprocess.run([sys.executable, str(script), d, "test-server"], check=True, capture_output=True)
    proc = subprocess.Popen([sys.executable, str(pathlib.Path(d)/"server.py")])
    try:
        time.sleep(1)
        body = json.dumps({"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}).encode()
        req = urllib.request.Request("http://127.0.0.1:8765/", data=body, headers={"Content-Type":"application/json"})
        resp = json.load(urllib.request.urlopen(req, timeout=5))
        assert resp["result"]["serverInfo"]["name"] == "test-server"
    finally:
        proc.terminate()
print("PASS mcp-server-builder")
