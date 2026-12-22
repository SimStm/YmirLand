---
type: Concept
title: MCP server
description: One MCP tool per feature over stdio or Streamable HTTP, with optional bearer token, protocol versions, sessions, file confinement and how to test it.
tags: [product, mcp, ai]
---

# MCP server

Code: `ymirland/mcp_server.py` (standard library only). Rule: `knowledge/rules/features-everywhere.md`. User page:
`docs/site/mcp/index.md`; tool list generated into `docs/site/mcp/tools.md`.

## Start

```
ymirland-cli mcp                                   stdio (default)
ymirland-cli mcp --transport http [--host H] [--port 8801] [--token T] [--allow DIR ...]
```

`<SLUG>_MCP_TOKEN` replaces `--token` (keeps it out of process lists). A host other than 127.0.0.1 / localhost / ::1
requires a token; there is no TLS, so anything beyond the local machine goes behind a proxy.

## Protocol

- JSON-RPC 2.0. Methods: `initialize` and notifications (legacy era), `server/discover`, `ping`, `tools/list`,
  `tools/call`. Anything else is "method not found".
- Versions: the modern stateless era (`2026-07-28`: `_meta["io.modelcontextprotocol/protocolVersion"]` on every
  request, `server/discover`, `resultType`) and the legacy `initialize` handshake (`2025-11-25`, `2025-06-18`,
  `2025-03-26`, `2024-11-05`; the client's version when known, else the newest).
- Tools: one per feature, `name` = feature name, `title`, `description` (summary + side effect), `inputSchema`
  (the feature's schema without the `x-pt` extensions), `annotations` (`readOnlyHint`, `destructiveHint`).
  Results: `structuredContent` + a text copy; a feature error is a tool result with `isError: true`, not a protocol
  error.
- HTTP (Streamable HTTP, JSON answers only, no SSE): `POST /mcp`; 202 for notifications; `Mcp-Session-Id` issued on
  `initialize` and honoured after; unknown or missing sessions are served statelessly; `DELETE /mcp` ends a session;
  `GET` → 405. Checks: non-local `Origin` 403, non-local `Host` (when bound locally) 403, bearer token 401 with
  `WWW-Authenticate`, body over `MAX_BODY` 413. Any refusal closes the connection.

## Confinement

The MCP context is `Context(caller="mcp", unrestricted=False)`: every path argument must resolve inside the app
folder or an `--allow` folder (else 403), and `set_home`, `link_app`, `unlink_app` refuse the caller. `call_app` is
allowed: the other app applies its own rules.

## Tests

`tests/test_mcp.py`: both protocol eras, tools/list against the registry, calls and errors, stdio framing, HTTP with
and without a token, Origin / Host refusals, sessions. Try it by hand with any MCP client, or:

```
echo {"jsonrpc":"2.0","id":1,"method":"tools/list","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28"}}} | ymirland-cli mcp
```
