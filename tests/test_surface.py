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
