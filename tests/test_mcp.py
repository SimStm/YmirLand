"""MCP server: protocol eras, tools from the features, stdio and HTTP transports, the bearer token."""
import http.client
import io
import json
import threading

import pytest

from ymirland import mcp_server
from ymirland.features import FEATURES
from ymirland.home import Home

MODERN = {mcp_server.KEY_VERSION: mcp_server.MODERN_VERSION}


@pytest.fixture
def ctx(tmp_path):
    h = Home(tmp_path / "home")
    h.ensure()
    return mcp_server.context(h)


def req(rid, method, params=None):
    return {"jsonrpc": "2.0", "id": rid, "method": method, "params": params or {}}


def test_legacy_initialize_then_tools(ctx):
    s = mcp_server.Server(ctx)
    assert "error" in s.handle(req(1, "tools/list"))  # neither initialized nor modern
    r = s.handle(req(2, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {}}))
    assert r["result"]["protocolVersion"] == "2025-06-18" and r["result"]["serverInfo"]["name"] == "ymirland"
    assert s.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None
    tools = s.handle(req(3, "tools/list"))["result"]["tools"]
    assert {t["name"] for t in tools} == set(FEATURES)
    r = s.handle(req(4, "tools/call", {"name": "new_project", "arguments": {"name": "Garden", "sample": "welcome"}}))
    assert r["result"]["isError"] is False and r["result"]["structuredContent"]["project"]["items"] == 4
    r = s.handle(req(5, "tools/call", {"name": "read_project", "arguments": {"project": "Nope"}}))
    assert r["result"]["isError"] is True and "no project" in r["result"]["content"][0]["text"]
    r = s.handle(req(6, "tools/call", {"name": "add_item", "arguments": {"project": "Garden"}}))
    assert r["result"]["isError"] is True and "name: required" in r["result"]["content"][0]["text"]
    assert s.handle(req(7, "tools/call", {"name": "nope"}))["error"]["code"] == mcp_server.ERR_PARAMS


def test_modern_requests_carry_the_version(ctx):
    s = mcp_server.Server(ctx)
    r = s.handle(req(1, "server/discover", {"_meta": MODERN}))["result"]
    assert r["resultType"] == "complete" and mcp_server.MODERN_VERSION in r["supportedVersions"]
    r = s.handle(req(2, "tools/list", {"_meta": {mcp_server.KEY_VERSION: "1999-01-01"}}))
    assert r["error"]["code"] == mcp_server.ERR_UNSUPPORTED_VERSION
    r = s.handle(req(3, "tools/call", {"_meta": MODERN, "name": "app_info", "arguments": {}}))["result"]
    assert r["structuredContent"]["name"] == "YmirLand"


def test_stdio_transport(ctx):
    lines = [json.dumps(req(1, "initialize", {"protocolVersion": "2025-11-25"})), "not json",
             json.dumps(req(2, "tools/call", {"name": "list_projects", "arguments": {}}))]
    out = io.BytesIO()
    assert mcp_server.serve_stdio(ctx, io.BytesIO(("\n".join(lines) + "\n").encode()), out) == 0
    answers = [json.loads(x) for x in out.getvalue().decode().splitlines()]
    assert answers[0]["id"] == 1 and answers[1]["error"]["code"] == mcp_server.ERR_PARSE
    assert answers[2]["result"]["structuredContent"]["projects"] == []


def test_stdio_tells_the_stages_to_a_client_that_asks(ctx, monkeypatch):
    def work(ctx, name, args):
        ctx.task.plan("elevation", "city")
        ctx.task.step("elevation", 2)
        ctx.task.tick()
        ctx.task.step("city")
        return {}

    monkeypatch.setattr(mcp_server, "run", work)
    call = {"name": "list_projects", "arguments": {}}
    lines = [json.dumps(req(1, "initialize", {"protocolVersion": "2025-11-25"})),
             json.dumps(req(2, "tools/call", {**call, "_meta": {"progressToken": "p"}})),
             json.dumps(req(3, "tools/call", call))]
    out = io.BytesIO()
    mcp_server.serve_stdio(ctx, io.BytesIO(("\n".join(lines) + "\n").encode()), out)
    messages = [json.loads(x) for x in out.getvalue().decode().splitlines()]
    told = [m["params"] for m in messages if m.get("method") == "notifications/progress"]
    assert [t["message"].split(",")[0] for t in told] == ["elevation: done 2 of 2", "city: done"]
    assert all(t["progressToken"] == "p" for t in told) and told[0]["progress"] < told[1]["progress"]
    assert [m["id"] for m in messages if "id" in m] == [1, 2, 3] and messages[-1]["id"] == 3


def post(port, body, headers=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    conn.request("POST", "/mcp", body=json.dumps(body), headers={"Content-Type": "application/json", **(headers or {})})
    r = conn.getresponse()
    raw = r.read()
    conn.close()
    return r.status, (json.loads(raw) if raw else None), r


@pytest.fixture
def http_srv(ctx):
    servers = []

    def start(token=None):
        s = mcp_server.make_http_server(ctx, port=0, token=token)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        servers.append(s)
        return s.server_address[1]

    yield start
    for s in servers:
        s.shutdown()
        s.server_close()


def test_http_without_authorization(http_srv):
    port = http_srv()
    status, body, r = post(port, req(1, "initialize", {"protocolVersion": "2025-06-18"}))
    assert status == 200 and r.getheader("Mcp-Session-Id")
    sid = {"Mcp-Session-Id": r.getheader("Mcp-Session-Id")}
    assert post(port, {"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)[0] == 202
    status, body, _ = post(port, req(2, "tools/list"), sid)
    assert status == 200 and len(body["result"]["tools"]) == len(FEATURES)
    status, body, _ = post(port, req(3, "tools/list", {"_meta": MODERN}))  # stateless, modern
    assert status == 200 and body["result"]["resultType"] == "complete"
    assert post(port, req(4, "tools/list"), {"Origin": "https://evil.example"})[0] == 403


def test_http_with_a_bearer_token(http_srv):
    port = http_srv(token="s3cret")
    assert post(port, req(1, "tools/list", {"_meta": MODERN}))[0] == 401
    assert post(port, req(1, "tools/list", {"_meta": MODERN}), {"Authorization": "Bearer nope"})[0] == 401
    status, body, _ = post(port, req(1, "tools/list", {"_meta": MODERN}), {"Authorization": "Bearer s3cret"})
    assert status == 200 and body["result"]["tools"]


def test_http_on_another_address_needs_a_token(ctx):
    with pytest.raises(SystemExit):
        mcp_server.make_http_server(ctx, host="0.0.0.0", port=0)
