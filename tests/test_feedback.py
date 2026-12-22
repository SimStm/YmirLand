"""Help > Leave your feedback (ymirland/feedback.py, POST /api/feedback).

The feedback API is replaced by a local fake server (<APP_SLUG>_FEEDBACK_URL): nothing leaves this computer."""

import contextlib
import http.client
import http.server
import json
import threading
import uuid

import pytest

from ymirland import APP_SLUG, __version__, feedback, server

ALLOWED_KEYS = {"origin", "type", "rating", "liked", "disliked", "comment", "email", "name", "client"}


@contextlib.contextmanager
def fake_api(status=201, body=None, headers=None):
    """A stand-in for the feedback API: records each request, answers with ``status``."""
    seen = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802 - http.server's name
            raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            seen.append({"headers": dict(self.headers), "body": json.loads(raw)})
            data = json.dumps(body if body is not None else {"_id": "abc123"}).encode()
            self.send_response(status)
            for name, value in (headers or {}).items():
                self.send_header(name, value)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    httpd = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}/feedbacks", seen
    finally:
        httpd.shutdown()
        httpd.server_close()


def form(**patch):
    base = {"key": str(uuid.uuid4()), "type": "bug", "rating": 4, "name": "Ana", "email": " Ana@Example.com ",
            "comment": "Works well.", "liked": "", "disliked": "", "locale": "pt-BR", "extra": "never sent"}
    base.update(patch)
    return base


def test_relays_only_the_accepted_keys_with_the_idempotency_key():
    f = form()
    with fake_api() as (url, seen):
        assert feedback.send(f, url) == {"status": 201, "id": "abc123"}
    sent = seen[0]
    assert set(sent["body"]) <= ALLOWED_KEYS
    assert sent["body"]["origin"] == APP_SLUG
    assert sent["body"]["email"] == "ana@example.com"
    assert sent["body"]["client"]["appVersion"] == __version__
    assert sent["headers"]["Idempotency-Key"] == f["key"]


@pytest.mark.parametrize(
    ("patch", "code"),
    [({"type": "spam"}, "type"), ({"rating": 0}, "rating"), ({"rating": True}, "rating"), ({"email": "x"}, "email"),
     ({"comment": "", "liked": "", "disliked": ""}, "comment"), ({"comment": "x" * 2001}, "tooLong"),
     ({"key": "not-a-uuid"}, "key")],
)
def test_local_validation_costs_no_request(patch, code):
    with fake_api() as (url, seen):
        with pytest.raises(feedback.FeedbackError) as e:
            feedback.send(form(**patch), url)
    assert e.value.code == code and not seen


@pytest.mark.parametrize(
    ("status", "headers", "code", "local"),
    [(400, None, "rejected", 400), (413, None, "rejected", 400), (429, {"Retry-After": "120"}, "rateLimited", 429),
     (503, None, "server", 502)],
)
def test_api_errors_map_to_local_codes(status, headers, code, local):
    with fake_api(status, {"message": "nope"}, headers) as (url, _):
        with pytest.raises(feedback.FeedbackError) as e:
            feedback.send(form(), url)
    assert (e.value.code, e.value.status) == (code, local)
    if code == "rateLimited":
        assert e.value.retry_after == "120"


def test_offline_is_reported():
    with pytest.raises(feedback.FeedbackError) as e:
        feedback.send(form(), "http://127.0.0.1:9/feedbacks")
    assert e.value.code == "offline"


def test_the_route_relays_through_the_server(tmp_path, monkeypatch):
    s = server.make_server(port=0, home=str(tmp_path / "home"))
    thread = threading.Thread(target=s.serve_forever, daemon=True)
    thread.start()
    try:
        with fake_api() as (url, seen):
            monkeypatch.setenv(feedback.ENV_URL, url)
            conn = http.client.HTTPConnection("127.0.0.1", s.server_address[1], timeout=10)
            conn.request("POST", "/api/feedback", body=json.dumps(form()), headers={"Content-Type": "application/json"})
            r = conn.getresponse()
            assert r.status == 201 and json.loads(r.read())["id"] == "abc123"
            conn.request("POST", "/api/feedback", body=json.dumps(form(rating=9)), headers={"Content-Type": "application/json"})
            r = conn.getresponse()
            assert r.status == 400 and json.loads(r.read())["error"] == "rating"
            conn.close()
        assert len(seen) == 1
    finally:
        s.shutdown()
        s.server_close()
