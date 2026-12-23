"""API keys: saved sealed, never returned, tested against a local fake of each provider, used by the optional sources."""
import base64
import json
import sys
from io import BytesIO
from urllib.error import HTTPError

import numpy as np
import pytest
from PIL import Image
from PIL.TiffImagePlugin import ImageFileDirectory_v2

from ymirland import api, geography, keys  # noqa: F401 (api registers the features)
from ymirland.features import Context, FeatureError, run
from ymirland.home import Home

KEY = "abcd-efgh-1234-WXYZ"


@pytest.fixture
def ctx(tmp_path, monkeypatch):
    for p in keys.PROVIDERS:
        monkeypatch.delenv("YMIRLAND_KEY_" + p.upper(), raising=False)
    h = Home(tmp_path / "home")
    h.ensure()
    return Context(h)


class Answer:
    def __init__(self, body=b"{}"):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self, n=-1):
        return self.body


def opener(code=200, body=b'{"data":{"limit_remaining":3.5}}'):
    seen = []

    def open_(request, timeout=0):
        seen.append(request)
        if code != 200:
            raise HTTPError(request.full_url, code, "no", {}, None)
        return Answer(body)
    open_.seen = seen
    return open_


def test_saved_key_is_sealed_and_never_listed(ctx):
    out = keys.save(ctx, "openrouter", KEY, opener=opener())
    assert out["status"] == "ok" and "3.50" in out["message"]
    file = ctx.home.config / "keys.json"
    if sys.platform == "win32":
        assert KEY not in file.read_text("utf-8")
    else:  # no DPAPI here: the file belongs to the user alone
        assert file.stat().st_mode & 0o777 == 0o600
    assert KEY not in json.dumps(out)
    row = next(r for r in out["keys"] if r["provider"] == "openrouter")
    assert row["hint"] == "••••WXYZ" and row["source"] == "saved" and row["status"] == "ok"
    assert keys.get(ctx, "openrouter") == KEY
    listed = run(ctx, "list_keys")
    assert KEY not in json.dumps(listed)


def test_refused_key_is_not_saved(ctx):
    with pytest.raises(FeatureError, match="refused"):
        keys.save(ctx, "maptiler", KEY, opener=opener(403))
    assert not keys.has(ctx, "maptiler")


def test_unreachable_provider_saves_with_error_status(ctx):
    def down(request, timeout=0):
        raise OSError("offline")
    out = keys.save(ctx, "maptiler", KEY, opener=down)
    assert out["status"] == "error" and keys.has(ctx, "maptiler")


def test_test_and_delete(ctx):
    keys.save(ctx, "maptiler", KEY, test=False)
    out = keys.test(ctx, "maptiler", opener=opener(401))
    assert out["status"] == "invalid"
    assert next(r for r in out["keys"] if r["provider"] == "maptiler")["status"] == "invalid"
    assert keys.delete(ctx, "maptiler")["removed"]
    with pytest.raises(FeatureError, match="No MapTiler key"):
        keys.get(ctx, "maptiler")


def test_environment_key_wins_and_is_not_written(ctx, monkeypatch):
    monkeypatch.setenv("YMIRLAND_KEY_MAPTILER", "env-key-5678")
    assert keys.get(ctx, "maptiler") == "env-key-5678"
    row = next(r for r in keys.describe(ctx) if r["provider"] == "maptiler")
    assert row["source"] == "env" and row["hint"] == "••••5678"
    assert not (ctx.home.config / "keys.json").exists()


def test_probe_requests_carry_the_key_only_where_needed():
    seen = opener()
    keys._probe("openrouter", KEY, seen)
    assert seen.seen[0].get_header("Authorization") == "Bearer " + KEY
    tif = opener(body=b"II*\x00")
    assert keys._probe("opentopography", KEY, tif)[0] == "ok"
    assert keys._probe("opentopography", KEY, opener(body=b"<html>"))[0] == "error"


def test_terrain_rgb_decoding():
    rgb = np.array([[[1, 134, 160]]], np.uint8)  # 100000 + 34464 + 160 -> 0 m
    assert abs(geography.terrain_rgb(rgb)[0, 0]) < 1e-3
    assert geography.shrink(np.ones((512, 512), np.float32)).shape == (256, 256)


def geotiff(heights, west, north, step):
    tags = ImageFileDirectory_v2()
    tags[33550] = (step, step, 0.0)
    tags[33922] = (0.0, 0.0, 0.0, west, north, 0.0)
    tags.tagtype[33550] = tags.tagtype[33922] = 12  # DOUBLE
    buffer = BytesIO()
    Image.fromarray(heights.astype(np.float32)).save(buffer, "TIFF", tiffinfo=tags)
    return buffer.getvalue()


def test_geotiff_resampling_follows_longitude():
    lons = np.linspace(0, 1, 100)
    grid = geography.geotiff_grid(geotiff(np.tile(lons * 1000, (50, 1)), 0, 1, 0.01))
    out = geography.resample_geographic(grid, np.array([0.5, 0.25]), np.array([0.105, 0.505]))
    assert out.shape == (2, 2)
    # Pixel-is-area: longitude 0.105 is the centre of column 10, 0.505 of column 50.
    assert np.allclose(out[0], [10 / 99 * 1000, 50 / 99 * 1000], atol=.01)
    assert np.allclose(out[1], out[0])
    with pytest.raises(FeatureError, match="georeference"):
        buffer = BytesIO()
        Image.fromarray(np.zeros((4, 4), np.float32)).save(buffer, "TIFF")
        geography.geotiff_grid(buffer.getvalue())


def test_extract_with_keyed_sources(ctx, monkeypatch):
    monkeypatch.setenv("YMIRLAND_KEY_MAPTILER", "env-key-5678")
    urls = []

    def fake(ctx_, url, body=None, ttl=0, secret="", limit=0):
        urls.append((url, secret))
        buffer = BytesIO()
        if "terrain-rgb" in url:
            Image.new("RGB", (512, 512), (1, 134, 160 + 50)).save(buffer, "WEBP", lossless=True)
        else:
            Image.new("RGB", (512, 512), (40, 90, 30)).save(buffer, "JPEG")
        return buffer.getvalue()

    monkeypatch.setattr(geography, "fetch", fake)
    out = geography.extract(ctx, 52.48, 13.24, 52.49, 13.26, zoom=14, elevation="maptiler", imagery="maptiler",
                            imagery_detail=1)
    assert all(secret == "env-key-5678" for _, secret in urls)
    assert abs(out["min_m"] - 5) < .01 and abs(out["max_m"] - 5) < .01
    texture = Image.open(BytesIO(__import__("base64").b64decode(out["texture"])))
    assert texture.width == 2 * out["metadata"]["width"]
    assert out["metadata"]["sources"] == {"elevation": "maptiler", "imagery": "maptiler", "imagery_detail": 1}
    assert out["metadata"]["credits"][0].startswith("© MapTiler")
    with pytest.raises(FeatureError, match="maximum 64"):
        geography.extract(ctx, 52.4, 13.2, 52.5, 13.4, zoom=12, imagery_detail=3)


def test_generate_texture_tiles_and_writes_maps(ctx, monkeypatch):
    import base64 as b64
    from ymirland import ai_textures
    monkeypatch.setenv("YMIRLAND_KEY_OPENROUTER", "or-key-12345678")
    # A diagonal ramp: the source jumps from dark to bright across the wrap, a seamless tile must not.
    ramp = np.add.outer(np.linspace(0, 120, 300), np.linspace(0, 120, 400))
    picture = BytesIO()
    Image.fromarray(np.repeat(ramp[..., None], 3, 2).astype(np.uint8)).save(picture, "PNG")
    sent = []

    def fake(request, timeout=0):
        sent.append(request)
        return Answer(json.dumps({"data": [{"b64_json": b64.b64encode(picture.getvalue()).decode()}]}).encode())

    out = ai_textures.generate(ctx, "road_test", "wet cobblestone", size=512, opener=fake)
    body = json.loads(sent[0].data)
    assert sent[0].full_url == ai_textures.ENDPOINT and sent[0].get_header("Authorization") == "Bearer or-key-12345678"
    assert "wet cobblestone" in body["prompt"] and body["model"] == ai_textures.MODEL
    folder = ctx.home.path / "textures" / "road_test"
    albedo = np.asarray(Image.open(folder / "albedo.png"), np.float32)
    assert albedo.shape == (512, 512, 3) and out["files"] == ["albedo.png", "normal.png"]
    across = np.abs(albedo[0] - albedo[-1]).mean() + np.abs(albedo[:, 0] - albedo[:, -1]).mean()
    assert across < 2  # the ramp alone would jump about 200 levels across the wrap
    normal = np.asarray(Image.open(folder / "normal.png"), np.float32) / 255
    assert normal.shape == (512, 512, 3) and normal[..., 2].min() > .5
    assert "or-key" not in (folder / "source.json").read_text("utf-8")
    with pytest.raises(FeatureError, match="refused"):
        ai_textures.generate(ctx, "road_test", "x", opener=opener(401))
    with pytest.raises(FeatureError, match="Texture key"):
        ai_textures.generate(ctx, "Bad Name", "x", opener=fake)


def test_usgs_3dep_elevation_without_a_key(ctx, monkeypatch):
    urls = []

    def fake(ctx_, url, body=None, ttl=0, secret="", limit=0, timeout=25):
        urls.append(url)
        if "3DEPElevation" in url:
            query = dict(part.split("=", 1) for part in url.split("?", 1)[1].split("&"))
            w, s, e, n = (float(v) for v in query["bbox"].replace("%2C", ",").split(","))
            columns = int(query["size"].replace("%2C", ",").split(",")[0])
            heights = np.tile(np.linspace(100, 200, columns), (columns, 1))
            heights[:, :4] = -3.4e38  # NoData at the coast
            return geotiff(heights, w, n, (e - w) / columns)
        buffer = BytesIO()
        Image.new("RGB", (256, 256), (40, 90, 30)).save(buffer, "JPEG")
        return buffer.getvalue()

    monkeypatch.setattr(geography, "fetch", fake)
    out = geography.extract(ctx, 37.748, -122.452, 37.756, -122.442, zoom=16, elevation="usgs3dep")
    assert any("3DEPElevation" in url and "pixelType=F32" in url for url in urls)
    assert not any("terrarium" in url for url in urls)
    assert out["min_m"] >= 0 and 150 < out["max_m"] <= 200
    assert any("USGS" in c for c in out["metadata"]["credits"])
    with pytest.raises(FeatureError, match="above 17"):
        geography.extract(ctx, 37.748, -122.452, 37.749, -122.451, zoom=18, elevation="usgs3dep")
    with pytest.raises(FeatureError, match="above 15"):
        geography.extract(ctx, 37.748, -122.452, 37.749, -122.451, zoom=16, elevation="terrarium")

    def empty(ctx_, url, body=None, ttl=0, secret="", limit=0, timeout=25):
        if "3DEPElevation" in url:
            return geotiff(np.full((8, 8), -3.4e38), -1, 1, .25)
        return fake(ctx_, url)

    monkeypatch.setattr(geography, "fetch", empty)
    with pytest.raises(FeatureError, match="United States only"):
        geography.extract(ctx, 52.50, 13.38, 52.505, 13.388, zoom=15, elevation="usgs3dep")


def test_fetch_retries_a_reset_connection(ctx, monkeypatch):
    from urllib.error import URLError
    calls = []

    class Response(BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def flaky(request, timeout=0):
        calls.append(request.full_url)
        if len(calls) < 3:
            raise URLError(ConnectionResetError(10054, "reset"))
        return Response(b"tile")

    monkeypatch.setattr(geography, "urlopen", flaky)
    monkeypatch.setattr(ctx.task, "wait", lambda s: None)
    assert geography.fetch(ctx, "https://tiles.example/1.png") == b"tile"
    assert len(calls) == 3
    calls.clear()

    def refused(request, timeout=0):
        calls.append(1)
        raise URLError("name not resolved")

    monkeypatch.setattr(geography, "urlopen", refused)
    with pytest.raises(URLError):
        geography.fetch(ctx, "https://tiles.example/2.png")
    assert len(calls) == 1


def test_naip_imagery_without_a_key(ctx, monkeypatch):
    urls = []

    def fake(ctx_, url, body=None, ttl=0, secret="", limit=0, timeout=25):
        urls.append(url)
        buffer = BytesIO()
        if "USGSNAIPImagery" in url:
            size = int(url.split("size=")[1].split("%2C")[0])
            Image.new("RGB", (size, size), (120, 130, 110)).save(buffer, "JPEG")
        else:
            Image.new("RGB", (256, 256), (128, 2, 0)).save(buffer, "PNG")  # flat Terrarium
        return buffer.getvalue()

    monkeypatch.setattr(geography, "fetch", fake)
    out = geography.extract(ctx, 37.748, -122.452, 37.756, -122.442, zoom=15, imagery="naip", imagery_detail=2)
    naip = [u for u in urls if "USGSNAIPImagery" in u]
    assert naip and all("size=1024%2C1024" in u and "bboxSR=3857" in u for u in naip)
    assert not any("eox" in u for u in urls)
    assert out["metadata"]["credits"][0].startswith("USDA National Agriculture Imagery Program")
    texture = Image.open(BytesIO(base64.b64decode(out["texture"])))
    assert texture.size == (out["metadata"]["width"]*4, out["metadata"]["height"]*4)
    with pytest.raises(FeatureError, match="above 19"):
        geography.extract(ctx, 37.748, -122.452, 37.749, -122.451, zoom=15, imagery="naip", imagery_detail=5)

    def black(ctx_, url, body=None, ttl=0, secret="", limit=0, timeout=25):
        if "USGSNAIPImagery" in url:
            buffer = BytesIO()
            Image.new("RGB", (256, 256)).save(buffer, "JPEG")
            return buffer.getvalue()
        return fake(ctx_, url)

    monkeypatch.setattr(geography, "fetch", black)
    with pytest.raises(FeatureError, match="United States only"):
        geography.extract(ctx, 52.50, 13.38, 52.505, 13.388, zoom=15, imagery="naip")


def test_fill_holes_follows_the_ground_around():
    heights = np.tile(np.linspace(0, 63, 64, dtype=np.float32), (64, 1))
    valid = np.ones_like(heights, bool)
    valid[20:30, 20:30] = False  # a building footprint
    filled = geography.fill_holes(np.where(valid, heights, 3.4e38).astype(np.float32), valid)
    assert np.abs(filled[20:30, 20:30] - heights[20:30, 20:30]).max() < 8
    np.testing.assert_array_equal(filled[valid], heights[valid])
    values = heights.copy()
    values[20:30, 20:30] = 3.4e38
    grid = geography.geotiff_grid(geotiff(values, 5.0, 52.0, .001))
    assert grid[0].max() < 64


def test_ahn_elevation_without_a_key(ctx, monkeypatch):
    urls = []

    def fake(ctx_, url, body=None, ttl=0, secret="", limit=0, timeout=25):
        urls.append(url)
        if "pdok.nl" in url:
            from urllib.parse import parse_qs, urlparse
            query = parse_qs(urlparse(url).query)
            lat = [float(v) for v in query["subset"][0][4:-1].split(",")]
            lon = [float(v) for v in query["subset"][1][5:-1].split(",")]
            size = int(query["scalesize"][0].split("(")[1].split(")")[0])
            heights = np.tile(np.linspace(40, 110, size, dtype=np.float32), (size, 1))
            heights[size//3:size//2, size//3:size//2] = 3.4e38  # under a building
            return geotiff(heights, lon[0], lat[1], (lon[1] - lon[0]) / size)
        buffer = BytesIO()
        Image.new("RGB", (256, 256), (40, 90, 30)).save(buffer, "JPEG")
        return buffer.getvalue()

    monkeypatch.setattr(geography, "fetch", fake)
    out = geography.extract(ctx, 50.850, 5.690, 50.855, 5.698, zoom=16, elevation="ahn")
    assert any("coverageId=dtm_05m" in u and "EPSG%2F0%2F4326" in u for u in urls)
    assert 39 < out["min_m"] and out["max_m"] < 111
    assert any("AHN" in c for c in out["metadata"]["credits"])

    def empty(ctx_, url, body=None, ttl=0, secret="", limit=0, timeout=25):
        if "pdok.nl" in url:
            return geotiff(np.full((8, 8), 3.4e38), 4, 51, .001)
        return fake(ctx_, url)

    monkeypatch.setattr(geography, "fetch", empty)
    with pytest.raises(FeatureError, match="Netherlands only"):
        geography.extract(ctx, 50.80, 4.35, 50.805, 4.358, zoom=15, elevation="ahn")


def test_ign_elevation_without_a_key(ctx, monkeypatch):
    urls = []

    def fake(ctx_, url, body=None, ttl=0, secret="", limit=0, timeout=25):
        urls.append(url)
        if "geopf.fr" in url:
            from urllib.parse import parse_qs, urlparse
            query = {k: v[0] for k, v in parse_qs(urlparse(url).query, keep_blank_values=True).items()}
            s, w, n, e = (float(v) for v in query["BBOX"].split(","))
            size = int(query["WIDTH"])
            heights = np.tile(np.linspace(1000, 1400, size, dtype=np.float32)[:, None], (1, size))
            heights[:3] = -99999  # past the border
            return geotiff(heights, w, n, (e - w) / size)
        buffer = BytesIO()
        Image.new("RGB", (256, 256), (40, 90, 30)).save(buffer, "JPEG")
        return buffer.getvalue()

    monkeypatch.setattr(geography, "fetch", fake)
    out = geography.extract(ctx, 45.830, 6.860, 45.840, 6.876, zoom=15, elevation="ign")
    assert any("ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES" in u and "CRS=EPSG%3A4326" in u for u in urls)
    assert 999 < out["min_m"] and out["max_m"] < 1401
    assert any("IGN" in c for c in out["metadata"]["credits"])

    def empty(ctx_, url, body=None, ttl=0, secret="", limit=0, timeout=25):
        if "geopf.fr" in url:
            return geotiff(np.full((8, 8), -99999.0), 4, 51, .001)
        return fake(ctx_, url)

    monkeypatch.setattr(geography, "fetch", empty)
    with pytest.raises(FeatureError, match="France only"):
        geography.extract(ctx, 50.80, 4.35, 50.805, 4.358, zoom=15, elevation="ign")


def test_destair_turns_repeated_rows_into_ramps():
    coarse = np.linspace(0, 40, 9, dtype=np.float32)
    enlarged = np.repeat(np.repeat(coarse[:, None], 5, axis=0), 45, axis=1)  # 5 m model sent at 1 m
    smooth = geography.destair(enlarged)
    steps = np.diff(smooth[:, 0])
    assert steps[5:-5].min() > .85 and steps[5:-5].max() < 1.15  # a ramp, no terraces (steps were 0 or 5)
    assert abs(smooth[22, 0] - enlarged[22, 0]) < .5
    varied = np.random.default_rng(1).normal(size=(32, 32)).astype(np.float32)
    np.testing.assert_array_equal(geography.destair(varied), varied)


def test_nrw_elevation_and_wcs_refusal(ctx, monkeypatch):
    from urllib.error import HTTPError as Refused
    urls = []

    def fake(ctx_, url, body=None, ttl=0, secret="", limit=0, timeout=25):
        urls.append(url)
        if "wcs.nrw.de" in url:
            from urllib.parse import parse_qs, urlparse
            query = parse_qs(urlparse(url).query)
            lat = [float(v) for v in query["SUBSET"][0][4:-1].split(",")]
            lon = [float(v) for v in query["SUBSET"][1][5:-1].split(",")]
            if lat[0] < 50:
                raise Refused(url, 400, "Bad Request", {}, None)
            size = int(query["SCALESIZE"][0].split("(")[1].split(")")[0])
            return geotiff(np.tile(np.linspace(39, 56, size, dtype=np.float32), (size, 1)), lon[0], lat[1], (lon[1]-lon[0])/size)
        buffer = BytesIO()
        Image.new("RGB", (256, 256), (40, 90, 30)).save(buffer, "JPEG")
        return buffer.getvalue()

    monkeypatch.setattr(geography, "fetch", fake)
    out = geography.extract(ctx, 50.93, 6.95, 50.94, 6.966, zoom=16, elevation="nrw")
    assert any("COVERAGEID=nw_dgm" in u for u in urls)
    assert 38 < out["min_m"] and out["max_m"] < 57
    assert any("Geobasis NRW" in c for c in out["metadata"]["credits"])
    with pytest.raises(FeatureError, match="North Rhine-Westphalia only"):
        geography.extract(ctx, 48.13, 11.57, 48.14, 11.586, zoom=15, elevation="nrw")


@pytest.mark.parametrize("imagery,host,credit", [("pdok", "pdok.nl", "PDOK"), ("ign_ortho", "geopf.fr", "IGN BD ORTHO"),
                                                 ("nrw_dop", "wms.nrw.de", "Geobasis NRW")])
def test_wms_orthophotos_without_a_key(ctx, monkeypatch, imagery, host, credit):
    urls = []

    def fake(ctx_, url, body=None, ttl=0, secret="", limit=0, timeout=25):
        urls.append(url)
        buffer = BytesIO()
        if host in url:
            from urllib.parse import parse_qs, urlparse
            size = int(parse_qs(urlparse(url).query)["WIDTH"][0])
            noise = np.random.default_rng(len(urls)).integers(0, 255, (size, size, 3), dtype=np.uint8)
            Image.fromarray(noise).save(buffer, "JPEG")
        else:
            Image.new("RGB", (256, 256), (128, 2, 0)).save(buffer, "PNG")
        return buffer.getvalue()

    monkeypatch.setattr(geography, "fetch", fake)
    out = geography.extract(ctx, 50.830, 5.680, 50.835, 5.688, zoom=15, imagery=imagery, imagery_detail=1)
    wms = [u for u in urls if host in u]
    assert wms and all("CRS=EPSG%3A3857" in u and "WIDTH=512" in u for u in wms)
    assert credit in out["metadata"]["credits"][0]

    def white(ctx_, url, body=None, ttl=0, secret="", limit=0, timeout=25):
        if host in url:
            buffer = BytesIO()
            Image.new("RGB", (256, 256), (255, 255, 255)).save(buffer, "JPEG")
            return buffer.getvalue()
        return fake(ctx_, url)

    monkeypatch.setattr(geography, "fetch", white)
    with pytest.raises(FeatureError, match="only, and this area has no photos"):
        geography.extract(ctx, 40.0, -3.70, 40.005, -3.692, zoom=15, imagery=imagery)


def test_fetch_retries_a_broken_tls_handshake(ctx, monkeypatch):
    import ssl
    from urllib.error import URLError
    calls = []

    class Response(BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def flaky(request, timeout=0):
        calls.append(1)
        if len(calls) == 1:
            raise URLError(ssl.SSLEOFError(8, "EOF occurred in violation of protocol"))
        return Response(b"photo")

    monkeypatch.setattr(geography, "urlopen", flaky)
    monkeypatch.setattr(ctx.task, "wait", lambda s: None)
    assert geography.fetch(ctx, "https://photos.example/1.jpg") == b"photo" and len(calls) == 2


def test_utm_zone_32():
    assert np.allclose(geography.utm(np.float64(0), np.float64(9), 32), (500000, 0), atol=.01)
    east, north = geography.utm(np.float64(48.137154), np.float64(11.576124), 32)  # Marienplatz, Munich
    assert abs(east - 691650) < 2 and abs(north - 5334754) < 2


def test_bavaria_dgm1_tiles_with_terrarium_past_the_border(ctx, monkeypatch):
    from urllib.error import HTTPError as Missing
    urls = []

    def tile(te, tn, nodata=False):
        rows, cols = np.mgrid[0:1000, 0:1000]
        heights = (500 + .01*(te*1000 + cols - 691000) + .01*(tn*1000 + 999 - rows - 5333000)).astype(np.float32)
        tags = ImageFileDirectory_v2()
        tags[33550] = (1.0, 1.0, 0.0)
        tags[33922] = (0.0, 0.0, 0.0, te*1000.0, tn*1000.0 + 1000, 0.0)
        tags.tagtype[33550] = tags.tagtype[33922] = 12
        if nodata:
            heights[:, 500:] = -9999
            tags[42113] = "-9999"
            tags.tagtype[42113] = 2  # ASCII
        buffer = BytesIO()
        Image.fromarray(heights).save(buffer, "TIFF", tiffinfo=tags)
        return buffer.getvalue()

    def fake(ctx_, url, body=None, ttl=0, secret="", limit=0, timeout=25, missing=(), nodata_at=None):
        urls.append(url)
        buffer = BytesIO()
        if "bayernwolke" in url:
            te, tn = (int(v) for v in url.rsplit("/", 1)[1][:-4].split("_"))
            if missing == "all" or (te, tn) in missing:
                raise Missing(url, 404, "Not Found", {}, None)
            return tile(te, tn, (te, tn) == nodata_at)
        if "terrarium" in url:
            Image.new("RGB", (256, 256), (131, 32, 0)).save(buffer, "PNG")  # 800 m
            return buffer.getvalue()
        Image.new("RGB", (256, 256), (40, 90, 30)).save(buffer, "JPEG")
        return buffer.getvalue()

    box = (48.130, 11.570, 48.135, 11.578)
    monkeypatch.setattr(geography, "fetch", fake)
    out = geography.extract(ctx, *box, zoom=16, elevation="bavaria")
    assert any("download1.bayernwolke.de/a/dgm/dgm1/691_5333.tif" in u for u in urls)
    assert not any("terrarium" in u for u in urls)
    assert 495 < out["min_m"] and out["max_m"] < 530
    assert any("DGM1" in c for c in out["metadata"]["credits"])

    # Past the border (a missing tile, or nodata inside one): Terrarium fills in, and is credited.
    for kwargs in ({"missing": [(691, 5334)]}, {"nodata_at": (691, 5333)}):
        urls.clear()
        monkeypatch.setattr(geography, "fetch", lambda *a, kw=kwargs, **k: fake(*a, **k, **kw))
        out = geography.extract(ctx, *box, zoom=16, elevation="bavaria")
        assert any("terrarium/15/" in u for u in urls)
        assert out["max_m"] > 790 and out["min_m"] < 530
        assert any("Mapzen" in c for c in out["metadata"]["credits"])

    monkeypatch.setattr(geography, "fetch", lambda *a, **k: fake(*a, **k, missing="all"))
    with pytest.raises(FeatureError, match="Bavaria only"):
        geography.extract(ctx, *box, zoom=16, elevation="bavaria")
    with pytest.raises(FeatureError, match="25 km"):
        geography.extract(ctx, 48.0, 11.5, 48.05, 11.6, zoom=13, elevation="bavaria")


def test_orthophoto_border_filled_from_sentinel(ctx, monkeypatch):
    from urllib.parse import parse_qs, urlparse
    urls = []

    def fake(ctx_, url, body=None, ttl=0, secret="", limit=0, timeout=25):
        urls.append(url)
        buffer = BytesIO()
        if "geoservices.bayern.de" in url:
            query = parse_qs(urlparse(url).query)
            size = int(query["WIDTH"][0])
            if query["FORMAT"][0] == "image/png":  # mask: west half outside Bavaria
                alpha = np.zeros((size, size), np.uint8)
                alpha[:, size//2:] = 255
                Image.fromarray(np.dstack([alpha]*4)).save(buffer, "PNG")
            else:
                photo = np.full((size, size, 3), 255, np.uint8)
                photo[:, size//2:] = np.random.default_rng(len(urls)).integers(60, 200, (size, size - size//2, 3))
                Image.fromarray(photo).save(buffer, "JPEG", quality=95)
            return buffer.getvalue()
        if "eox.at" in url:
            Image.new("RGB", (256, 256), (30, 120, 40)).save(buffer, "JPEG")
            return buffer.getvalue()
        Image.new("RGB", (256, 256), (131, 32, 0)).save(buffer, "PNG")  # terrarium, 800 m
        return buffer.getvalue()

    monkeypatch.setattr(geography, "fetch", fake)
    out = geography.extract(ctx, 47.416, 10.978, 47.42, 10.984, zoom=15, imagery="bavaria_dop", imagery_detail=1)
    assert any("LAYERS=by_dop40c" in u and "TRANSPARENT=TRUE" in u for u in urls)
    photo = np.asarray(Image.open(BytesIO(base64.b64decode(out["texture"]))).convert("RGB"), np.float32)
    west, east = photo[:, :photo.shape[1]//4], photo[:, -photo.shape[1]//4:]
    assert west[..., 1].mean() > west[..., 0].mean() + 50  # Sentinel green where the service has no photo
    assert east.std() > 20  # the photo where it has one
    credits = out["metadata"]["credits"]
    assert credits[0].startswith("Bayerische") and "EOX" in credits[1]


def test_a_sharp_photo_still_fits_a_graph_image():
    noise = Image.fromarray(np.random.default_rng(1).integers(0, 255, (400, 400, 3), np.uint8))
    whole = geography.photo_text(noise)
    small = geography.photo_text(noise, limit=60_000)
    assert len(whole) > 60_000 > len(small)
    assert Image.open(BytesIO(base64.b64decode(small))).width < 400
    assert Image.open(BytesIO(base64.b64decode(whole))).width == 400


def test_fetch_downloads_tiles_in_parallel_but_polite_hosts_one_at_a_time(ctx, monkeypatch):
    import threading
    import time as clock
    active, peak, calls = {"tiles": 0, "polite": 0}, {"tiles": 0, "polite": 0}, []
    guard = threading.Lock()

    class Response(BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def slow(request, timeout=0):
        kind = "polite" if "overpass" in request.full_url or "nominatim" in request.full_url else "tiles"
        with guard:
            calls.append(request.full_url)
            active[kind] += 1
            peak[kind] = max(peak[kind], active[kind])
        clock.sleep(.05)
        with guard:
            active[kind] -= 1
        return Response(b'{"elements": []}' if kind == "polite" else b"tile")

    monkeypatch.setattr(geography, "urlopen", slow)
    tiles = [f"https://tiles.example/{i}.png" for i in range(6)]
    out = geography.parallel(lambda url: geography.fetch(ctx, url), tiles + tiles[:3])  # three repeats
    assert out == [b"tile"]*9
    assert peak["tiles"] > 1  # tiles overlap
    assert sorted(calls) == sorted(tiles)  # each URL downloaded once; the repeats came from the cache
    polite = [f"https://overpass-api.de/api/interpreter?data={i}" for i in range(4)]
    geography.parallel(lambda url: geography.fetch(ctx, url), polite)
    assert peak["polite"] == 1
    assert not list(ctx.path("cache/geography").glob("*.part"))


def test_geography_cache_is_pruned_oldest_first(ctx, monkeypatch):
    import os
    folder = ctx.path("cache/geography")
    folder.mkdir(parents=True, exist_ok=True)
    for i in range(10):
        path = folder / f"old{i}"
        path.write_bytes(b"x" * 1000)
        os.utime(path, (1000 + i, 1000 + i))
    (folder / "busy.part").write_bytes(b"x" * 5000)  # a download in progress is never counted or removed
    out = geography.prune_cache(ctx, limit=5000)
    assert out["removed"] == 6 and out["bytes"] == 4000  # down to 90% of the limit
    assert sorted(p.name for p in folder.iterdir()) == ["busy.part", "old6", "old7", "old8", "old9"]

    # fetch checks the size every PRUNE_EVERY bytes written
    class Response(BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): return False

    monkeypatch.setattr(geography, "urlopen", lambda request, timeout=0: Response(b"y" * 3000))
    monkeypatch.setattr(geography, "CACHE_LIMIT", 6000)
    monkeypatch.setattr(geography, "PRUNE_EVERY", 5000)
    monkeypatch.setattr(geography, "_written", [0])
    for i in range(2):
        geography.fetch(ctx, f"https://tiles.example/{i}.png")
    assert sum(p.stat().st_size for p in folder.iterdir() if not p.name.endswith(".part")) <= 5400

    from ymirland.api import geography_cache
    assert geography_cache(ctx, {})["files"] >= 1
    cleared = geography_cache(ctx, {"clear": True})
    assert cleared["files"] == 0 and cleared["bytes"] == 0
