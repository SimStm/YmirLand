"""Sentinel-2 scenes from AWS: choice of scene, block reader and UTM sampling, on small synthetic files."""
import json
import struct
import zlib
from types import SimpleNamespace

import numpy as np
import pytest

from ymirland import geography, sentinel
from ymirland.features import FeatureError
from ymirland.tasks import Task

LATS, LONS = np.linspace(-23.540, -23.545, 40), np.linspace(-46.670, -46.665, 40)
EAST, NORTH = 329400, 7395800  # of the scene's corner, UTM 23 south


def context(tmp_path):
    return SimpleNamespace(task=Task(), path=lambda p: tmp_path / p)


def cog(pixels, block=64):
    """A tiled deflate RGB GeoTIFF with the horizontal predictor, 10 m pixels, corner at (EAST, NORTH)."""
    h, w, _ = pixels.shape
    blocks = []
    for y in range(0, h, block):
        for x in range(0, w, block):
            b = np.zeros((block, block, 3), np.uint8)
            part = pixels[y:y+block, x:x+block]
            b[:part.shape[0], :part.shape[1]] = part
            d = b.copy()
            d[:, 1:] = b[:, 1:] - b[:, :-1]
            blocks.append(zlib.compress(d.tobytes()))
    count = len(blocks)
    fields = [(256, "H", [w]), (257, "H", [h]), (258, "H", [8]*3), (259, "H", [8]), (262, "H", [2]), (277, "H", [3]),
              (284, "H", [1]), (317, "H", [2]), (322, "H", [block]), (323, "H", [block]), (324, "I", [0]*count),
              (325, "I", [len(b) for b in blocks]), (33550, "d", [10, 10, 0]), (33922, "d", [0, 0, 0, EAST, NORTH, 0])]
    start = sentinel.HEADER
    fields[10] = (324, "I", [start+sum(len(b) for b in blocks[:i]) for i in range(count)])
    kinds = {"H": 3, "I": 4, "d": 12}
    entries, extra, base = b"", b"", 8+2+12*len(fields)+4
    for tag, kind, values in fields:
        data = struct.pack(f"<{len(values)}{kind}", *values)
        if len(data) <= 4:
            place = data.ljust(4, b"\0")
        else:
            place = struct.pack("<I", base+len(extra))
            extra += data
        entries += struct.pack("<HHI", tag, kinds[kind], len(values)) + place
    head = b"II*\0" + struct.pack("<I", 8) + struct.pack("<H", len(fields)) + entries + b"\0"*4 + extra
    return head.ljust(start, b"\0") + b"".join(blocks)


def item(name, cloud=1., sun=60., snow=0., west=-47.2, east=-46.2, code=32723):
    ring = [[west, -24.], [east, -24.], [east, -23.], [west, -23.], [west, -24.]]
    return {"properties": {"datetime": "2024-05-05T13:00:00Z", "eo:cloud_cover": cloud, "proj:epsg": code,
                           "view:sun_elevation": sun, "s2:snow_ice_percentage": snow},
            "geometry": {"type": "Polygon", "coordinates": [ring]}, "bbox": [west, -24., east, -23.],
            "assets": {"visual": {"href": f"{sentinel.BUCKET}x/{name}/TCI.tif"}}}


def finder(*items):
    return lambda body: json.dumps({"features": list(items)}).encode()


def reader(files):
    def read(url, offset, length):
        read.seen.append((url.split("/")[-2], offset))
        return files[url.split("/")[-2]][offset:offset+length]
    read.seen = []
    return read


def ramp(size=128):
    out = np.zeros((size, size, 3), np.uint8)
    out[..., 0], out[..., 1], out[..., 2] = np.arange(size)[None, :]+50, np.arange(size)[:, None]+50, 9
    return out


def test_colours_land_on_their_place_and_are_cached(tmp_path):
    read, ctx = reader({"a": cog(ramp())}), context(tmp_path)
    photo, info = sentinel.photo(ctx, LATS, LONS, finder(item("a")), read)
    east, north = geography.utm(LATS[:, None], LONS[None, :], 23)
    north = north + 10_000_000
    assert np.abs(photo[..., 0] - ((east-EAST)/10-.5+50)).max() <= .51
    assert np.abs(photo[..., 1] - ((NORTH-north)/10-.5+50)).max() <= .51
    assert info["years"] == ["2024"] and info["scenes"] == ["a"] and info["bytes"] > 0
    count = len(read.seen)
    again, info = sentinel.photo(ctx, LATS, LONS, None, read)  # no search either
    assert np.array_equal(photo, again) and info["bytes"] == 0 and len(read.seen) == count


def test_the_best_scene_is_clear_high_sun_and_whole(tmp_path):
    rows = sentinel.scenes(context(tmp_path), -23.545, -46.67, -23.54, -46.665, finder(
        item("winter", cloud=0, sun=20), item("part", cloud=0, west=-46.667), item("snow", cloud=.1, snow=60),
        item("hazy", cloud=5), item("good", cloud=1),
        {**item("elsewhere"), "assets": {"visual": {"href": "https://example.org/TCI.tif"}}}))
    assert [r["url"].split("/")[-2] for r in rows] == ["good", "hazy", "snow", "winter", "part"]


def test_holes_come_from_the_next_scene_but_shadows_do_not(tmp_path):
    holed, other = ramp(), np.full((128, 128, 3), 200, np.uint8)
    holed[:, 40:] = 0
    files = {"a": cog(holed), "b": cog(other)}
    photo, info = sentinel.photo(context(tmp_path / "1"), LATS, LONS, finder(item("a"), item("b", 2)), reader(files))
    assert info["scenes"] == ["a", "b"] and (photo[:, -1] == 200).all() and (photo[:, 0, 2] == 9).all()
    shadow = ramp()
    shadow[30:32, 30:32] = 0
    files["a"] = cog(shadow)
    _, info = sentinel.photo(context(tmp_path / "2"), LATS, LONS, finder(item("a"), item("b", 2)), reader(files))
    assert info["scenes"] == ["a"]


def test_no_scene_a_wide_area_and_damage_are_errors(tmp_path):
    with pytest.raises(FeatureError, match="no clear scene"):
        sentinel.photo(context(tmp_path), LATS, LONS, finder(), reader({}))
    with pytest.raises(FeatureError, match="too large"):
        sentinel.photo(context(tmp_path), np.linspace(-20, -23, 4), LONS, finder(), reader({}))
    ctx, whole = context(tmp_path / "2"), cog(ramp())
    broken = whole[:sentinel.HEADER] + bytes(len(whole)-sentinel.HEADER)
    with pytest.raises(ValueError, match="Damaged"):
        sentinel.photo(ctx, LATS, LONS, finder(item("a")), reader({"a": broken}))
    photo, _ = sentinel.photo(ctx, LATS, LONS, finder(item("a")), reader({"a": whole}))  # the bad block was forgotten
    assert photo[..., 2].min() == 9
