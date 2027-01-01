---
name: mcp-server-builder
description: Build an MCP server agents actually use well - stateless streamable HTTP, read-only tools, honest provenance, auth gating. Use when exposing your data or tools to Claude Code, Codex, Cursor, or Gemini.
version: 1.0
---

# MCP Server Builder

Most MCP scaffolds stop at hello-world. This builds the shape that
survives real agents: stateless streamable HTTP, a small read-only tool
set with honest descriptions, provenance in every result, and auth
gating before anything private is exposed. From shipping a live MCP
server for research data.

## Build

```bash
python3 scripts/scaffold_mcp.py ./my-server my-server
python3 my-server/server.py
```

The scaffold implements initialize, tools/list, and tools/call with one
example read-only tool, protocol 2025-06-18, stdlib only. Smoke-test
with curl POSTs of initialize and tools/call before wiring any client.

## Design rules agents reward

- **Few, sharp tools.** Five well-described read tools beat fifty vague
  ones. Name tools as verbs, describe what each reads and returns.
- **Read-only by default.** Write tools need explicit user approval
  flows; never let a tool description authorize a destructive call.
- **Provenance in results.** Return source, sample, and validation
  status with the data. Agents repeat what you return; make the honest
  version the easy one to repeat.
- **Stateless transport.** No session affinity; any instance answers
  any request. Keep state in your database, not the connection.
- **Auth before private data.** API-key header check first, OAuth when
  a client requires it. Open beta only for genuinely public data, and
  say so in the server card.
- **Errors as data.** Unknown tool or bad input returns a JSON-RPC
  error the agent can recover from, never a hung connection.

## Connect clients

- Gemini CLI: `gemini mcp add -s user --transport http <name> <url>`
- Antigravity: `mcpServers` entry with `serverUrl` (not httpUrl)
- Claude Code / Codex / Cursor: streamable HTTP URL in MCP config
- Add the API-key header in client config when keys turn on; verify
  keyless requests get 401 and keyed get 200 before announcing.

## Verify like a user

Initialize handshake, tools/list shape, one real call per tool, one bad
call per tool, keyless rejection, and a fresh client session. A server
that only the builder tested is a demo, not a product.

## Platform compatibility

macOS, Windows, and Linux. The bundled script is Python 3 standard
library only - no pip installs. On Windows use `python` or `py -3`
instead of `python3`, and quote paths with spaces.

## Package completeness

Everything this skill needs is bundled in the package: SKILL.md, the
script under `scripts/`, and a smoke test under `tests/` you can run
before first use (`python3 tests/test_smoke.py`). No code is downloaded
from outside the package. If a bundled file is missing, stop and report
the incomplete package instead of fetching a substitute.

## Agent and device compatibility

- **Agents:** plain Markdown instructions + Python scripts, so any agent
  that can read files and run shell commands can use this skill (Muse,
  Muse Code, Gemini CLI, Antigravity, Codex-style agents, or a human in
  a terminal). No vendor-specific tool calls are required.
- **Devices/OS:** Windows, macOS, Linux. Python 3.9+, standard library
  only, no pip installs, no admin rights. Windows: `py -3` or `python`;
  macOS/Linux: `python3`.
- **Ease of use:** run `python3 tests/test_smoke.py` first to confirm the
  package works on your machine, then follow the workflow top to bottom.
  Scripts print plain-language results and use exit codes (0 = ok) so
  agents can branch on them.

## Best practices

Keep tools read-only by default; validate every input; return structured errors agents can act on; version your tool schemas and changelog them.
