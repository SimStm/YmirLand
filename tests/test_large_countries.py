"""Countries: a map of their own, the open sea brought coarse, many requests only after a yes, and fewer roads."""
import json
import math
import threading
import time
import types
import zipfile

import numpy as np
import pytest
from .test_region import BOX, ctx, road, world  # noqa: F401  (fixtures)

from ymirland import geography, landcover, local, overture_query, region
from ymirland.features import FeatureError, run
from ymirland.tiles import codes_of

JAPAN = (31, 129.5, 45.6, 146)
TALL = dict(south=40.0, west=10.0, north=46.0, east=14.0)


def test_distances_are_real_from_one_end_of_a_country_to_the_other():
    drawn, _, _, side, error = local.fit(*JAPAN)
    assert error < .5 and region.stretch(31, 45.6) > 9 and 1.64e6 < side < 1.66e6
    # Kilometres along the ellipsoid, worked out apart from this module.
    for a, b, real in (((35.681, 139.767), (34.702, 135.496), 403.86), ((43.062, 141.354), (41.769, 140.729), 152.56),
                       ((31.584, 130.541), (33.590, 130.421), 222.74)):
        assert math.dist(drawn.point(*a), drawn.point(*b))/1000 == pytest.approx(real, rel=.005)


def test_the_way_back_and_the_single_point_agree():
    drawn = local.Local(-33, 175)
    lat, lon = np.random.default_rng(1).uniform(-60, -5, 500), np.random.default_rng(2).uniform(150, 195, 500)
    x, y = drawn.forward(lat, lon)
    back = drawn.inverse(x, y)
    np.testing.assert_allclose(back, (lat, lon), atol=1e-9)
    np.testing.assert_allclose([drawn.point(a, b) for a, b in zip(lat, lon)], np.c_[x, y], atol=1e-6)
    lat, lon = drawn.inverse(0., 0.)
    assert (float(lat), float(lon)) == pytest.approx((-33, 175))


def view(side=1500):
    drawn, west, north, side_m, _ = local.fit(*JAPAN)
    frame = local.frame(drawn, west, north, side_m, side, 6, 4)
    whole = 256*2**6
    rows = np.arange(frame["height"]*256)+frame["top"]*256+.5
    lat = np.degrees(np.arctan(np.sinh(np.pi*(1-2*rows/whole))))
    lon = (np.arange(frame["width"]*256)+frame["left"]*256+.5)/whole*360-180
    source = (lat[:, None]*100+lon*10).astype(np.float32)  # each sample says where it is
    return local.Straight(source, drawn, west, north, side_m, side, frame), (drawn, west, north, side_m)


def test_a_region_is_read_where_it_lies():
    seen, (drawn, west, north, side_m) = view()
    at = (np.arange(1500)+.5)*side_m/1500
    for row in (0, 733, 1499):
        lat, lon = drawn.inverse(west+at, np.full(1500, north-at[row]))
        np.testing.assert_allclose(seen[row], lat*100+lon*10, atol=.05)  # half a thousandth of a degree


def test_a_sample_is_the_same_in_every_block():
    seen, _ = view()
    whole = np.asarray(seen)
    for a, b in ((0, 0), (3, 1000), (511, 63), (700, 1400)):
        np.testing.assert_array_equal(seen[a:a+90, b:b+77], whole[a:a+90, b:b+77])
    assert all(seen[i, k] == whole[i, k] for i, k in ((5, 7), (128, 127), (1499, 1499)))
    assert (seen.min(), seen.max()) == (whole.min(), whole.max()) and seen[:, 9].shape == (1500,)


def test_a_small_copy_takes_the_same_samples_in_one_pass(monkeypatch):
    seen, _ = view()
    whole, reads = np.asarray(seen), []
    some = local.Straight.some
    monkeypatch.setattr(local.Straight, "some", lambda *a: reads.append(1) or some(*a))
    for size in (2, 65, 513, 2049):
        at = np.linspace(0, 1499, size).round().astype(int)
        np.testing.assert_array_equal(landcover.sample(seen, size), whole[np.ix_(at, at)])
    assert len(reads) <= 4*3*2  # blocks of 512 by 1024, and not one read for each row


def test_a_tall_region_goes_to_unity_without_seams_and_with_its_roads_in_place(ctx, world):  # noqa: F811
    made = run(ctx, "import_region", {**TALL, "spacing": 900, "name": "Tall", "confirmed": True})
    data = region.load(ctx, made["id"])
    assert made["complete"] and data["local"] and data["frame"]["left"] % region.PIECE == 0
    city = json.loads((region.folder(ctx, made["id"])/"city.json").read_text(encoding="utf-8"))
    assert city["frame"]["crs"].startswith("+proj=stere") and city["frame"]["width_m"] == pytest.approx(made["width_m"], abs=.01)
    drawn = region.own_map(data)
    line = next(r for r in city["roads"] if r["id"] == "overture:10.0" or r["id"].startswith("overture:1"))
    ends = [(line["xyz"][k]+data["local"]["west"], data["local"]["north"]-line["xyz"][k+2]) for k in (0, -3)]
    lat, lon = drawn.inverse(*np.array(ends).T)
    assert abs(lat[1]-lat[0]) == pytest.approx(.06, abs=1e-6) and lon[0] == pytest.approx(lon[1], abs=1e-6)
    packed = run(ctx, "export_region", {"region": made["id"], "tiles": 4, "tile_resolution": 257, "land": False})
    with zipfile.ZipFile(packed["file"]) as archive:
        tile = lambda x, y: codes_of(archive.read(f"unity/tiles/{x}_{y}.r16z"), 257)  # noqa: E731
        for k in range(3):
            np.testing.assert_array_equal(tile(k, 1)[:, -1], tile(k+1, 1)[:, 0])
            np.testing.assert_array_equal(tile(2, k)[-1], tile(2, k+1)[0])


def test_an_area_that_fits_one_scale_stays_as_it_was(ctx, world):  # noqa: F811
    plan = run(ctx, "plan_region", {**BOX, "spacing": 40})
    assert plan["local"] is None and plan["scale_error_percent"] < 1
    data = region.load(ctx, region.imported(ctx, **BOX, spacing=40)["id"])
    assert region.metadata(data)["crs"] == "EPSG:3857"


def test_many_requests_only_after_a_yes(ctx, world, monkeypatch):  # noqa: F811
    monkeypatch.setattr(region, "MOST_CELLS", 3)
    plan = run(ctx, "plan_region", {**TALL, "spacing": 900, "content": "highways"})
    assert plan["ask"] and plan["cells"] == 24 and plan["cells_seconds"] > 0
    with pytest.raises(FeatureError, match="24 requests"):
        run(ctx, "import_region", {**TALL, "spacing": 900, "content": "highways"})
    assert not any(world.values())
    assert run(ctx, "import_region", {**TALL, "spacing": 900, "content": "highways", "confirmed": True})["complete"]
    assert len(world["vectors"]) == 24 and world["vectors"][0][-1] == ("motorway", "trunk")


def test_each_density_brings_less_than_the_next():
    order = ["highways", "arterials", "main_roads", "streets", "roads"]
    kinds = [set(region.CONTENT[k][2]) for k in order]
    assert all(a < b for a, b in zip(kinds, kinds[1:])) and "service" not in kinds[3]


def test_narrow_roads_stay_out(ctx, world, monkeypatch):  # noqa: F811
    def vectors(ctx, south, west, north, east, kinds=None, classes=()):
        line = lambda name, x, **tags: road(name, (south+.02, west+x), (south+.08, west+x), **tags)  # noqa: E731
        return {"elements": [line("overture:lane", .1, highway="service"), line("overture:wide", .11, highway="service", width="9"),
                             line("overture:avenue", .12, highway="primary")], "credit": ""}
    monkeypatch.setattr(overture_query, "vectors", vectors)
    made = region.imported(ctx, **BOX, spacing=40, content="roads", min_road_width=6)
    city = json.loads((region.folder(ctx, made["id"])/"city.json").read_text(encoding="utf-8"))
    assert {r["id"] for r in city["roads"]} == {"overture:wide", "overture:avenue"}
    assert region.imported(ctx, **BOX, spacing=40, content="roads")["id"] != made["id"]


def test_the_open_sea_comes_coarse_and_has_no_roads(ctx, world, monkeypatch):  # noqa: F811
    monkeypatch.setattr(region, "MANY_PIECES", 2)
    coarse, wide = [], []
    land = region.local.pixels(43.0, 10.9, 9)[0]/256  # the sea is east of here

    def tiles(ctx, zoom, left, top, width, height, secret="", load=None, limit=None):
        coarse.append((left, limit))
        out = np.full((height*256, width*256), -900, np.float32)
        out[:, :max(0, int((land-left)*256))] = 50
        return out

    def photo(ctx, zoom, left, top, width, height, detail, coarser):
        wide.append(left)
        from PIL import Image
        return Image.new("RGB", (width*256*2**detail, height*256*2**detail), (9, 9, 90)), ["photo credit"]
    monkeypatch.setattr(geography, "terrain_tiles", tiles)
    monkeypatch.setattr(geography, "eox_wide", photo)
    made = region.imported(ctx, **TALL, spacing=230, confirmed=True)
    data = region.load(ctx, made["id"])
    assert made["complete"] and data["frame"]["zoom"] == 9 and 0 < len(data["deep"]) < len(data["elevation"])
    assert len(world["elevation"])+len(data["deep"]) == len(data["elevation"]) == len(coarse) and {c[1] for c in coarse} == {6}
    assert len(wide) == len(data["deep"]) and set(data["filled"]) == set(data["deep"])
    assert 0 < len(world["vectors"]) < len(data["vectors"]) and all(west < 12 for _, west, *_ in world["vectors"])


def test_past_the_180th_meridian_the_tiles_go_on(ctx, world):  # noqa: F811
    made = region.imported(ctx, south=-47.4, west=166.4, north=-34.3, east=178.6, spacing=1000, content="none")
    lefts = {where[2] for where in world["elevation"]}
    zoom = region.load(ctx, made["id"])["frame"]["zoom"]
    assert made["complete"] and all(0 <= x < 2**zoom for x in lefts) and min(lefts) == 0


def test_the_ground_of_a_tall_region_is_read_where_it_lies(ctx, monkeypatch):  # noqa: F811
    drawn, west, north, side_m, _ = local.fit(*JAPAN)
    on = {"lat": drawn.lat, "lon": drawn.lon, "k": drawn.k, "west": west, "north": north, "side_m": side_m}
    monkeypatch.setattr(landcover, "cover", lambda ctx, lats, lons, read=None: (np.where(np.asarray(lats)[:, None] > 38, 10, 80)
                                                                             + 0*np.asarray(lons)[None].astype(int)).astype(np.uint8))
    codes = landcover.drawn_cover(ctx, on, 401)
    at = (np.arange(401)+.5)*side_m/401
    lat, _ = drawn.inverse(west+at, (north-at)[:, None])
    wrong = codes != np.where(lat > 38, 10, 80)
    assert wrong.mean() < .003


@pytest.mark.parametrize("spacing", (5, 15, 25, 26))
def test_the_spacing_it_names_is_one_that_fits(ctx, spacing):  # noqa: F811
    south, west, north, east = JAPAN
    with pytest.raises(FeatureError, match="too many") as said:
        region.plan(ctx, south, west, north, east, spacing, content="none")
    named = int(str(said.value).split("spacing of ")[1].split(" m")[0])
    assert region.plan(ctx, south, west, north, east, named, content="none")["side"] <= region.LARGEST


def test_the_person_chooses_how_many_at_once_and_how_often(ctx, world, monkeypatch):
    seen, tries, lock = [0, 0], [], threading.Lock()
    real = region.geography._elevation

    def slow(*args, **more):
        with lock:
            seen[0] += 1
            seen[1] = max(seen)
        time.sleep(.05)
        with lock:
            seen[0] -= 1
        return real(*args, **more)

    monkeypatch.setattr(region.geography, "_elevation", slow)
    run(ctx, "import_region", {**TALL, "spacing": 900, "content": "none", "at_once": 2, "name": "Two"})
    assert seen[1] == 2
    monkeypatch.setattr(region.geography, "_elevation", lambda *a, **k: tries.append(1) or (_ for _ in ()).throw(OSError("busy")))
    quick = types.SimpleNamespace(wait=lambda s: None)
    with pytest.raises(OSError):
        region.attempt(quick, lambda: region.geography._elevation(), 20)
    assert len(tries) == 20
    slower, faster = (run(ctx, "plan_region", {**TALL, "spacing": 900, "at_once": n})["seconds"] for n in (1, 8))
    assert faster < slower
    for wrong in ({"at_once": 51}, {"at_once": 0}):
        with pytest.raises(Exception, match="at_once|50|1"):
            run(ctx, "plan_region", {**TALL, "spacing": 900, **wrong})
