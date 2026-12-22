"""Sources the user adds (XYZ, WMS), the guard on their addresses, and the fallbacks of elevation and imagery.
Everything answers from a local fake; no test opens a connection to the network."""
import base64
import http.server
import json
import socket
import threading
from io import BytesIO
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request

import numpy as np
import pytest
from PIL import Image

from ymirland import api, custom_sources, geography  # noqa: F401 (api registers the features)
from ymirland.features import Context, FeatureError, run
from ymirland.home import Home
from ymirland.tasks import Cancelled

BOX = dict(south=-23.55, west=-46.68, north=-23.54, east=-46.67)
KEY = "k/secret+1234"
XYZ = dict(name="São Paulo 2020", kind="imagery", service="xyz", url="https://tiles.example.org/{z}/{x}/{y}.png",
           credit="City, CC BY", rights=True)


@pytest.fixture
def ctx(tmp_path):
    h = Home(tmp_path / "home")
    h.ensure()
    return Context(h)


def png(colour, size=256, mode="RGB", form="PNG"):
    buffer = BytesIO()
    (colour if isinstance(colour, Image.Image) else Image.new(mode, (size, size), colour)).save(buffer, form)
    return buffer.getvalue()


def noise(size=256, seed=1, low=100, high=200):
    return Image.fromarray(np.random.default_rng(seed).integers(low, high, (size, size, 3), dtype=np.uint8))


class Net:
    """Stands in for both openers. ``routes``: [(part of the address, bytes, exception or fn(url))]."""

    def __init__(self, monkeypatch, *routes):
        self.routes, self.seen = [*routes, ("terrarium", png((131, 32, 0))), ("eox.at", png((30, 120, 40), form="JPEG"))], []
        monkeypatch.setattr(custom_sources, "guarded_open", self)
        monkeypatch.setattr(geography, "urlopen", self)

    def __call__(self, request, timeout=0):
        url = request.full_url
        self.seen.append(url)
        for part, answer in self.routes:
            if part in url:
                answer = answer(url) if callable(answer) else answer
                if isinstance(answer, Exception):
                    raise answer
                return BytesIO(answer)
        raise AssertionError("unexpected address " + url)




def missing(url):
    return HTTPError(url, 404, "no", {}, None)


def photo_of(out):
    return np.asarray(Image.open(BytesIO(base64.b64decode(out["texture"]))).convert("RGB"), np.float32)


# ---- addresses ----

@pytest.mark.parametrize("url", [
    "https://localhost/{z}/{x}/{y}.png", "http://127.0.0.1:8080/{z}/{x}/{y}", "https://192.168.0.10/{z}/{x}/{y}",
    "https://10.1.2.3/{z}/{x}/{y}", "https://[::1]/{z}/{x}/{y}", "https://[::ffff:127.0.0.1]/{z}/{x}/{y}",
    "https://169.254.169.254/{z}/{x}/{y}", "https://nas/{z}/{x}/{y}", "https://nas.local/{z}/{x}/{y}",
    "file:///C:/{z}/{x}/{y}", "ftp://example.org/{z}/{x}/{y}", "https://u:p@example.org/{z}/{x}/{y}",
    "https://{x}.example.org/{z}/{x}/{y}", "https://example.org/{z}/{x}", "https://example.org/{z}/{x}/{y}/{q}",
    "https://example.org/{z}/{x}/{y}?access_token=abcd", "https://example.org/{z}/{x}/{y}?api_key=abcd",
    "https://example.org/{z}/{x}/{y}#a", "https://example.org/{z}/{x}/{y}?key={key}"])
def test_refused_addresses(ctx, url):
    with pytest.raises(FeatureError):
        run(ctx, "add_source", {**XYZ, "url": url, "test": False})
    assert custom_sources.describe(ctx) == []


@pytest.mark.parametrize("address,ok", [
    ("8.8.8.8", True), ("2606:4700::1111", True), ("127.0.0.1", False), ("10.0.0.1", False), ("172.16.0.1", False),
    ("192.168.1.1", False), ("169.254.169.254", False), ("100.64.0.1", False), ("0.0.0.0", False), ("224.0.0.1", False),
    ("::1", False), ("fe80::1%eth0", False), ("fd00::1", False), ("::ffff:10.0.0.1", False), ("64:ff9b::7f00:1", False),
    ("64:ff9b::808:808", True), ("2002:7f00:1::", False)])
def test_public_addresses(address, ok):
    assert custom_sources.public_address(address) is ok


def test_the_connection_itself_refuses_a_local_server(monkeypatch):
    """A public name that resolves to this computer: the server is there and must not be reached."""
    hits = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            hits.append(self.path)
            self.send_response(200)
            self.end_headers()
    server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_port
    real = socket.getaddrinfo
    monkeypatch.setattr(socket, "getaddrinfo", lambda host, *a, **k: real("127.0.0.1", port, type=socket.SOCK_STREAM))
    try:
        for scheme in ("http", "https"):
            with pytest.raises(FeatureError, match="local network"):
                custom_sources.guarded_open(Request(f"{scheme}://tiles.example.org:{port}/a"), timeout=5)
        assert hits == []
        # The same opener does work once the address counts as public, and a redirect is checked like the first request.
        monkeypatch.setattr(custom_sources, "public_address", lambda a: len(hits) < 1)
        assert custom_sources.guarded_open(Request(f"http://tiles.example.org:{port}/b"), timeout=5).status == 200

        def redirect(self):
            hits.append(self.path)
            self.send_response(302)
            self.send_header("Location", f"http://inside.example.org:{port}/secret")
            self.end_headers()
        Handler.do_GET = redirect
        monkeypatch.setattr(custom_sources, "public_address", lambda a: "/c" not in hits)
        with pytest.raises(FeatureError, match="local network"):
            custom_sources.guarded_open(Request(f"http://tiles.example.org:{port}/c"), timeout=5)
        assert hits == ["/b", "/c"]
    finally:
        server.shutdown()


# ---- adding ----

def test_rights_credit_and_a_person_are_required(ctx, monkeypatch):
    Net(monkeypatch, ("example.org", png(noise())))
    for change in ({"rights": False}, {"credit": " "}):
        with pytest.raises(FeatureError):
            run(ctx, "add_source", {**XYZ, **change})
    for caller in ("mcp", "app"):
        with pytest.raises(FeatureError, match="Only a person"):
            run(Context(ctx.home, caller=caller), "add_source", XYZ)
    assert custom_sources.describe(ctx) == []


def test_a_key_is_sealed_and_never_leaves(ctx, monkeypatch):
    net = Net(monkeypatch, ("example.org", png(noise())))
    out = run(ctx, "add_source", {**XYZ, "url": "https://tiles.example.org/{z}/{x}/{y}?key={key}", "key": KEY})
    assert out["id"] == "custom:sao-paulo-2020" and out["status"] == "ok" and out["preview"]
    assert net.seen[0].endswith("?key=k%2Fsecret%2B1234")
    area = run(ctx, "extract_area", {**BOX, "zoom": 14, "imagery": out["id"]})
    assert area["metadata"]["credits"][0] == "City, CC BY"
    assert area["metadata"]["custom_sources"][0]["host"] == "tiles.example.org"
    said = json.dumps([out, area["metadata"], run(ctx, "list_sources"), run(ctx, "area_sources", BOX)])
    assert KEY not in said and "k%2Fsecret" not in said
    assert run(ctx, "list_sources")["sources"][0]["has_key"] is True
    again = run(ctx, "add_source", {**XYZ, "test": False})
    assert again["id"] == "custom:sao-paulo-2020-2"
    assert run(ctx, "remove_source", {"source": out["id"]})["removed"]
    with pytest.raises(FeatureError, match="no imagery source"):
        run(ctx, "extract_area", {**BOX, "zoom": 14, "imagery": out["id"]})


def test_a_failing_service_is_not_saved_and_is_quoted_without_the_key(ctx, monkeypatch):
    keyed = {**XYZ, "url": "https://tiles.example.org/{z}/{x}/{y}?key={key}", "key": KEY}
    Net(monkeypatch, ("example.org", b"<ServiceException>Layer k%2Fsecret%2B1234 unknown</ServiceException>"))
    with pytest.raises(FeatureError, match="did not send an image: Layer … unknown"):
        run(ctx, "add_source", keyed)
    Net(monkeypatch, ("example.org", lambda u: HTTPError(u, 403, "no", {}, None)))
    with pytest.raises(FeatureError, match="refused its key"):
        run(ctx, "add_source", keyed)
    Net(monkeypatch, ("example.org", missing))
    assert run(ctx, "add_source", XYZ)["status"] == "empty"  # it answers: fine, just not here
    assert len(custom_sources.describe(ctx)) == 1


# ---- using ----

def test_tiles_missing_or_transparent_are_filled_from_sentinel(ctx, monkeypatch):
    half = np.zeros((256, 256, 4), np.uint8)
    half[:, 128:] = (200, 40, 40, 255)
    x0, y0 = (int(v) for v in geography.tilexy(BOX["north"], BOX["west"], 15))
    tiles = {f"/15/{x0}/{y0}": png(Image.fromarray(half))}
    Net(monkeypatch, ("example.org", lambda u: next((v for k, v in tiles.items() if k in u), None) or missing(u)))
    source = run(ctx, "add_source", {**XYZ, "test": False})["id"]
    out = geography.extract(ctx, **BOX, zoom=15, imagery=source)
    photo = photo_of(out)
    left, top = (v % 1*256 for v in geography.tilexy(BOX["north"], BOX["west"], 15))
    row = photo[2]
    assert row[int(max(140-left, 2)) if left < 140 else 3][0] > 150  # the service's red
    assert photo[-3, -3][1] > 90 > photo[-3, -3][0]  # Sentinel's green past its coverage
    assert out["metadata"]["credits"][:2] == ["City, CC BY", geography.CREDIT]
    tiles.clear()
    geography.prune_cache(ctx, 0)
    with pytest.raises(FeatureError, match="has no image for this area"):
        geography.extract(ctx, **BOX, zoom=15, imagery=source)


def test_past_its_last_zoom_a_source_is_enlarged_in_place(ctx, monkeypatch):
    ramp = np.zeros((256, 256, 3), np.uint8)
    ramp[..., 0], ramp[..., 1] = np.arange(256)[None, :], np.arange(256)[:, None]
    net = Net(monkeypatch, ("example.org", png(Image.fromarray(ramp))))
    source = run(ctx, "add_source", {**XYZ, "max_zoom": 13, "test": False})["id"]
    out = geography.extract(ctx, **BOX, zoom=15, imagery=source, imagery_detail=1)
    assert {u.split("/")[3] for u in net.seen if "example.org" in u} == {"13"}
    photo = photo_of(out)
    x, y = geography.tilexy(BOX["north"], BOX["west"], 13)
    assert np.allclose(photo[4, 4, :2], (x % 1*256, y % 1*256), atol=4)
    x, y = geography.tilexy(BOX["south"], BOX["east"], 13)
    assert np.allclose(photo[-4, -4, :2], (x % 1*256, y % 1*256), atol=4)


def test_wms_photo_and_wms_heights(ctx, monkeypatch):
    from .test_keys import geotiff
    seen = []

    def answer(url):
        query = {k.upper(): v[0] for k, v in parse_qs(urlsplit(url).query).items()}
        seen.append(query)
        if query["FORMAT"] != "image/tiff":
            return png(noise(int(query["WIDTH"])), form="JPEG")
        south, west, north, east = map(float, query["BBOX"].split(","))  # 1.3.0: latitude first
        w, h = int(query["WIDTH"]), int(query["HEIGHT"])
        return geotiff(np.tile(np.linspace(700, 800, w, dtype=np.float32), (h, 1)), west, north, (east-west)/w)
    Net(monkeypatch, ("example.org", answer))
    base = dict(service="wms", credit="Agency", rights=True, lat=-23.545, lon=-46.675)
    image = run(ctx, "add_source", dict(base, name="Photo", kind="imagery", layer="orto 2020", version="1.1.1",
                                        url="https://maps.example.org/wms?map=/a.map&SERVICE=WMS&REQUEST=GetCapabilities"))
    assert seen[0]["LAYERS"] == "orto 2020" and seen[0]["SRS"] == "EPSG:3857" and seen[0]["MAP"] == "/a.map"
    assert seen[0]["REQUEST"] == "GetMap"
    relief = run(ctx, "add_source", dict(base, name="Relief", kind="elevation", layer="dem", url="https://maps.example.org/wms"))
    assert relief["status"] == "ok" and 690 < relief["min_m"] < relief["max_m"] < 810
    out = geography.extract(ctx, **BOX, zoom=14, imagery=image["id"], elevation=relief["id"])
    assert 700 <= out["min_m"] < out["max_m"] <= 800
    assert out["metadata"]["sources"]["elevation"] == "custom:relief"
    assert [c for c in out["metadata"]["credits"]][:1] == ["Agency"]
    with pytest.raises(FeatureError, match="no elevation source"):  # an image source is not a relief source
        geography.extract(ctx, **BOX, zoom=14, elevation=image["id"])


@pytest.mark.parametrize("encoding,colour", [("terrarium", (131, 32, 0)), ("terrain_rgb", (1, 165, 224))])
def test_height_tiles_reach_terrarium_without_a_step(ctx, monkeypatch, encoding, colour):
    """800 m from the source where it has tiles, 500 m from Terrarium past them."""
    x0 = int(geography.tilexy(BOX["north"], BOX["west"], 15)[0])
    net = Net(monkeypatch, ("example.org", lambda u: png(colour) if f"/15/{x0}/" in u else missing(u)))
    net.routes[1] = ("terrarium", png((129, 244, 0)))
    source = run(ctx, "add_source", {**XYZ, "kind": "elevation", "encoding": encoding, "max_zoom": 15, "test": False})["id"]
    heights, credits = geography._elevation(ctx, source, 15, x0, 18550, 2, 1)
    assert np.allclose(heights[:, :200], 800, atol=.1) and np.allclose(heights[:, 256:], 500, atol=.1)
    assert np.abs(np.diff(heights, axis=1)).max() < 60  # spread over the last pixels, not one 300 m cliff
    assert credits == ["City, CC BY", geography.ELEVATION["terrarium"]]


# ---- fallbacks ----

def test_elevation_and_imagery_fall_back_in_order_and_say_so(ctx, monkeypatch):
    from ymirland import copernicus, sentinel
    down = lambda u: URLError("down")  # noqa: E731
    net = Net(monkeypatch)
    net.routes = [("terrarium", down), ("eox.at", down)]
    monkeypatch.setattr(copernicus, "heights", lambda c, lats, lons: (np.full((lats.size, lons.size), 740, np.float32),
                                                                      {"models_m": [30]}))
    monkeypatch.setattr(sentinel, "photo", lambda c, lats, lons: (np.full((lats.size, lons.size, 3), 90, np.uint8),
                                                                  {"years": ["2024"]}))
    meta = run(ctx, "extract_area", {**BOX, "zoom": 15, "imagery_detail": 1})["metadata"]
    assert meta["sources"] == {"elevation": "copernicus", "imagery": "sentinel2", "imagery_detail": 1}
    assert [f["source"] for f in meta["elevation_failures"]+meta["imagery_failures"]] == ["terrarium", "eox"]
    assert "Copernicus Sentinel data 2024" in meta["credits"][0] and not any("Terrain Tiles" in c for c in meta["credits"])
    # None in reserve: the source's own error, as before.
    with pytest.raises(FeatureError, match="down"):
        run(ctx, "extract_area", {**BOX, "zoom": 14, "elevation_fallbacks": []})
    monkeypatch.setattr(sentinel, "photo", lambda *a: (_ for _ in ()).throw(ValueError("odd answer")))
    with pytest.raises(FeatureError, match="No imagery source answered. eox: .*down.* sentinel2: odd answer"):
        run(ctx, "extract_area", {**BOX, "zoom": 14})


def test_a_working_source_records_no_failure_and_unknown_ids_are_errors(ctx, monkeypatch):
    Net(monkeypatch)
    meta = run(ctx, "extract_area", {**BOX, "zoom": 14})["metadata"]
    assert not any("failures" in k for k in meta) and "custom_sources" not in meta
    for bad in ({"elevation": "mars"}, {"imagery_fallbacks": ["custom:gone"]}, {"elevation_fallbacks": ["eox"]}):
        with pytest.raises(FeatureError):
            run(ctx, "extract_area", {**BOX, "zoom": 14, **bad})


def test_cancel_is_not_one_more_failed_source(ctx, monkeypatch):
    net = Net(monkeypatch)

    def cancel(url):
        ctx.task.cancel()
        return URLError("down")
    net.routes = [("terrarium", cancel)]
    with pytest.raises(Cancelled):
        run(ctx, "extract_area", {**BOX, "zoom": 14})
    assert all("terrarium" in u for u in net.seen)


def test_too_much_detail_is_the_users_to_correct_but_a_fallback_gives_less(ctx, monkeypatch):
    net = Net(monkeypatch, ("example.org", missing))
    wide = {**BOX, "north": -23.52, "zoom": 14, "imagery_detail": 3}  # 2 x 1 tiles or more, 64 parts each
    with pytest.raises(FeatureError, match="maximum 64"):
        run(ctx, "extract_area", wide)
    source = run(ctx, "add_source", {**XYZ, "max_zoom": 14, "test": False})["id"]
    out = run(ctx, "extract_area", {**wide, "imagery": source})  # nothing there: EOX stands in, with fewer tiles
    assert out["metadata"]["sources"]["imagery"] == "eox"
    assert photo_of(out).shape[1] == 8*out["metadata"]["width"]
    assert sum("eox.at" in u for u in net.seen) <= 64 + 4
