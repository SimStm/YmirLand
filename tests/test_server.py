"""The local server: local-only requests, settings, saved layouts, presence, static files and the CLI."""

import http.client
import json
from pathlib import Path
import threading

import pytest

from ymirland import APP_NAME, APP_SLUG, __version__, cli, server


@pytest.fixture
def srv(tmp_path):
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("<!doctype html><title>t</title>", encoding="utf-8")
    (dist / "app.js").write_text("console.log(1)", encoding="utf-8")
    s = server.make_server(port=0, home=str(tmp_path / "home"), web_dist=dist)
    thread = threading.Thread(target=s.serve_forever, daemon=True)
    thread.start()
    yield s
    s.shutdown()
    s.server_close()


def call(s, method, path, body=None, headers=None):
    conn = http.client.HTTPConnection("127.0.0.1", s.server_address[1], timeout=10)
    data = json.dumps(body).encode() if body is not None else None
    hdrs = {"Content-Type": "application/json", **(headers or {})}
    conn.request(method, path, body=data, headers=hdrs)
    r = conn.getresponse()
    raw = r.read()
    conn.close()
    ctype = r.getheader("Content-Type") or ""
    return r.status, (json.loads(raw) if ctype.startswith("application/json") else raw)


def test_settings_name_version_and_folders(srv, tmp_path):
    status, data = call(srv, "GET", "/api/settings")
    assert status == 200
    assert data["name"] == APP_NAME and data["slug"] == APP_SLUG and data["version"] == __version__
    assert data["home"] == (tmp_path / "home").resolve().as_posix() and data["home_fixed"] is True
    assert data["settings_file"].endswith("/config/settings.json") and "list_projects" in data["features"]


def test_app_folder_change_is_remembered(srv, tmp_path):
    target = (tmp_path / "elsewhere").as_posix()
    status, data = call(srv, "POST", "/api/settings", {"home": target})
    assert status == 200 and data["home"] == target and data["home_fixed"] is False
    pointer = json.loads((tmp_path / "_pointer" / "location.json").read_text(encoding="utf-8"))
    assert pointer["home"] == target
    assert (tmp_path / "elsewhere" / "projects").is_dir()
    assert call(srv, "POST", "/api/settings", {"home": "relative/path"})[0] == 400


def test_features_are_called_through_the_api(srv, tmp_path):
    status, r = call(srv, "POST", "/api/call/new_project", {"name": "Garden", "sample": "welcome"})
    assert status == 200 and r["project"]["items"] == 4
    status, r = call(srv, "POST", "/api/call/add_item", {"project": "Garden", "name": "Rose"})
    assert status == 200 and r["items"] == 5
    assert call(srv, "POST", "/api/call/read_project", {"project": "Nope"})[0] == 404
    assert call(srv, "POST", "/api/call/add_item", {"project": "Garden", "nam": "x"})[0] == 400
    assert call(srv, "POST", "/api/call/no_such_feature", {})[0] == 404


def test_non_local_host_and_origin_are_refused(srv):
    assert call(srv, "GET", "/api/settings", headers={"Host": "evil.example"})[0] == 403
    assert call(srv, "GET", "/api/settings", headers={"Origin": "https://evil.example"})[0] == 403
    assert call(srv, "GET", "/api/settings", headers={"Origin": "http://127.0.0.1:5173"})[0] == 200


def test_layouts_save_list_rename_delete(srv, tmp_path):
    doc = {"format": "forge-layout", "version": 1, "name": "Mine", "layout": {"kind": "tabs"}}
    status, r = call(srv, "POST", "/api/layouts", {"name": "Mine", "layout": doc})
    assert status == 200 and r["created"] is True
    assert (tmp_path / "home" / "config" / "layouts" / "Mine.json").is_file()
    status, r = call(srv, "GET", "/api/layouts")
    assert [x["name"] for x in r["layouts"]] == ["Mine"] and r["layouts"][0]["data"]["name"] == "Mine"
    status, r = call(srv, "POST", "/api/layouts/rename", {"name": "Mine", "to": "Ours"})
    assert status == 200 and r["name"] == "Ours"
    stored = json.loads((tmp_path / "home" / "config" / "layouts" / "Ours.json").read_text(encoding="utf-8"))
    assert stored["name"] == "Ours"
    assert call(srv, "POST", "/api/layouts/delete", {"name": "Ours"})[0] == 200
    assert call(srv, "POST", "/api/layouts/delete", {"name": "Ours"})[0] == 404


@pytest.mark.parametrize("name", ["", "con", "..", "   ", None])
def test_bad_layout_names_are_refused(srv, name):
    assert call(srv, "POST", "/api/layouts", {"name": name, "layout": {}})[0] == 400


def test_unsafe_characters_are_dropped_from_names():
    assert server.safe_stem('a<b>:c"/d\\e|f?g*h') == "abcdefgh"


def test_unknown_api_route_is_404_and_bad_json_is_400(srv):
    assert call(srv, "GET", "/api/nothing")[0] == 404
    conn = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=10)
    conn.request("POST", "/api/layouts", body=b"{not json", headers={"Content-Type": "application/json"})
    assert conn.getresponse().status == 400
    conn.close()


def test_static_files_and_single_page_fallback(srv):
    status, body = call(srv, "GET", "/app.js")
    assert status == 200 and body == b"console.log(1)"
    status, body = call(srv, "GET", "/some/client/route")
    assert status == 200 and b"<title>t</title>" in body
    status, body = call(srv, "GET", "/../../secret.txt")
    assert status == 200 and b"<title>t</title>" in body


def test_missing_web_dist_answers_503(tmp_path):
    s = server.make_server(port=0, home=str(tmp_path / "home"), web_dist=tmp_path / "nope")
    thread = threading.Thread(target=s.serve_forever, daemon=True)
    thread.start()
    try:
        assert call(s, "GET", "/")[0] == 503
    finally:
        s.shutdown()
        s.server_close()


def test_heartbeat_and_bye_drive_presence(srv):
    p = srv.state.presence
    assert not p.gone()
    assert call(srv, "POST", "/api/heartbeat", {})[0] == 200
    assert p.last_beat is not None
    assert call(srv, "POST", "/api/bye", {})[0] == 200
    assert p.bye_at is not None


def test_presence_rules():
    p = server.Presence()
    t0 = p.started
    assert not p.gone(now=t0 + 10)
    assert p.gone(now=t0 + 181)  # no page ever came
    p.last_beat = t0 + 5
    assert not p.gone(now=t0 + 100)
    assert p.gone(now=t0 + 5 + 151)  # heartbeats stopped
    p.bye_at = t0 + 20
    assert not p.gone(now=t0 + 25)  # a reload would beat again within the grace
    assert p.gone(now=t0 + 31)


def test_server_binds_locally_only(tmp_path):
    with pytest.raises(SystemExit):
        server.make_server(host="0.0.0.0", port=0, home=str(tmp_path / "home"))


def test_native_pick_route(srv, monkeypatch):
    from ymirland import nativepick
    # The guard (conftest): no dialog on this host, so the page falls back to typing the path.
    status, body = call(srv, "POST", "/api/pick", {"mode": "folder", "title": "App folder"})
    assert status == 501
    status, _ = call(srv, "POST", "/api/pick", {"mode": "delete"})
    assert status == 400
    status, _ = call(srv, "POST", "/api/pick", {"mode": "open", "title": 3})
    assert status == 400
    seen = []
    monkeypatch.setattr(nativepick, "pick", lambda mode, **kw: seen.append((mode, kw)) or "C:/Maps/area")
    status, body = call(srv, "POST", "/api/pick", {"mode": "folder", "title": "Pick", "dir": "C:/Maps"})
    assert status == 200 and body == {"path": "C:/Maps/area"}
    assert seen == [("folder", {"title": "Pick", "dir": "C:/Maps", "name": None, "ext": ""})]
    monkeypatch.setattr(nativepick, "pick", lambda mode, **kw: None)  # cancelled
    assert call(srv, "POST", "/api/pick", {"mode": "open", "title": "x"}) == (200, {"path": None})


def follow(srv, monkeypatch, fn):
    """extract_area replaced by ``fn(ctx)``, called with a task id; returns the thread and its answer."""
    from ymirland.features import FEATURES
    monkeypatch.setattr(FEATURES["extract_area"], "fn", lambda ctx, args: fn(ctx))
    answer = []
    box = {"south": 0, "west": 0, "north": 1, "east": 1}
    thread = threading.Thread(target=lambda: answer.append(
        call(srv, "POST", "/api/call/extract_area", box, {"X-Task": "task-0001"})))
    thread.start()
    return thread, answer


def test_a_running_task_reports_its_stage(srv, monkeypatch):
    at, go = threading.Event(), threading.Event()

    def work(ctx):
        ctx.task.plan("elevation", "imagery")
        ctx.task.step("imagery", 4)
        ctx.task.tick()
        at.set()
        assert go.wait(5)
        return {"ok": 1}
    thread, answer = follow(srv, monkeypatch, work)
    assert at.wait(5)
    status, now = call(srv, "GET", "/api/task?id=task-0001")
    assert status == 200 and (now["stage"], now["done"], now["total"]) == ("imagery", 1, 4)
    assert now["stages"] == ["elevation", "imagery"] and not now["cancelled"]
    go.set()
    thread.join(5)
    assert answer == [(200, {"ok": 1})]
    assert call(srv, "GET", "/api/task?id=task-0001")[0] == 404


def test_cancel_answers_at_once_and_stops_the_work(srv, monkeypatch):
    at, held, stopped = threading.Event(), threading.Event(), threading.Event()

    def work(ctx):
        at.set()
        assert held.wait(5)  # a server that does not answer
        try:
            ctx.task.check()
        finally:
            stopped.set()
    thread, answer = follow(srv, monkeypatch, work)
    assert at.wait(5)
    assert call(srv, "POST", "/api/task/cancel", {"id": "task-0001"})[0] == 200
    thread.join(5)
    assert answer == [(409, {"error": "cancelled", "cancelled": True})] and not stopped.is_set()
    held.set()
    assert stopped.wait(5)
    assert call(srv, "POST", "/api/task/cancel", {"id": "task-0001"})[0] == 404


def test_errors_of_a_task_and_bad_ids(srv, monkeypatch):
    from ymirland.features import FeatureError

    def work(ctx):
        raise FeatureError("no data here", 400)
    thread, answer = follow(srv, monkeypatch, work)
    thread.join(5)
    assert answer == [(400, {"error": "no data here"})]
    assert call(srv, "POST", "/api/call/list_projects", {}, {"X-Task": "no"})[0] == 400
    assert call(srv, "POST", "/api/call/list_projects", {}, {"X-Task": "task-0002"})[0] == 200


def test_project_pictures(srv):
    """Saving from the page draws nothing; then the page asks for the pictures, kept inside the document."""
    graph = {"nodes": [{"op": "mountain", "amount": 50}], "output": 0}
    doc = call(srv, "POST", "/api/call/new_project", {"name": "Serra"})[1]["document"]
    listed = lambda: call(srv, "POST", "/api/call/list_projects", {})[1]["projects"][0]  # noqa: E731
    call(srv, "POST", "/api/call/save_project", {"project": "Serra", "document": {**doc, "graph": graph}, "thumbnail": False})
    assert listed()["thumbnail"] is None and call(srv, "GET", "/api/thumbnail?project=Serra")[0] == 404
    status, made = call(srv, "POST", "/api/call/project_thumbnail", {"project": "Serra"})
    assert status == 200 and set(made["files"]) == {"view", "map"} and listed()["thumbnail"] > 0
    shown = {k: call(srv, "GET", f"/api/thumbnail?project=Serra&kind={k}") for k in ("view", "map")}
    assert all(s == 200 and raw[:2] == b"\xff\xd8" for s, raw in shown.values()) and shown["view"] != shown["map"]
    for path in made["files"].values():  # without its folder's pictures the document still has them
        Path(path).unlink()
    assert call(srv, "GET", "/api/thumbnail?project=Serra") == shown["view"] and listed()["thumbnail"] > 0
    assert call(srv, "GET", "/api/thumbnail?project=Serra&kind=side")[0] == 400
    assert call(srv, "GET", "/api/thumbnail?project=Nope")[0] == 404


def test_map_tiles(srv, monkeypatch):
    from urllib.error import URLError

    from ymirland import geography
    asked = []
    monkeypatch.setattr(geography, "fetch", lambda ctx, url: asked.append(url) or b"jpeg")
    assert call(srv, "GET", "/api/map?z=3&x=2&y=5") == (200, b"jpeg")
    assert asked[0].endswith("/3/5/2.jpg")  # the service wants row before column
    for bad in ("z=3&x=8&y=0", "z=18&x=0&y=0", "z=1&x=-1&y=0", "z=1&x=a&y=0", "z=1"):
        assert call(srv, "GET", "/api/map?" + bad)[0] == 400
    assert len(asked) == 1

    def down(ctx, url):
        raise URLError("offline")
    monkeypatch.setattr(geography, "fetch", down)
    assert call(srv, "GET", "/api/map?z=0&x=0&y=0")[0] == 502


def test_the_file_manager_hands_a_project_over(srv):
    """The path goes to the server, and the window gets a name that works once: addresses never carry a path."""
    made = call(srv, "POST", "/api/call/new_project", {"name": "Serra"})[1]["project"]["file"]
    address = call(srv, "POST", "/api/open", {"path": made})[1]["address"]
    assert address.startswith("?open=") and "Serra" not in address
    asked = "/api/open?id=" + address.removeprefix("?open=")
    assert call(srv, "GET", asked) == (200, {"path": made})
    assert call(srv, "GET", asked)[0] == 404
    assert call(srv, "POST", "/api/open", {"path": made + ".missing"})[0] == 404
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    assert server.ask_to_open(url, made).startswith(url + "?open=") and server.ask_to_open(url, "C:/nope.ymirland") == url
