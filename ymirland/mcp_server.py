"""MCP server: every feature of the app is a tool (``ymirland/features.py``). ``<slug>-cli mcp``.

Standard library only (no ``mcp`` SDK). Contract and setup: ``knowledge/product/mcp.md``.

Transports, chosen when it starts:

- **stdio** (default): one JSON-RPC 2.0 message per line on stdin / stdout (UTF-8); logs go to stderr; the process ends
  when stdin closes. For agents that start the server themselves (Claude Code, Codex, Cursor...).
- **HTTP** (``--transport http``): Streamable HTTP, ``POST /mcp`` with one message or a batch, answered with
  ``application/json`` (no server-sent events: every request is answered at once). Listens on 127.0.0.1 unless
  ``--host`` says otherwise; ``Origin`` headers from other sites are refused. **Authorization** is optional: with
  ``--token`` (or ``<SLUG>_MCP_TOKEN``) every request needs ``Authorization: Bearer <token>``; listening on another
  address than 127.0.0.1 requires a token.

Protocol: the Model Context Protocol, revision 2026-07-28 (requests carry
``_meta["io.modelcontextprotocol/protocolVersion"]``; ``server/discover``), and the older revisions that open with
``initialize`` (2025-11-25, 2025-06-18, 2025-03-26, 2024-11-05), the same way AskrGarden's server does. Only tools are
offered (no resources or prompts).

Files: tools read and write inside the app folder and the ``--allow`` folders only.
"""
from __future__ import annotations

import contextlib
import hmac
import json
import os
import secrets
import sys
import threading
import traceback
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from . import APP_NAME, APP_SLUG, PROJECT_EXT, __version__, api  # noqa: F401 - api registers the features
from .features import FEATURES, Context, FeatureError, run
from .home import Home
from .tasks import Task, follow

MODERN_VERSION = "2026-07-28"
LEGACY_VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
SUPPORTED_VERSIONS = (MODERN_VERSION, *LEGACY_VERSIONS)
KEY_VERSION = "io.modelcontextprotocol/protocolVersion"
KEY_SERVER_INFO = "io.modelcontextprotocol/serverInfo"
SERVER_INFO = {"name": APP_SLUG, "title": APP_NAME, "version": __version__}
ERR_PARSE, ERR_REQUEST, ERR_METHOD, ERR_PARAMS, ERR_INTERNAL = -32700, -32600, -32601, -32602, -32603
ERR_UNSUPPORTED_VERSION = -32022
CAPABILITIES = {"tools": {"listChanged": False}}
TOKEN_ENV = f"{APP_SLUG.upper()}_MCP_TOKEN"
MAX_BODY = 32 * 1024 * 1024
DEFAULT_PORT = 8801  # HTTP transport; the page server uses server.DEFAULT_PORT (8800). A new app picks its own pair.
LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1", "[::1]"}

INSTRUCTIONS = f"""\
{APP_NAME} (SIMSDEV Forge). Files live in the app folder (see app_info): projects/<name>/<name>{PROJECT_EXT} is a
project's JSON document, with assets/ and exports/ beside it; samples/ holds examples.
Typical flow: app_info -> list_projects -> new_project (or read_project) -> add_item / update_item / import_asset ->
validate_project -> export_project. Paths are relative to the app folder unless absolute (and inside an allowed
folder). list_apps and call_app reach the other Forge apps installed on this computer.
"""


class RpcError(Exception):
    def __init__(self, code: int, message: str, data: Any = None):
        super().__init__(message)
        self.code, self.message, self.data = code, message, data


def _log(msg: str) -> None:
    print(f"[{APP_SLUG} mcp] {msg}", file=sys.stderr, flush=True)


class Server:
    """One MCP conversation: messages in, answers out. Holds no state but the negotiated legacy version."""

    def __init__(self, ctx: Context, legacy_version: str | None = None, notify=None):
        self.ctx = ctx
        self.notify = notify  # sends a message nobody asked for: only stdio can
        self.legacy_version = legacy_version  # set by ``initialize``: the client is served the legacy way

    def handle(self, msg: Any) -> Any:
        if isinstance(msg, list):  # a batch (2025-03-26 clients)
            out = [r for r in (self.handle(m) for m in msg) if r is not None]
            return out or None
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
            return self._error(None, ERR_REQUEST, "not a JSON-RPC 2.0 message")
        method, rid = msg.get("method"), msg.get("id")
        if method is None or "id" not in msg:  # a response, or a notification: never answered
            return None
        if isinstance(rid, bool) or not isinstance(rid, (str, int)):
            return self._error(None, ERR_REQUEST, "id must be a string or an integer")
        params = msg.get("params")
        params = {} if params is None else params
        if not isinstance(params, dict):
            return self._error(rid, ERR_PARAMS, "params must be an object")
        try:
            return self._dispatch(rid, method, params)
        except RpcError as e:
            return self._error(rid, e.code, e.message, e.data)
        except Exception as e:  # noqa: BLE001 - never let one request kill the server
            _log("internal error:\n" + traceback.format_exc())
            return self._error(rid, ERR_INTERNAL, f"internal error: {e}")

    @staticmethod
    def _error(rid: Any, code: int, message: str, data: Any = None) -> dict:
        err: dict = {"code": code, "message": message}
        if data is not None:
            err["data"] = data
        return {"jsonrpc": "2.0", "id": rid, "error": err}

    def _dispatch(self, rid: Any, method: str, params: dict) -> dict:
        if method == "initialize":
            return {"jsonrpc": "2.0", "id": rid, "result": self._initialize(params)}
        meta = params.get("_meta") if isinstance(params.get("_meta"), dict) else {}
        version = meta.get(KEY_VERSION)
        modern = version is not None
        if method == "ping" and not modern:
            return {"jsonrpc": "2.0", "id": rid, "result": {}}
        if modern:
            if version != MODERN_VERSION:
                raise RpcError(ERR_UNSUPPORTED_VERSION, "Unsupported protocol version",
                               {"supported": list(SUPPORTED_VERSIONS), "requested": version})
        elif self.legacy_version is None:
            raise RpcError(ERR_PARAMS, f"params._meta[{KEY_VERSION!r}] is required (protocol {MODERN_VERSION}); "
                                       "older clients must send initialize first")
        handler = {"server/discover": self._discover, "tools/list": self._tools_list, "tools/call": self._tools_call,
                   "ping": lambda p: {}}.get(method)
        if handler is None:
            raise RpcError(ERR_METHOD, f"method not found: {method}")
        result = handler(params)
        if modern:
            result = {"resultType": "complete", **result,
                      "_meta": {**result.get("_meta", {}), KEY_SERVER_INFO: SERVER_INFO}}
        return {"jsonrpc": "2.0", "id": rid, "result": result}

    def _initialize(self, params: dict) -> dict:
        asked = params.get("protocolVersion")
        if not isinstance(asked, str):
            raise RpcError(ERR_PARAMS, "initialize: protocolVersion (string) is required")
        self.legacy_version = asked if asked in LEGACY_VERSIONS else LEGACY_VERSIONS[0]
        return {"protocolVersion": self.legacy_version, "capabilities": CAPABILITIES, "serverInfo": SERVER_INFO,
                "instructions": INSTRUCTIONS}

    def _discover(self, params: dict) -> dict:
        return {"supportedVersions": list(SUPPORTED_VERSIONS), "capabilities": CAPABILITIES,
                "instructions": INSTRUCTIONS, "ttlMs": 3_600_000, "cacheScope": "public"}

    def _tools_list(self, params: dict) -> dict:
        return {"tools": [f.listing() for f in FEATURES.values()], "ttlMs": 3_600_000, "cacheScope": "public"}

    def _progress(self, task: Task, params: dict):
        """The stages of a long tool as ``notifications/progress``, for a client that sent a ``progressToken``."""
        meta = params.get("_meta") if isinstance(params.get("_meta"), dict) else {}
        token = meta.get("progressToken")
        if self.notify is None or isinstance(token, bool) or not isinstance(token, (str, int)):
            return contextlib.nullcontext()
        sent = [0.0]

        def tell(line: str, units: int, total: int) -> None:
            sent[0] = units if units > sent[0] else sent[0] + .001  # the protocol wants it to grow every time
            self.notify({"jsonrpc": "2.0", "method": "notifications/progress",
                         "params": {"progressToken": token, "progress": sent[0], "message": line,
                                    **({"total": total} if total else {})}})
        return follow(task, tell)

    def _tools_call(self, params: dict) -> dict:
        name, args = params.get("name"), params.get("arguments")
        if not isinstance(name, str):
            raise RpcError(ERR_PARAMS, "tools/call: name (string) is required")
        if name not in FEATURES:
            raise RpcError(ERR_PARAMS, f"Unknown tool: {name}")
        args = {} if args is None else args
        if not isinstance(args, dict):
            raise RpcError(ERR_PARAMS, "tools/call: arguments must be an object")
        ctx = replace(self.ctx, task=Task())
        try:
            with self._progress(ctx.task, params):
                data = run(ctx, name, args)
        except FeatureError as e:
            return {"content": [{"type": "text", "text": str(e)}], "isError": True}
        except Exception as e:  # noqa: BLE001
            _log(f"tool {name} crashed:\n" + traceback.format_exc())
            return {"content": [{"type": "text", "text": f"internal error in {name}: {type(e).__name__}: {e}"}],
                    "isError": True}
        return {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}],
                "structuredContent": data, "isError": False}


def context(home: Home, allow: list | tuple = ()) -> Context:
    return Context(home, caller="mcp", allow=[Path(a).resolve() for a in allow], unrestricted=False)


# ---- stdio -----------------------------------------------------------------------------------------------------------


def serve_stdio(ctx: Context, stdin=None, stdout=None) -> int:
    """Run until stdin closes. stdout carries only protocol messages: ``sys.stdout`` points at stderr meanwhile."""
    stdin = stdin or sys.stdin.buffer
    out = stdout or sys.stdout.buffer
    real_stdout, sys.stdout = sys.stdout, sys.stderr  # a stray print() must never corrupt the channel
    writing = threading.Lock()

    def write(message) -> None:
        with writing:
            out.write(json.dumps(message, ensure_ascii=False, separators=(",", ":")).encode("utf-8") + b"\n")
            out.flush()

    server = Server(ctx, notify=write)
    _log(f"{APP_NAME} {__version__} ready on stdio; app folder {ctx.home.path.as_posix()}")
    try:
        while True:
            line = stdin.readline()
            if not line:
                return 0
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line.decode("utf-8") if isinstance(line, bytes) else line)
            except (ValueError, UnicodeDecodeError) as e:
                resp = Server._error(None, ERR_PARSE, f"parse error: {e}")
            else:
                resp = server.handle(msg)
            if resp is not None:
                write(resp)
    finally:
        sys.stdout = real_stdout


# ---- HTTP ------------------------------------------------------------------------------------------------------------


def make_http_server(ctx: Context, host: str = "127.0.0.1", port: int = DEFAULT_PORT,
                     token: str | None = None) -> ThreadingHTTPServer:
    """Streamable HTTP on ``/mcp``. ``token``: require ``Authorization: Bearer <token>``."""
    if host not in LOCAL_HOSTS and not token:
        raise SystemExit(f"{APP_SLUG} mcp: listening on {host} needs a token (--token or {TOKEN_ENV})")
    sessions: dict[str, Server] = {}
    lock = threading.Lock()
    local_only = host in LOCAL_HOSTS

    class Handler(BaseHTTPRequestHandler):
        server_version = f"{APP_SLUG}-mcp"
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):
            if args and str(args[1] if len(args) > 1 else "").startswith(("4", "5")):
                super().log_message(fmt, *args)

        def _send(self, status: int, obj=None, headers: dict | None = None):
            data = b"" if obj is None else json.dumps(obj, ensure_ascii=False).encode("utf-8")
            if status >= 400:  # a refusal may leave the body unread: it would be parsed as the next request
                self.close_connection = True
                headers = {**(headers or {}), "Connection": "close"}
            self.send_response(status)
            if obj is not None:
                self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            for k, v in (headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            if data:
                self.wfile.write(data)

        def _allowed(self) -> bool:
            origin = self.headers.get("Origin")
            if origin and (urlparse(origin).hostname or "") not in ("127.0.0.1", "localhost", "::1"):
                self._send(403, {"error": "requests from web pages of other sites are refused"})
                return False
            if local_only and (self.headers.get("Host") or "").rsplit(":", 1)[0] not in LOCAL_HOSTS:
                self._send(403, {"error": "only local requests are served"})
                return False
            if token:
                got = self.headers.get("Authorization") or ""
                if not (got.startswith("Bearer ") and hmac.compare_digest(got[7:].strip(), token)):
                    self._send(401, {"error": "missing or wrong bearer token"},
                               {"WWW-Authenticate": f'Bearer realm="{APP_SLUG}"'})
                    return False
            return True

        def do_GET(self):  # noqa: N802 - no server-sent event stream
            if self._allowed():
                self._send(405, {"error": "use POST /mcp"}, {"Allow": "POST"})

        def do_DELETE(self):  # noqa: N802
            if not self._allowed():
                return
            with lock:
                sessions.pop(self.headers.get("Mcp-Session-Id") or "", None)
            self._send(204)

        def do_POST(self):  # noqa: N802
            if urlparse(self.path).path != "/mcp":
                return self._send(404, {"error": "the MCP endpoint is /mcp"})
            if not self._allowed():
                return
            try:
                n = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                n = -1
            if n < 0 or n > MAX_BODY:
                self.close_connection = True
                return self._send(413, {"error": "request too large"})
            try:
                msg = json.loads(self.rfile.read(n).decode("utf-8") or "null")
            except (ValueError, UnicodeDecodeError) as e:
                return self._send(400, Server._error(None, ERR_PARSE, f"parse error: {e}"))
            sid = self.headers.get("Mcp-Session-Id") or ""
            headers = {}
            with lock:
                if isinstance(msg, dict) and msg.get("method") == "initialize":
                    sid = secrets.token_urlsafe(16)
                    sessions[sid] = Server(ctx)
                    headers["Mcp-Session-Id"] = sid
                server = sessions.get(sid)
            if server is None:  # stateless clients (modern era) and unknown sessions: served leniently
                server = Server(ctx, legacy_version=None if _modern(msg) else LEGACY_VERSIONS[0])
            resp = server.handle(msg)
            if resp is None:
                return self._send(202, None, headers)
            self._send(200, resp, headers)

    srv = ThreadingHTTPServer((host, port), Handler)
    srv.daemon_threads = True
    return srv


def _modern(msg) -> bool:
    first = msg[0] if isinstance(msg, list) and msg else msg
    params = first.get("params") if isinstance(first, dict) else None
    meta = params.get("_meta") if isinstance(params, dict) else None
    return isinstance(meta, dict) and KEY_VERSION in meta


def main(home: Home, transport: str = "stdio", host: str = "127.0.0.1", port: int = DEFAULT_PORT, token: str | None = None,
         allow: list | tuple = ()) -> int:
    for a in allow:
        if not Path(a).is_dir():
            _log(f"warning: --allow {a} is not an existing folder")
    home.ensure()
    ctx = context(home, allow)
    if transport == "stdio":
        return serve_stdio(ctx)
    token = token or os.environ.get(TOKEN_ENV) or None
    srv = make_http_server(ctx, host, port, token)
    shown = f"[{host}]" if ":" in host else host
    _log(f"{APP_NAME} {__version__} MCP on http://{shown}:{srv.server_address[1]}/mcp "
         f"({'bearer token required' if token else 'no authorization'}); Ctrl+C to stop")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0
