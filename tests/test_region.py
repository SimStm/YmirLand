"""Large regions: pieces, continuing after a failure or a cancel, borders, roads across cells, and the package. No network."""
import io
import json
import zipfile

import numpy as np
import pytest
from PIL import Image

import ymirland.api  # noqa: F401  (registers features)
from ymirland import geography, landcover, overture_query, region
from ymirland.features import Context, FeatureError, run
from ymirland.home import Home
from ymirland.tasks import Cancelled, Task
from ymirland.tiles import codes_of

BOX = dict(south=46.0, west=10.02, north=46.3, east=10.42)


@pytest.fixture
def ctx(tmp_path):
    home = Home(tmp_path/"home")
    home.ensure()
    return Context(home)


def slope(zoom, left, top, width, height):
    """One plane over the whole world, so any piece can be checked and any border must match."""
    x = np.arange(width*256) + left*256
    y = np.arange(height*256)[:, None] + top*256
    return ((x % 65536)*.05 + (y % 65536)*.02).astype(np.float32)


def road(ident, *points, **tags):
    return {"type": "way", "id": ident, "tags": {"highway": "primary", **tags},
            "geometry": [{"lat": a, "lon": b} for a, b in points]}


@pytest.fixture
def world(monkeypatch):
    """Sources that answer at once, and what was asked of them."""
    asked = {"elevation": [], "imagery": [], "vectors": []}

    def elevation(ctx, name, *where):
        asked["elevation"].append((name, *where))
        return slope(*where), ["relief credit"]

    def imagery(ctx, name, zoom, left, top, width, height, detail, reserve=False, files=None):
        asked["imagery"].append((name, zoom, left, top, width, height))
        side = 256*2**detail
        pixels = np.empty((height*side, width*side, 3), np.uint8)
        pixels[:] = (left % 256, top % 256, 90)
        return Image.fromarray(pixels), ["photo credit"]

    def vectors(ctx, south, west, north, east, kinds=None, classes=()):
        asked["vectors"].append((south, west, north, east, kinds, classes))
        crossing = road("overture:long", (46.1, 10.1), (46.1, 10.7))
        own = road(f"overture:{west}", (south+.02, west+.1), (south+.08, west+.1))
        return {"elements": [crossing, own], "credit": "Overture credit"}

    monkeypatch.setattr(geography, "_elevation", elevation)
    monkeypatch.setattr(geography, "_imagery", imagery)
    monkeypatch.setattr(overture_query, "vectors", vectors)
    monkeypatch.setattr(landcover, "read_range", lambda *_: None)  # only sea
    return asked


def test_a_region_arrives_whole_from_its_pieces(ctx, world):
    made = run(ctx, "import_region", {**BOX, "spacing": 40, "name": "Alps"})
    assert made["complete"] and made["progress"]["elevation"]["done"] == made["progress"]["elevation"]["total"] > 1
    data = region.load(ctx, made["id"])
    field, photo = region.cropped(ctx, data)
    f = data["frame"]
    whole = slope(f["zoom"], f["left"], f["top"], f["width"], f["height"])
    np.testing.assert_allclose(field, whole[f["y"]:f["y"]+f["side"], f["x"]:f["x"]+f["side"]], rtol=0, atol=.0006)
    assert field.shape == photo.shape[:2] == (made["side"],)*2 and np.asarray(photo)[..., 2].min() >= 88
    assert made["spacing_m"] <= 40 and made["width_m"] == pytest.approx(made["side"]*made["spacing_m"], rel=1e-3)
    assert all(c["state"] in ("done", "skipped") for c in ctx.task.snapshot()["checklist"])
    # Asking again brings nothing: every piece is there.
    before = {k: len(v) for k, v in world.items()}
    again = run(ctx, "import_region", {**BOX, "spacing": 40, "name": "Alps"})
    assert again["id"] == made["id"] and {k: len(v) for k, v in world.items()} == before


def test_roads_that_do_not_fit_in_memory_are_told(monkeypatch):
    from ymirland import build_cost, terrain
    computer = lambda total, free: monkeypatch.setattr(terrain, "computer_memory", lambda: (total*1024**3, free*1024**3))
    computer(16, 9)
    island = build_cost.unity_memory(48_000)
    assert island["exceeds"] == "computer" and 33 < island["whole_gb"] < 35 and island["part_gb"] < 9
    computer(64, 20)
    assert build_cost.unity_memory(48_000)["exceeds"] == "free"
    computer(64, 50)
    assert build_cost.unity_memory(48_000)["exceeds"] is None and build_cost.unity_memory(300)["whole_gb"] < 4
    computer(0, 0)
    assert build_cost.unity_memory(48_000)["exceeds"] is None
    data = {"id": "a", "name": "A", "complete": True, "updated": "", "request": {}, "width_m": 1, "spacing_m": 1, "frame": {"side": 1},
            "elevation": {}, "imagery": {}, "vectors": {}, "errors": {}}
    assert region.summary(data | {"result": {"roads": 48_000}})["unity_memory"]["roads"] == 48_000
    assert "unity_memory" not in region.summary(data | {"result": {"roads": 0}})


def test_a_failed_piece_does_not_stop_the_others_and_is_asked_again(ctx, world, monkeypatch):
    monkeypatch.setattr(Task, "wait", lambda self, seconds: self.check())
    good, broken = geography._elevation, []

    def flaky(ctx, name, zoom, left, top, width, height):
        if not broken or (left, top) == broken[0]:
            broken[:] = [(left, top)]
            raise OSError("server busy")
        return good(ctx, name, zoom, left, top, width, height)

    monkeypatch.setattr(geography, "_elevation", flaky)
    first = region.imported(ctx, **BOX, spacing=40)
    states = {c["stage"]: c for c in ctx.task.snapshot()["checklist"]}
    assert not first["complete"] and len(first["progress"]["elevation"]["failed"]) == 1
    assert states["elevation"]["state"] == "failed" and "server busy" in states["elevation"]["error"]
    assert states["imagery"]["state"] == "done" and states["city"]["state"] == "skipped"
    with pytest.raises(FeatureError, match="not complete"):
        region.export(ctx, first["id"])
    monkeypatch.setattr(geography, "_elevation", good)
    world["elevation"].clear()
    ctx.task = Task()
    second = region.imported(ctx, **BOX, spacing=40)
    assert second["complete"] and len(world["elevation"]) == 1


def test_cancel_keeps_what_arrived(ctx, world, monkeypatch):
    good = geography._elevation

    def stop(*args):
        answer = good(*args)
        if len(world["elevation"]) >= 2:
            ctx.task.cancel()
        return answer

    monkeypatch.setattr(geography, "_elevation", stop)
    with pytest.raises(Cancelled):
        region.imported(ctx, **BOX, spacing=40, at_once=2)
    kept, asked = region.listing(ctx)[0]["progress"]["elevation"], len(world["elevation"])
    assert kept["done"] == asked in (2, 3)  # the pieces on their way end, and are kept
    monkeypatch.setattr(geography, "_elevation", good)
    ctx.task = Task()
    assert region.imported(ctx, **BOX, spacing=40)["complete"]
    assert len(world["elevation"]) == kept["total"]


def test_a_piece_past_the_source_joins_without_a_step(ctx, world, monkeypatch):
    good, beyond = geography._elevation, []

    def national(ctx, name, zoom, left, top, width, height):
        if name == "usgs3dep":
            if not beyond:
                beyond.append((left, top))
            if (left, top) == beyond[0]:
                raise FeatureError("covers the United States only")
            return good(ctx, name, zoom, left, top, width, height)[0]+500, ["survey"]
        return good(ctx, name, zoom, left, top, width, height)

    monkeypatch.setattr(geography, "_elevation", national)
    made = region.imported(ctx, **BOX, spacing=40, elevation="usgs3dep")
    data = region.load(ctx, made["id"])
    heights, _ = region.arrays(ctx, data)
    x, y = (int(v)*256 for v in data["filled"][0].split("_"))
    side = region.PIECE*256
    across = heights[y+side//2, :] if x == 0 else heights[y+side//2, :][::-1]
    assert np.abs(np.diff(across)).max() < 8  # 500 m apart before, spread over 128 samples
    assert "relief credit" in data["credits"] and "survey" in data["credits"]


def test_a_road_across_cells_stays_one(ctx, world):
    made = region.imported(ctx, **BOX, spacing=40, content="roads")
    assert len(world["vectors"]) > 1 and {c[4:] for c in world["vectors"]} == {(("segment",), region.STREETS)}
    city = json.loads((region.folder(ctx, made["id"])/"city.json").read_text(encoding="utf-8"))
    long = [r for r in city["roads"] if r["id"] == "overture:long"]
    assert len(long) == 1 and made["roads"] == len({r["id"] for r in city["roads"]})
    assert city["frame"]["width_m"] == pytest.approx(made["width_m"], abs=.02)
    # Its heights are those of the ground below it.
    field, _ = region.cropped(ctx, region.load(ctx, made["id"]))
    x, y, z = long[0]["xyz"][:3]
    unit = city["frame"]["width_m"]/made["side"]
    assert y+city["frame"]["datum_m"] == pytest.approx(field[int(z/unit), int(x/unit)], abs=.2)


@pytest.mark.parametrize("packed", [True, False])
def test_the_package_holds_the_measured_heights(ctx, world, packed):
    made = region.imported(ctx, **BOX, spacing=40)
    ctx.task = Task()
    out = run(ctx, "export_region", {"region": made["id"], "tiles": 2, "tile_resolution": 513, "packed": packed})
    if packed:
        archive = zipfile.ZipFile(out["file"])
        read = archive.read
    else:
        from pathlib import Path
        read = lambda name: (Path(out["file"])/name).read_bytes()  # noqa: E731
    spec = json.loads(read("unity/terrain.json"))
    assert spec["resolution"] == 513 and spec["columns"] == 2
    assert spec["tileSize"]*2 == pytest.approx(made["width_m"], abs=.05)
    assert json.loads(read("unity/city.json"))["frame"]["frame_id"] == spec["frameId"]
    tiles = {(x, y): codes_of(read(f"unity/tiles/{x}_{y}.r16z"), 513) for x in (0, 1) for y in (0, 1)}
    np.testing.assert_array_equal(tiles[0, 0][:, -1], tiles[1, 0][:, 0])
    np.testing.assert_array_equal(tiles[0, 0][-1], tiles[0, 1][0])
    field, _ = region.cropped(ctx, region.load(ctx, made["id"]))
    corner = tiles[1, 1][-1, -1]/65535*spec["height"]+spec["baseY"]
    assert corner == pytest.approx(float(field[-1, -1]), abs=spec["height"]/65535+.01)
    assert Image.open(io.BytesIO(read("unity/tiles/0_0.jpg"))).size == (512, 512)
    assert [c["state"] for c in ctx.task.snapshot()["checklist"]] == ["done", "done", "done"]
    legend = json.loads(read("unity/land.json"))
    assert Image.open(io.BytesIO(read("unity/tiles/1_1.land.png"))).size == (legend["resolution"],)*2
    if packed:
        archive.close()


def test_a_package_does_not_wait_for_the_land_classes(ctx, world, monkeypatch):
    made = region.imported(ctx, **BOX, spacing=40)
    ctx.task = Task()
    ctx.task.wait = lambda seconds: None

    def broken(*_):
        raise OSError("no network")
    monkeypatch.setattr(landcover, "read_range", broken)
    out = run(ctx, "export_region", {"region": made["id"], "tiles": 1, "tile_resolution": 513})
    assert out["land"] == {} and "land.json" not in " ".join(zipfile.ZipFile(out["file"]).namelist())
    assert [c["state"] for c in ctx.task.snapshot()["checklist"]] == ["done", "failed", "done"]


def test_the_plan_says_what_it_takes_and_refuses_too_much(ctx):
    oahu = dict(south=21.2, west=-158.32, north=21.75, east=-157.62)
    plan = run(ctx, "plan_region", {**oahu, "spacing": 20, "elevation": "usgs3dep"})
    assert plan["spacing_m"] <= 20 and plan["width_m"] > 72000 and plan["disk_bytes"] > 1e7
    assert plan["suggestion"]["tiles"] == 16 and not plan["suggestion"]["smooths"]
    with pytest.raises(FeatureError, match="samples a side"):
        run(ctx, "plan_region", {**oahu, "north": 22.9, "spacing": 2, "elevation": "usgs3dep"})
    with pytest.raises(FeatureError, match="goes down to"):
        run(ctx, "plan_region", {**oahu, "spacing": 1})
    assert not plan["ask"] and region.plan(ctx, 20, -158, 21, -157, spacing=100, content="everything")["cells"] == 100


def test_suggested_tiles_follow_the_area_and_the_source():
    town = region.suggest(3000, 1, 1)
    assert town["tiles"] == 2 and town["tile_resolution"] in (1025, 2049)
    assert region.suggest(10000, 2, 30)["measured_m"] == 30  # finer than the survey: the samples follow the survey
    assert region.suggest(10000, 2, 30)["tile_resolution"] <= 129


def test_a_region_in_use_cannot_be_deleted(ctx, world):
    made = region.imported(ctx, **BOX, spacing=40, content="none")
    assert made["roads"] == 0 and not world["vectors"]
    with region.working(made["id"]):
        with pytest.raises(FeatureError, match="being imported"):
            region.delete(ctx, made["id"])
        with pytest.raises(FeatureError, match="already"):
            region.imported(ctx, **BOX, spacing=40, content="none")
    assert run(ctx, "delete_region", {"region": made["id"]})["freed"] > 0
    assert not run(ctx, "list_regions", {})["regions"]
    with pytest.raises(FeatureError, match="Invalid region id"):
        region.delete(ctx, "../x")


def test_a_preview_keeps_the_width(ctx, world):
    made = region.imported(ctx, **BOX, spacing=40, content="none")
    small = run(ctx, "read_region", {"region": made["id"], "side": 257})
    assert small["metadata"]["width"] == 257 and small["metadata"]["width_m"] == made["width_m"]
    assert small["max_m"] <= made["max_m"] and Image.open(io.BytesIO(__import__("base64").b64decode(small["png"]))).size == (257, 257)


def test_the_plan_says_how_much_an_area_distorts(ctx):
    box = {"west": 130.0, "east": 131.0, "spacing": 500, "content": "none"}
    assert run(ctx, "plan_region", {**box, "south": 35.0, "north": 36.0})["scale_error_percent"] < 1
    assert region.stretch(31.0, 45.5) > 8 and run(ctx, "plan_region", {**box, "south": 31.0, "north": 45.5})["scale_error_percent"] < .5


def test_a_reserve_that_answers_too_much_does_not_hide_the_first_source(ctx, monkeypatch):
    def slow(*_, **__):
        raise overture_query.Unavailable("Overture is unavailable: timed out")

    def large():
        raise FeatureError("Response too large. Select a smaller area.")

    from ymirland import vector_sources
    monkeypatch.setattr(overture_query, "vectors", slow)
    monkeypatch.setattr(vector_sources, "attempts", lambda *_: [("osm", "a server", large)])
    # A ValueError is tried again; a FeatureError would end the piece at once.
    with pytest.raises(ValueError, match="timed out.*too large"):
        region.vector_cell(ctx, (35.6, 139.7, 35.7, 139.8), "everything", ("overture", "osm"), 1)
