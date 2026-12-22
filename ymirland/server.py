"""Local page server (standard library only). Binds to 127.0.0.1; single user, no accounts.

Contract: ``knowledge/product/server.md``. It serves the built page (``web/dist``) and a JSON API: the app's features
through ``POST /api/call/<feature>`` (the same functions the CLI and the MCP server run, ``ymirland/features.py``) and
the page's own needs (settings, saved window layouts, feedback, presence). Every file lives in the app folder
(``ymirland/home.py``). Requests whose Host or Origin is not local are refused (protection against DNS rebinding and
against other web pages calling the server).
"""
from __future__ import annotations

import base64
import json
import mimetypes
import os
import secrets
import re
import shutil
import subprocess
import sys
import threading
import time
import traceback
import webbrowser
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import APP_NAME, APP_SLUG, PROJECT_EXT, __version__, api, feedback, interop  # noqa: F401 - api: features
from .features import FEATURES, Context, FeatureError, run
from .home import Home, HomeError, is_abs, write_json
from .project import ProjectError, safe_name
from .tasks import Cancelled, Task

DEFAULT_PORT = 8800
WEB_DIST = Path(__file__).resolve().parent.parent / "web" / "dist"
LOCAL_HOSTS = {"127.0.0.1", "localhost", "[::1]"}
MAX_BODY = 64 * 1024 * 1024


class ApiError(Exception):
    def __init__(self, status: int, message: str, extra: dict | None = None):
        super().__init__(message)
        self.status = status
        self.extra = extra or {}


def _inside(p: Path, folder: Path) -> bool:
    return p == folder or folder in p.parents


class Presence:
    """When the page last said it was open (``POST /api/heartbeat``) and whether it said it was closing (``/api/bye``)."""

    def __init__(self):
        self.started = time.monotonic()
        self.last_beat: float | None = None
        self.bye_at: float | None = None

    def beat(self) -> None:
        self.last_beat, self.bye_at = time.monotonic(), None

    def bye(self) -> None:
        self.bye_at = time.monotonic()

    def gone(self, now: float | None = None, idle_s: float = 150.0, bye_grace_s: float = 10.0,
             first_s: float = 180.0) -> bool:
        """True when no page is left: a goodbye not followed by a heartbeat within ``bye_grace_s`` (a reload sends a
        heartbeat at once), no heartbeat for ``idle_s`` (background windows throttle timers to about one a minute),
        or no page at all ``first_s`` after the start."""
        now = time.monotonic() if now is None else now
        if self.bye_at is not None and now - self.bye_at > bye_grace_s:
            return True
        if self.last_beat is None:
            return now - self.started > first_s
        return now - self.last_beat > idle_s


class State:
    """Everything one server keeps: the app folder (with its settings) and the page's presence."""

    def __init__(self, home: Home):
        self.home = home
        self.lock = threading.Lock()  # guard for app state the routes share
        self.presence = Presence()
        self.tasks: dict[str, Task] = {}  # long features the page is following, by the name it chose
        self.opening: dict[str, str] = {}  # projects handed over by the file manager, by one-time name
        self.web_dist = WEB_DIST  # the built page (make_server may point it elsewhere, e.g. in tests)

    def context(self) -> Context:
        return Context(self.home, caller="ui")

    def resolve(self, raw: str | None) -> Path:
        """A path from a request: absolute, or relative to the app folder (and confined to it)."""
        if not isinstance(raw, str) or not raw:
            raise ApiError(400, "missing path")
        p = Path(raw).resolve() if is_abs(raw) else (self.home.path / raw).resolve()
        if not is_abs(raw) and not _inside(p, self.home.path.resolve()):
            raise ApiError(403, "path outside the app folder")
        if not p.exists():
            raise ApiError(404, f"not found: {raw}")
        return p


# ---- routes ---------------------------------------------------------------------------------------------------------

Route = Callable[[State, dict, dict], object]


def settings_payload(st: State) -> dict:
    return {"name": APP_NAME, "slug": APP_SLUG, "version": __version__, "project_extension": PROJECT_EXT,
            **st.home.describe(), "settings_file": st.home.settings_file.as_posix(), "platform": feedback.platform(),
            "features": sorted(FEATURES)}


def r_settings_get(st, q, body):
    return settings_payload(st)


def r_settings_set(st, q, body):
    """``{home, copy?}``: change the app folder (``""`` = back to the default); same as the ``set_home`` feature."""
    if "home" in body:
        from .home import default_home

        try:
            st.home.move_to(body["home"] or default_home().as_posix(), copy=bool(body.get("copy")))
        except HomeError as e:
            raise ApiError(400, str(e))
    return settings_payload(st)


def r_reveal(st, q, body):
    """Show a folder (or the folder of a file) in the system's file manager."""
    p = st.resolve(body.get("path"))
    folder = p if p.is_dir() else p.parent
    try:
        if sys.platform == "win32":
            os.startfile(str(folder))  # noqa: S606 - a folder, opened by the user's own file manager
        else:
            subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(folder)],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError as e:
        raise ApiError(500, f"cannot open the folder: {e.strerror or e}")
    return {"ok": True, "path": folder.as_posix()}


def safe_stem(raw, limit: int = 60) -> str:
    """A user-given name as a safe file stem: no path or reserved characters, no reserved Windows names."""
    try:
        return safe_name(raw, limit)
    except ProjectError as e:
        raise ApiError(400, str(e))


def _layout_file(st, name) -> Path:
    return st.home.layouts / f"{safe_stem(name)}.json"


_write_json = write_json


def r_layouts_get(st, q, body):
    """Every saved layout: ``{dir, layouts: [{name, file, modified, data}]}``; unreadable files are skipped (the
    editor validates ``data``)."""
    d = st.home.layouts
    out = []
    if d.is_dir():
        for p in sorted(d.glob("*.json"), key=lambda f: f.name.lower()):
            try:
                out.append({"name": p.stem, "file": p.as_posix(), "modified": p.stat().st_mtime,
                            "data": json.loads(p.read_text(encoding="utf-8"))})
            except (OSError, ValueError):
                continue
    return {"dir": d.as_posix(), "layouts": out}


def r_layouts_save(st, q, body):
    """``{name, layout}``: stores the (client-validated) layout document as ``<home>/config/layouts/<name>.json``."""
    p = _layout_file(st, body.get("name"))
    doc = body.get("layout")
    if not isinstance(doc, dict):
        raise ApiError(400, "layout must be a JSON object")
    created = not p.exists()
    try:
        _write_json(p, doc)
    except OSError as e:
        raise ApiError(500, f"cannot write the layout: {e.strerror or e}")
    return {"name": p.stem, "file": p.as_posix(), "created": created}


def r_layouts_delete(st, q, body):
    p = _layout_file(st, body.get("name"))
    if not p.is_file():
        raise ApiError(404, "no such layout")
    try:
        p.unlink()
    except OSError as e:
        raise ApiError(500, f"cannot delete the layout: {e.strerror or e}")
    return {"ok": True, "name": p.stem}


def r_layouts_rename(st, q, body):
    """``{name, to}``: renames the file (409 when ``to`` exists) and the ``name`` key inside it."""
    src, dst = _layout_file(st, body.get("name")), _layout_file(st, body.get("to"))
    if not src.is_file():
        raise ApiError(404, "no such layout")
    if dst != src and dst.exists():
        raise ApiError(409, "a layout with that name already exists")
    try:
        data = json.loads(src.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data["name"] = dst.stem
            src.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if dst != src:
            os.replace(src, dst)
    except (OSError, ValueError) as e:
        raise ApiError(500, f"cannot rename the layout: {e}")
    return {"ok": True, "name": dst.stem, "from": src.stem}


def r_heartbeat(st, q, body):
    st.presence.beat()
    return {"ok": True}


def r_bye(st, q, body):
    st.presence.bye()
    return {"ok": True}


def r_pick(st, q, body):
    """``POST /api/pick``: the operating system's own open / save / choose-folder dialog. Body
    ``{mode: "open"|"save"|"folder", title, dir?, name?, ext?}``; answers ``{path}`` (null = cancelled) or 501 when
    this computer has no native dialog (the page then asks for the path as text)."""
    from . import nativepick

    mode = body.get("mode")
    if mode not in ("open", "save", "folder"):
        raise ApiError(400, "mode must be open, save or folder")
    values = {key: body.get(key) for key in ("title", "dir", "name", "ext")}
    for key, value in values.items():
        if value is not None and not isinstance(value, str):
            raise ApiError(400, f"{key} must be a string")
    try:
        picked = nativepick.pick(mode, title=values["title"] or "", dir=values["dir"], name=values["name"],
                                 ext=values["ext"] or "")
    except nativepick.NativePickUnavailable as e:
        raise ApiError(501, str(e)) from None
    except ValueError as e:
        raise ApiError(400, str(e)) from None
    except Exception as e:  # noqa: BLE001 - a failed dialog is an error to show, not a crash
        raise ApiError(500, f"{type(e).__name__}: {e}") from None
    if picked is not None and not isinstance(picked, str):
        raise ApiError(500, "the file dialog returned an unexpected result")
    return {"path": picked or None}


def _task(st, name) -> Task:
    with st.lock:
        task = st.tasks.get(name) if isinstance(name, str) else None
    if task is None:
        raise ApiError(404, "no such task (finished or never started)")
    return task


def r_task(st, q, body):
    """``GET /api/task?id=``: where a running feature is. 404 once it ended: the call itself brings the result."""
    return _task(st, q.get("id")).snapshot()


def r_task_cancel(st, q, body):
    _task(st, body.get("id")).cancel()
    return {"ok": True}


def run_task(st: State, name: str, args: dict, ident: str) -> dict:
    """Run a cancellable feature on its own thread. A cancel answers the page at once, even while a slow server holds a
    download: that thread stops at its next check, and what it still downloads only reaches the cache."""
    ctx = st.context()
    with st.lock:
        if ident in st.tasks:
            raise ApiError(409, "a task with that id is running")
        st.tasks[ident] = ctx.task
    outcome: dict = {}

    def work():
        try:
            outcome["result"] = run(ctx, name, args)
        except Exception as e:  # noqa: BLE001 - raised again in the request's thread
            outcome["error"] = e
        finally:
            ctx.task.ended.set()

    try:
        threading.Thread(target=work, daemon=True, name=f"task-{ident}").start()
        ctx.task.ended.wait()
    finally:
        with st.lock:
            del st.tasks[ident]
    if ctx.task.cancelled:
        raise Cancelled("cancelled")
    if "error" in outcome:
        raise outcome["error"]
    return outcome["result"]


def _project(st, ref):
    try:
        return st.context().project(ref)
    except FeatureError as e:
        raise ApiError(e.status, str(e)) from None


def hand_over(st: State, path) -> str:
    """The address a new window opens with to show ``path``. The path itself never travels in an address, or any web
    page could make the editor read a file (or a network share) by linking to it."""
    proj = _project(st, path)
    name = secrets.token_urlsafe(18)
    with st.lock:
        while len(st.opening) >= 32:
            st.opening.pop(next(iter(st.opening)))
        st.opening[name] = proj.file.as_posix()
    return f"?open={name}"


def r_open(st, q, body):
    """``{path}``: a second start of the program asks the running one to show a project."""
    return {"address": hand_over(st, body.get("path"))}


def r_opening(st, q, body):
    with st.lock:
        path = st.opening.pop(q.get("id", ""), None)
    if path is None:
        raise ApiError(404, "nothing to open")
    return {"path": path}


def b_thumbnail(st, q):
    """``GET /api/thumbnail?project=&kind=``: the project's picture, in 3D (``view``) or from above (``map``)."""
    from .home import read_json
    from .project import PICTURES

    kind = q.get("kind", "view")
    if kind not in PICTURES:
        raise ApiError(400, "kind must be view or map")
    proj = _project(st, q.get("project"))
    try:
        return proj.picture(kind).read_bytes(), "image/jpeg", "no-cache"
    except OSError:
        pass
    try:  # a document that came without its folder still carries them
        return base64.b64decode((read_json(proj.file) or {})["preview"][kind], validate=True), "image/jpeg", "no-cache"
    except (KeyError, TypeError, ValueError):
        raise ApiError(404, "no picture of this project") from None


def b_map(st, q):
    """``GET /api/map?z=&x=&y=``: one Web Mercator tile of the world image (Sentinel-2, EOX) for choosing an area,
    through the download cache."""
    from .geography import fetch, eox_url

    try:
        z, x, y = (int(q[k]) for k in ("z", "x", "y"))
    except (KeyError, ValueError):
        raise ApiError(400, "z, x and y must be integers") from None
    if not (0 <= z <= 17 and 0 <= x < 2**z and 0 <= y < 2**z):
        raise ApiError(400, "no such tile")
    try:
        return fetch(st.context(), eox_url(z, x, y)), "image/jpeg", "private, max-age=86400"
    except OSError as e:
        raise ApiError(502, f"the map image did not answer: {getattr(e, 'reason', e)}") from None


# GET routes that answer a file instead of JSON: fn(state, query) -> (bytes, type, Cache-Control)
FILES = {"/api/thumbnail": b_thumbnail, "/api/map": b_map}

ROUTES: dict[tuple[str, str], Route] = {
    ("POST", "/api/open"): r_open,
    ("GET", "/api/open"): r_opening,
    ("GET", "/api/task"): r_task,
    ("POST", "/api/task/cancel"): r_task_cancel,
    ("POST", "/api/pick"): r_pick,
    ("GET", "/api/settings"): r_settings_get,
    ("POST", "/api/settings"): r_settings_set,
    ("POST", "/api/reveal"): r_reveal,
    ("GET", "/api/layouts"): r_layouts_get,
    ("POST", "/api/layouts"): r_layouts_save,
    ("POST", "/api/layouts/delete"): r_layouts_delete,
    ("POST", "/api/layouts/rename"): r_layouts_rename,
    ("POST", "/api/heartbeat"): r_heartbeat,
    ("POST", "/api/bye"): r_bye,
}


def make_handler(st: State):
    class Handler(BaseHTTPRequestHandler):
        server_version = APP_SLUG
        protocol_version = "HTTP/1.1"

        def handle(self):
            try:
                super().handle()
            except ConnectionError:  # the page closed a kept-alive connection (Windows reports it as an abort)
                self.close_connection = True

        def log_message(self, fmt, *args):  # quiet: one line per error only
            if args and str(args[1] if len(args) > 1 else "").startswith(("4", "5")):
                super().log_message(fmt, *args)

        def _send(self, status: int, data: bytes, ctype: str, extra: dict | None = None):
            extra = dict(extra or {})
            if status >= 400:  # a refusal may leave the body unread: it would be parsed as the next request
                self.close_connection = True
                extra.setdefault("Connection", "close")
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", extra.pop("Cache-Control", "no-store"))
            self.send_header("X-Content-Type-Options", "nosniff")
            for k, v in extra.items():
                self.send_header(k, v)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)

        def _json(self, status: int, obj):
            self._send(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def _host_ok(self) -> bool:
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
            if host not in LOCAL_HOSTS:
                return False
            origin = self.headers.get("Origin")  # sent by browsers on cross-site requests: only our own page
            if origin:
                return (urlparse(origin).hostname or "") in ("127.0.0.1", "localhost", "::1")
            return True

        def _handle(self, method: str):
            if not self._host_ok():
                return self._json(403, {"error": "only local requests are served"})
            url = urlparse(self.path)
            q = {k: v[-1] for k, v in parse_qs(url.query).items()}
            try:
                if url.path == "/api/feedback" and method == "POST":
                    return self._feedback()
                if url.path.startswith("/api/call/") and method == "POST":
                    return self._call(url.path[len("/api/call/"):])
                if method == "GET" and url.path in FILES:
                    data, ctype, cache = FILES[url.path](st, q)
                    return self._send(200, data, ctype, {"Cache-Control": cache})
                fn = ROUTES.get((method, url.path))
                if fn is None:
                    if url.path.startswith("/api/"):
                        raise ApiError(404, f"no route {method} {url.path}")
                    return self._static(url.path)
                body = {}
                if method == "POST":
                    body = self._json_body()
                self._json(200, fn(st, q, body))
            except ApiError as e:
                self._json(e.status, {"error": str(e), **e.extra})
            except (ValueError, KeyError) as e:
                self._json(400, {"error": f"{type(e).__name__}: {e}"})
            except ConnectionError:
                return  # the page aborted the request: nobody is listening
            except Exception as e:  # noqa: BLE001 - report, keep serving
                traceback.print_exc()
                try:
                    self._json(500, {"error": f"{type(e).__name__}: {e}"})
                except ConnectionError:
                    pass

        def _json_body(self) -> dict:
            raw = self._body() or b"{}"
            try:
                data = json.loads(raw.decode("utf-8") or "{}")
            except (UnicodeDecodeError, json.JSONDecodeError) as e:
                raise ApiError(400, f"bad JSON: {e}")
            if not isinstance(data, dict):
                raise ApiError(400, "bad JSON: expected an object")
            return data

        def _call(self, name: str):
            """``POST /api/call/<feature>`` with the arguments as the JSON body: the same run as the CLI and MCP."""
            args = self._json_body()
            ident = self.headers.get("X-Task")
            if ident is not None and not re.fullmatch(r"[A-Za-z0-9-]{8,64}", ident):
                raise ApiError(400, "bad X-Task: 8 to 64 letters, digits or dashes")
            try:
                if ident and name in FEATURES and FEATURES[name].cancellable:
                    return self._json(200, run_task(st, name, args, ident))
                return self._json(200, run(st.context(), name, args))
            except Cancelled:
                return self._json(409, {"error": "cancelled", "cancelled": True})
            except FeatureError as e:
                return self._json(e.status, {"error": str(e)})

        def _feedback(self):
            form = self._json_body()
            try:
                return self._json(201, feedback.send(form))
            except feedback.FeedbackError as e:
                return self._json(e.status, {"error": e.code, "detail": e.detail, "retry_after": e.retry_after})

        def _body(self) -> bytes:
            try:
                n = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                n = -1
            if n < 0 or n > MAX_BODY:
                self.close_connection = True  # the unread body would garble the next request
                raise ApiError(413, f"request too large (limit {MAX_BODY} bytes)")
            return self.rfile.read(n) if n else b""

        def _static(self, path: str):
            dist = st.web_dist
            if not dist.is_dir():
                msg = b"web/dist is missing: run 'npm install' and 'npm run build' in web/ (or 'npm run dev')."
                return self._send(503, msg, "text/plain; charset=utf-8")
            rel = path.lstrip("/") or "index.html"
            p = (dist / rel).resolve()
            if dist.resolve() not in p.parents or not p.is_file():
                p = dist / "index.html"  # single-page app
            ctype = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
            if p.suffix == ".js":
                ctype = "text/javascript"
            self._send(200, p.read_bytes(), ctype)

        def do_GET(self):  # noqa: N802 - http.server's name
            self._handle("GET")

        def do_HEAD(self):  # noqa: N802
            self._handle("GET")

        def do_POST(self):  # noqa: N802
            self._handle("POST")

    return Handler


def make_server(host: str = "127.0.0.1", port: int = DEFAULT_PORT, home: Home | str | None = None,
                web_dist: str | Path | None = None) -> ThreadingHTTPServer:
    """``home``: the app folder (a ``Home``, a path for this run only, or None for the saved / default one).
    ``web_dist``: the built page (default ``web/dist``)."""
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise SystemExit(f"{APP_SLUG} serve binds to 127.0.0.1 only (local, single user)")
    home = home if isinstance(home, Home) else Home(home)
    home.ensure()
    state = State(home)
    state.web_dist = Path(web_dist) if web_dist else WEB_DIST
    srv = ThreadingHTTPServer((host, port), make_handler(state))
    srv.state = state
    srv.daemon_threads = True
    return srv


def find_app_browser() -> str | None:
    """Microsoft Edge or Chrome/Chromium for a chromeless ``--app=<url>`` window; None when none is installed."""
    candidates: list[str] = []
    if sys.platform == "win32":
        for env in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
            base = os.environ.get(env)
            if base:
                candidates += [os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe"),
                               os.path.join(base, "Google", "Chrome", "Application", "chrome.exe")]
    elif sys.platform == "darwin":
        for app in ("Microsoft Edge", "Google Chrome", "Chromium"):
            for base in ("/Applications", os.path.expanduser("~/Applications")):
                candidates.append(f"{base}/{app}.app/Contents/MacOS/{app}")
    for c in candidates:
        if os.path.isfile(c):
            return c
    for name in ("msedge", "microsoft-edge", "chrome", "google-chrome", "google-chrome-stable", "chromium",
                 "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    return None


def open_editor(url: str, app: bool = False) -> str:
    """Open the editor: an app window (``--app``) when Edge/Chrome is found, else the default browser.

    Returns ``"app"`` or ``"browser"``. Never installs anything."""
    if app:
        exe = find_app_browser()
        if exe:
            try:
                subprocess.Popen([exe, f"--app={url}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return "app"
            except OSError:
                pass
    webbrowser.open(url)
    return "browser"


def running_instance(port: int) -> str | None:
    """The URL of this app's editor already answering on this port, else None."""
    import urllib.request

    url = f"http://127.0.0.1:{port}/"
    try:
        with urllib.request.urlopen(url + "api/settings", timeout=2) as response:  # noqa: S310 - local
            return url if json.loads(response.read()).get("slug") == APP_SLUG else None
    except (OSError, ValueError, AttributeError):
        return None


def ask_to_open(url: str, path: str) -> str:
    """The running editor's address that shows ``path``, or just ``url`` when it cannot."""
    import urllib.request

    request = urllib.request.Request(url + "api/open", json.dumps({"path": path}).encode(),
                                     {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=5) as response:  # noqa: S310 - local
            return url + json.loads(response.read())["address"]
    except (OSError, ValueError, KeyError):
        return url


def watch_presence(srv: ThreadingHTTPServer, period_s: float = 5.0, **limits) -> threading.Thread:
    """Stops the server once its page is gone (``Presence.gone``); runs in a daemon thread."""

    def loop():
        while not srv.state.presence.gone(**limits):
            time.sleep(period_s)
        srv.shutdown()

    thread = threading.Thread(target=loop, name="presence", daemon=True)
    thread.start()
    return thread


def serve(host: str = "127.0.0.1", port: int = DEFAULT_PORT, open_browser: bool = False, app: bool = False,
          home: Home | str | None = None, exit_when_closed: bool = False, project: str | None = None) -> None:
    """Runs the page server. ``exit_when_closed`` (the desktop program): stop when the window is closed. ``project``:
    the document the window shows first."""
    srv = make_server(host, port, home)
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    stop = "close the window to stop" if exit_when_closed else "Ctrl+C to stop"
    print(f"{APP_NAME} on {url}  (app folder: {srv.state.home.path.as_posix()})  {stop}", flush=True)
    if open_browser or app:
        try:
            address = url + (hand_over(srv.state, project) if project else "")
        except ApiError as e:  # not a project: the editor opens as usual
            print(e, flush=True)
            address = url
        threading.Timer(0.5, open_editor, args=(address, app)).start()
    if exit_when_closed:
        watch_presence(srv)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
