"""Colour ramps, layers, erosion with maps, and snow: what each setting promises."""
import json
from pathlib import Path

import numpy as np
import pytest

from ymirland import memo
from ymirland.graph import PORTS, validate_graph
from ymirland.node_settings import SETTINGS, TAPS
from ymirland.ramps import catalogue, tables
from ymirland.terrain import evaluate


def run(*nodes, size=129, seed=7):
    return evaluate({"nodes": list(nodes), "output": len(nodes)-1}, size=size, seed=seed)


HILL = {"op": "mountain", "amount": 52}


def test_settings_are_checked():
    node = {"op": "rampYL", "amount": 40, "a": 0}
    for bad in ({"ramp": "nope"}, {"low": 101}, {"low": 1.5}, {"other": 1}, [], {"low": True}):
        assert not validate_graph({"nodes": [HILL, {**node, "set": bad}], "output": 1})
    assert validate_graph({"nodes": [HILL, {**node, "set": {"ramp": "granite", "low": 10}}], "output": 1})
    assert not validate_graph({"nodes": [{**HILL, "set": {"low": 1}}], "output": 0})
    assert SETTINGS.keys() <= PORTS.keys()
    for op, rules in SETTINGS.items():
        for rule in rules.values():
            assert rule["default"] in rule["choices"] if "choices" in rule else rule["min"] <= rule["default"] <= rule["max"]
    assert SETTINGS["rampYL"]["ramp"]["choices"] == [r["id"] for r in catalogue()["ramps"]]


def test_ramp_follows_the_table():
    plain = {"ramp": "granite", "grain": 0}
    height = run(HILL)
    colour = run(HILL, {"op": "rampYL", "amount": 0, "a": 0, "set": plain})
    table = tables()["granite"]
    low, high = np.unravel_index(height.argmin(), height.shape), np.unravel_index(height.argmax(), height.shape)
    np.testing.assert_allclose(colour[low], table[0], atol=.01)
    np.testing.assert_allclose(colour[high], table[255], atol=.01)
    back = run(HILL, {"op": "rampYL", "amount": 0, "a": 0, "set": {**plain, "reverse": 1}})
    np.testing.assert_allclose(back[high], table[0], atol=.01)
    grey = run(HILL, {"op": "rampYL", "amount": 0, "a": 0, "set": {**plain, "saturation": -100}})
    assert np.ptp(grey, axis=2).max() < 1e-5


def test_range_selects_altitude_and_direction():
    height = run(HILL)
    z = (height-height.min())/np.ptp(height)
    high = run(HILL, {"op": "rangeYL", "amount": 0, "a": 0, "set": {"altLow": 50, "soft": 4}})
    assert high[z > .6].min() == 1 and high[z < .4].max() == 0
    ramp = [{"op": "heightfile", "amount": 0, "image": gradient()}]
    # Height grows to the east, so the ground faces west: 270 degrees.
    west = run(*ramp, {"op": "rangeYL", "amount": 0, "a": 0, "set": {"facing": 270, "spread": 30}})
    east = run(*ramp, {"op": "rangeYL", "amount": 0, "a": 0, "set": {"facing": 90, "spread": 30}})
    assert west[5:-5, 5:-5].min() == 1 and east[5:-5, 5:-5].max() == 0


def gradient():
    from PIL import Image
    from ymirland.terrain import encode
    return encode(Image.fromarray(np.tile(np.linspace(0, 65535, 129).astype(np.uint16), (129, 1))))


def test_layer_blends_where_chosen():
    a = {"op": "rampYL", "amount": 0, "a": 0, "set": {"ramp": "granite"}}
    b = {**a, "set": {"ramp": "tropical"}}
    base, top = run(HILL, a), run(HILL, b)
    np.testing.assert_allclose(run(HILL, a, b, {"op": "layerYL", "amount": 100, "a": 1, "b": 2}), top, atol=1e-6)
    np.testing.assert_allclose(run(HILL, a, b, {"op": "layerYL", "amount": 0, "a": 1, "b": 2}), base, atol=1e-6)
    many = run(HILL, a, b, {"op": "layerYL", "amount": 100, "a": 1, "b": 2, "set": {"blend": "multiply"}})
    np.testing.assert_allclose(many, base*top, atol=1e-6)
    part = run(HILL, a, b, {"op": "layerYL", "amount": 100, "a": 1, "b": 2, "c": 0, "set": {"altLow": 50, "soft": 0, "breakup": 0}})
    z = run(HILL)
    z = (z-z.min())/np.ptp(z)
    np.testing.assert_allclose(part[z < .45], base[z < .45], atol=1e-6)
    np.testing.assert_allclose(part[z > .55], top[z > .55], atol=1e-6)


def test_erosion_cuts_and_reports():
    erode = {"op": "erodeYL", "amount": 60, "a": 0}
    before, after = run(HILL), run(HILL, erode)
    assert after.max() <= before.max()+1e-3 and np.abs(after-before).max() > 10
    assert np.array_equal(after, run(HILL, erode))
    assert not np.array_equal(after, run(HILL, {**erode, "set": {"variant": 1}}))
    np.testing.assert_allclose(run(HILL, {**erode, "amount": 0}), before, atol=1e-3)
    maps = {m: run(HILL, erode, {"op": "tapYL", "amount": 50, "a": 1, "set": {"map": m}}) for m in TAPS["erodeYL"]}
    for m in maps.values():
        assert m.min() >= 0 and m.max() == pytest.approx(1, abs=1e-5)
    assert np.corrcoef(maps["wear"].ravel(), (before-after).ravel())[0, 1] > .3
    # A map the source does not make is empty.
    assert run(HILL, erode, {"op": "tapYL", "amount": 50, "a": 1, "set": {"map": "snow"}}).max() == 0
    assert run(HILL, {"op": "tapYL", "amount": 50, "a": 0}).max() == 0
    # The mask keeps the ground it does not cover.
    kept = run(HILL, {"op": "rangeYL", "amount": 0, "a": 0, "set": {"altLow": 100, "soft": 0}}, {**erode, "mask": 1})
    np.testing.assert_allclose(kept[:20], before[:20], atol=.5)


def test_snow_lies_high_and_gentle():
    snow = {"op": "snowfieldYL", "amount": 60, "a": 0, "set": {"line": 50, "soft": 5, "wind": 0, "melt": 0}}
    before, after = run(HILL), run(HILL, snow)
    assert (after-before).min() > -.1 and (after-before).max() > 1
    cover = run(HILL, snow, {"op": "tapYL", "amount": 50, "a": 1, "set": {"map": "snow"}})
    z = (before-before.min())/np.ptp(before)
    assert cover[z < .2].mean() < .05 < cover[z > .6].mean()


def test_kept_results_are_the_same():
    erode = {"op": "erodeYL", "amount": 44, "a": 0}
    first = run(HILL, erode)
    assert np.array_equal(first, run(HILL, erode))
    memo._kept.clear()
    assert np.array_equal(first, run(HILL, erode))
    # A kept array is shared, so nothing may write on it.
    assert not any(a.flags.writeable for v in memo._kept.values() for a in memo._arrays(v))


def test_the_same_work_at_the_same_time_runs_once():
    from threading import Thread
    from time import sleep
    runs = []

    def slow(a):
        runs.append(1)
        sleep(.2)
        return a+1
    out = []
    threads = [Thread(target=lambda: out.append(memo.remember("once", slow, np.ones(3)))) for _ in range(4)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert len(runs) == 1 and all(np.array_equal(v, [2, 2, 2]) for v in out)


def test_dense_preview_sends_16_bit_heights():
    import base64
    from ymirland.terrain import output
    z = run(HILL, size=2049)
    data = output(z, samples=2049)
    fine = np.frombuffer(base64.b64decode(data["heights"]["data"]), "<u2").reshape(2049, 2049)
    back = data["min_m"]+fine*(data["max_m"]-data["min_m"])/65535
    assert np.abs(back-z).max() <= (data["max_m"]-data["min_m"])/65535
    assert len(data["preview"]) == 129
    assert "heights" not in output(z, samples=1025)


def test_ramps_file():
    data = json.loads((Path(__file__).parents[1]/"ymirland/ramps.json").read_text(encoding="utf-8"))
    assert "CC BY 4.0" in data["credit"]
    for r in data["ramps"]:
        assert r["name"].keys() == {"en", "pt"}
        assert tables()[r["id"]].shape == (256, 3)


def test_levels_merge_and_cells():
    a, b = run(HILL), run({"op": "crater", "amount": 40})
    crater = {"op": "crater", "amount": 40}
    both = run(HILL, crater, {"op": "mergeYL", "amount": 100, "a": 0, "b": 1, "set": {"mode": "min"}})
    np.testing.assert_allclose(both, np.minimum(a, b), atol=1e-2)
    half = run(HILL, crater, {"op": "mergeYL", "amount": 50, "a": 0, "b": 1})
    np.testing.assert_allclose(half, (a+b)/2, atol=1e-2)
    flat = run(HILL, {"op": "levelsYL", "amount": 100, "a": 0, "set": {"inHigh": 50}})
    np.testing.assert_allclose(flat, np.clip(a*2, 0, 600), atol=1e-2)
    cells = [run({"op": "cellsYL", "amount": 100, "set": {"shape": k}}) for k in ("peaks", "cracks", "plates")]
    assert all(0 <= c.min() and c.max() <= 600 for c in cells)
    assert len(np.unique(cells[2].round(3))) <= 100


def test_extension_authors_see_the_settings():
    from ymirland.extensions import contract
    nodes = contract()["nodes"]
    assert nodes["rampYL"]["set"] == SETTINGS["rampYL"] and "c" in nodes["layerYL"]["optional_ports"]


def test_marked_nodes_leave_layers_in_the_package():
    import zipfile
    from io import BytesIO
    from PIL import Image
    from ymirland.build import files
    nodes = [HILL, {"op": "erodeYL", "amount": 50, "a": 0},
             {"op": "tapYL", "amount": 50, "a": 1, "set": {"map": "wear"}, "export": True, "label": "Wear / test"},
             {"op": "rampYL", "amount": 40, "a": 1, "export": True}, {"op": "crater", "amount": 40, "export": True}]
    doc = {"graph": {"nodes": nodes, "output": 1}, "terrain": {"size": 257}}
    with zipfile.ZipFile(BytesIO(files(doc, extent=[.25, .25, .5]))) as z:
        layers = json.loads(z.read("manifest.json"))["layers"]
        assert [e["file"] for e in layers] == ["layers/03-wear-test.png", "layers/04-ramp.png", "layers/05-crater.png"]
        shapes = [np.asarray(Image.open(BytesIO(z.read(e["file"])))) for e in layers]
    assert [s.shape for s in shapes] == [(129, 129), (129, 129, 3), (129, 129)]
    assert shapes[0].dtype == np.uint16 and layers[2]["max_m"] > layers[2]["min_m"]
    assert not validate_graph({"nodes": [{**HILL, "export": 1}], "output": 0})


def test_scree_and_valley_fill():
    slope = lambda h: np.hypot(*np.gradient(h))
    before = run(HILL)
    talus = {"op": "talusYL", "amount": 80, "a": 0, "iterations": 12}
    assert np.array_equal(run(HILL, talus), run(HILL, {**talus, "set": {"angle": 90}}))
    scree = run(HILL, {**talus, "set": {"style": "scree", "angle": 0}})
    # Material moves, none is made or lost, and steep ground becomes gentler.
    assert scree.sum() == pytest.approx(before.sum(), rel=.01)
    assert np.percentile(slope(scree), 95) < np.percentile(slope(before), 95)
    np.testing.assert_allclose(run(HILL, {**talus, "amount": 0, "set": {"style": "scree"}}), before, atol=.05)
    erode = {"op": "erodeYL", "amount": 60, "a": 0}
    hills = {"op": "ridges", "amount": 62}
    plain, full = run(hills, erode, size=257), run(hills, {**erode, "set": {"fill": 80}}, size=257)
    assert np.array_equal(plain, run(hills, {**erode, "set": {"fill": 0}}, size=257))
    # Valley floors become nearly level; the summits stay.
    level = np.ptp(plain)/256
    assert (slope(full) < level).mean() > 1.5*(slope(plain) < level).mean()
    assert full.max() == pytest.approx(plain.max(), rel=.03)


def test_open_valleys_keep_plains_clean_and_fill_basins():
    hills = {"op": "ridges", "amount": 60}
    base = run(hills, size=257)
    valleys = {"op": "erodeYL", "amount": 60, "a": 0, "set": {"style": "valleys"}}
    after = run(hills, valleys, size=257)
    assert np.isfinite(after).all() and np.array_equal(after, run(hills, valleys, size=257))
    np.testing.assert_allclose(run(hills, {**valleys, "amount": 0}, size=257), base, atol=1e-3)
    span = np.ptp(base)
    assert (after-base).min() < -.03*span and (after-base).max() > .001*span  # it cuts, and it lays down
    dry = run(hills, {**valleys, "set": {"style": "valleys", "deposit": 0}}, size=257)
    assert dry.mean() < after.mean()
    # A small scale leaves the large shapes alone.
    small = run(hills, {**valleys, "set": {"style": "valleys", "size": 10}}, size=257)
    assert np.abs(small-base).mean() < .7*np.abs(after-base).mean()


def test_deep_snow_buries_detail():
    rough = {"op": "noise", "amount": 60}
    snow = {"op": "snowfieldYL", "amount": 90, "a": 0, "set": {"line": 0, "wind": 0, "melt": 0}}
    detail = lambda z: float(np.abs(np.diff(z, 2, axis=0)).mean())  # noqa: E731
    thin, buried = run(rough, snow, size=257), run(rough, {**snow, "set": {**snow["set"], "bury": 100}}, size=257)
    assert detail(buried) < .8*detail(thin)
    assert buried.mean() == pytest.approx(thin.mean(), rel=.02)  # the same snow, laid down differently
    deep = run(rough, {**snow, "set": {**snow["set"], "deep": 100}}, size=257)
    assert deep.mean()-run(rough, size=257).mean() > 2*(thin.mean()-run(rough, size=257).mean())


@pytest.mark.parametrize("op", ["bedsYL", "slabsYL", "jointsYL", "iceCutYL"])
def test_rock_nodes(op):
    node = {"op": op, "amount": 60, "a": 0}
    before, after = run(HILL), run(HILL, node)
    assert np.isfinite(after).all() and np.array_equal(after, run(HILL, node))
    assert .0005 < np.abs(after-before).max()/np.ptp(before) < .6
    np.testing.assert_allclose(run(HILL, {**node, "amount": 0}), before, atol=1e-3)
    if op == "slabsYL":
        assert (after >= before-1e-3).all()
    if op in ("jointsYL", "iceCutYL"):
        assert (after <= before+1e-3).all()
    half = {"op": "rangeYL", "amount": 0, "a": 0, "set": {"altLow": 100, "soft": 0}}
    kept = run(HILL, half, {**node, "mask": 1})
    assert np.abs(kept-before).mean() < .2*np.abs(after-before).mean()+1e-6


def test_gradient_shapes():
    slope = run({"op": "gradientYL", "amount": 100, "set": {"towards": 90}})
    assert slope[:, -1].mean() > slope[:, 0].mean() and np.ptp(slope[:, 5]) < 1e-3
    for shape in ("cone", "dome"):
        z = run({"op": "gradientYL", "amount": 100, "set": {"shape": shape}})
        assert z.argmax() == pytest.approx(z.size//2, abs=2*len(z)) and z[0, 0] == 0


def test_slopes_come_to_rest_at_one_angle():
    rough = {"op": "noise", "amount": 70}
    talus = {"op": "talusYL", "amount": 80, "a": 0, "iterations": 12}
    rest = {**talus, "set": {"style": "repose", "angle": 30}}
    before, after = run(rough, size=257), run(rough, rest, size=257)
    slope = lambda h: np.hypot(*np.gradient(h))  # noqa: E731
    assert np.array_equal(after, run(rough, rest, size=257))
    assert np.percentile(slope(after), 95) < .9*np.percentile(slope(before), 95)
    assert after.mean() == pytest.approx(before.mean(), rel=.03)
    np.testing.assert_allclose(run(rough, {**rest, "amount": 0}, size=257), before, atol=.05)
    lower = run(rough, {**rest, "set": {"style": "repose", "angle": 10}}, size=257)
    assert np.percentile(slope(lower), 95) < np.percentile(slope(after), 95)


def test_ice_sheet_only_carves_in_proportion():
    ice = {"op": "iceCutYL", "a": 0, "set": {"style": "sheet"}}
    before = run(HILL, size=257)
    half, full = (run(HILL, {**ice, "amount": a}, size=257) for a in (50, 100))
    assert (full <= before+1e-3).all() and before.max()-full.max() < .2*np.ptp(before)
    assert np.abs(full-before).mean() > 1.5*np.abs(half-before).mean() > 0
    np.testing.assert_allclose(run(HILL, {**ice, "amount": 0}, size=257), before, atol=1e-3)


def test_slabs_can_cover_the_terrain():
    slabs = {"op": "slabsYL", "amount": 70, "a": 0}
    before, some = run(HILL, size=257), run(HILL, slabs, size=257)
    assert np.array_equal(some, run(HILL, {**slabs, "set": {"cover": 0}}, size=257))
    full = run(HILL, {**slabs, "set": {"cover": 100}}, size=257)
    changed = lambda z: (np.abs(z-before) > 1e-3*np.ptp(before)).mean()  # noqa: E731
    assert np.isfinite(full).all() and changed(full) > changed(some)


@pytest.mark.parametrize("op", ["ridges", "mountain", "volcano", "canyon", "islands"])
def test_natural_landforms(op):
    node = {"op": op, "amount": 50}
    natural = {**node, "set": {"style": "natural"}}
    z = run(natural, size=257)
    assert np.isfinite(z).all() and z.min() >= 0 and np.ptp(z) > 0
    assert np.array_equal(z, run(natural, size=257)) and not np.array_equal(z, run(node, size=257))
    assert np.array_equal(run(node), run({**node, "set": {"style": "classic"}}))
    # The same place at a finer resolution, only sharper.
    fine = run(natural, size=513)[::2, ::2]
    assert np.corrcoef(z.ravel(), fine.ravel())[0, 1] > .97


def test_tilted_sheets_and_shifted_blocks():
    beds = {"op": "bedsYL", "amount": 80, "a": 0}
    flat = {"op": "gradientYL", "amount": 5}
    before = run(flat, size=257)
    sheets = run(flat, {**beds, "set": {"style": "sheets"}}, size=257)
    # They cross flat ground too, and "depth" makes them stronger.
    assert np.abs(sheets-before).std() > .002*np.ptp(before)
    deep = run(flat, {**beds, "set": {"style": "sheets", "depth": 60}}, size=257)
    np.testing.assert_allclose(deep-before, (sheets-before)*4, atol=.02)
    cracks = {"op": "jointsYL", "amount": 60, "a": 0}
    still, moved = run(HILL, cracks, size=257), run(HILL, {**cracks, "set": {"shift": 80}}, size=257)
    assert np.abs(moved-still).mean() > 0 and np.array_equal(still, run(HILL, {**cracks, "set": {"shift": 0}}, size=257))


def test_rockfall_leaves_stones_below_the_faces():
    cone = {"op": "mountain", "amount": 60}
    fall = {"op": "rockfallYL", "amount": 70, "a": 0, "set": {"angle": 20, "stone": 90}}
    before, after = run(cone, size=257), run(cone, fall, size=257)
    assert np.array_equal(after, run(cone, fall, size=257)) and np.isfinite(after).all()
    np.testing.assert_allclose(run(cone, {**fall, "amount": 0}, size=257), before, atol=1e-3)
    maps = {k: run(cone, fall, {"op": "tapYL", "amount": 50, "a": 1, "set": {"map": k}}, size=257)
            for k in ("stones", "gravel", "paths", "scars")}
    assert all(0 <= m.min() and .5 < m.max() <= 1 for m in maps.values())
    mean = lambda m: float((before*m).sum()/m.sum())  # noqa: E731
    assert mean(maps["gravel"]) < mean(maps["scars"])  # it breaks off high and rests low
    assert (after-before)[maps["stones"] > .8].mean() > 0


def test_tall_terrain_erodes_with_softer_banks():
    river = {"op": "erodeYL", "amount": 60, "a": 0, "set": {"style": "valleys"}}
    graph = {"nodes": [HILL, river], "output": 1}
    low, tall = evaluate(graph, size=257, ground=20000), evaluate(graph, size=257, ground=1000)
    rough = lambda z: float(np.abs(np.diff(z, 2, axis=0)).mean())  # noqa: E731
    assert rough(tall) < rough(low)


def tap(node, name, *before, size=129):
    nodes = [*before, node, {"op": "tapYL", "amount": 50, "a": len(before), "set": {"map": name}}]
    return run(*nodes, size=size)


def test_sand_gathers_in_the_calm_air_behind_a_hill():
    blow = lambda way, **more: {"op": "windSandYL", "amount": 45, "a": 0, "iterations": 4, "set": {"windFrom": way, **more}}
    west, east = tap(blow(270), "shelter", HILL), tap(blow(90), "shelter", HILL)
    half = 129//2
    assert west[:, half:].mean() > 1.5*west[:, :half].mean()
    assert east[:, :half].mean() > 1.5*east[:, half:].mean()
    after = run(HILL, blow(270))
    assert np.array_equal(after, run(HILL, blow(270)))
    assert (after-run(HILL)).max() > 1
    assert np.array_equal(run(HILL, {**blow(270), "amount": 0}), run(HILL))
    assert run(HILL, blow(300, turning=60)).shape == (129, 129)


def test_dunes_have_a_gentle_and_a_steep_side():
    from ymirland.sand import blow, slump
    from ymirland.surface import noise
    flat = np.zeros((160, 160), np.float32)
    sand = blow(flat, 1+noise(160, 3, 20, 4, .8), 160, .7)
    rise = np.diff(sand, axis=1)
    assert sand.max() > 4 and sand.min() >= 0
    # The wind comes from the left: long gentle climbs, short steep falls.
    assert (rise > .02).sum() > 1.15*(rise < -.02).sum()
    assert -np.percentile(rise, 1) > 1.3*np.percentile(rise, 99)
    assert np.isclose(slump(flat, sand, 5).sum(), sand.sum(), rtol=1e-3)


def test_river_wanders_and_leaves_old_beds():
    slope = {"op": "gradientYL", "amount": 60, "set": {"towards": 270}}
    rough = {"op": "mergeYL", "amount": 12, "a": 0, "b": 1}
    before = [slope, {"op": "noise", "amount": 40}, rough]
    river = {"op": "meanderYL", "amount": 60, "a": 2, "set": {"river": 55}}
    water, old, lakes, plain = (tap(river, k, *before, size=257) for k in ("water", "oldBeds", "oxbows", "plain"))
    assert .003 < (water > .5).mean() < .12
    assert (plain > .5).sum() > 2*(water > .5).sum()
    assert (old > .3).any() and (lakes > .2).any()
    land, cut = run(*before, size=257), run(*before, river, size=257)
    assert cut[water > .8].mean() < land[water > .8].mean()
    assert np.array_equal(cut, run(*before, river, size=257))
    assert np.array_equal(land, run(*before, {**river, "amount": 0}, size=257))


def test_plants_follow_one_another():
    grow = lambda **more: {"op": "plantsYL", "amount": 80, "a": 0, "iterations": 24, "set": {"moisture": 75, "deadZones": 0, **more}}
    z = run(HILL)
    z = (z-z.min())/np.ptp(z)
    forest, grass = tap(grow(treeLine=45), "forest", HILL), tap(grow(treeLine=45), "grass", HILL)
    assert forest.max() > .3 and forest[z > .6].max() < .01 < grass.max()
    early = tap({**grow(), "iterations": 5}, "forest", HILL)
    assert tap(grow(), "forest", HILL).sum() > 2*early.sum()
    assert tap(grow(), "dead", HILL).max() == 0
    dead = tap(grow(deadZones=100), "dead", HILL)
    assert dead.max() > .3
    assert tap(grow(deadZones=100), "forest", HILL)[dead > .5].mean() < .5*tap(grow(), "forest", HILL)[dead > .5].mean()
    assert np.array_equal(run(HILL, grow(canopy=0)), run(HILL))
    assert (run(HILL, grow())-run(HILL)).max() > 0
