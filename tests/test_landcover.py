"""The land classes: reading the file, telling bare ground apart, the picture and back, the nodes and the Unity files."""
import base64
import io
import json
import struct
import zipfile
import zlib

import numpy as np
import pytest
from PIL import Image

import ymirland.api  # noqa: F401
from ymirland import build, landcover
from ymirland.features import Context
from ymirland.home import Home
from ymirland.terrain import evaluate

ID = landcover.ID


@pytest.fixture
def ctx(tmp_path):
    home = Home(tmp_path/"home")
    home.ensure()
    return Context(home)


def tiff(pixels, block=64):
    """A small tiled file as WorldCover's: one level, deflate, no predictor. A block of zeros is left out of the file."""
    n = len(pixels)
    across = n//block
    blocks = [pixels[y*block:(y+1)*block, x*block:(x+1)*block] for y in range(across) for x in range(across)]
    packed = [zlib.compress(b.tobytes()) if b.any() else b"" for b in blocks]
    entries, extra = [], b""
    start = 8+2+12*12+4

    def tag(ident, kind, values):
        nonlocal extra
        data = struct.pack("<"+{3: "H", 4: "I", 12: "d"}[kind]*len(values), *values)
        if len(data) > 4:
            place, extra = struct.pack("<I", start+len(extra)), extra+data
        else:
            place = data.ljust(4, b"\0")
        entries.append(struct.pack("<HHI", ident, kind, len(values))+place)
    count = len(packed)
    body = start+8*count+24+48
    offsets, at = [], body
    for p in packed:
        offsets.append(at if p else 0)
        at += len(p)
    for ident, kind, values in ((256, 4, [n]), (257, 4, [n]), (258, 3, [8]), (259, 3, [8]), (277, 3, [1]), (317, 3, [1]),
                                (322, 3, [block]), (323, 3, [block]), (324, 4, offsets), (325, 4, [len(p) for p in packed]),
                                (33550, 12, [3/n, 3/n, 0]), (33922, 12, [0, 0, 0, 0, 3, 0])):
        tag(ident, kind, values)
    head = b"II*\0"+struct.pack("<I", 8)+struct.pack("<H", 12)+b"".join(entries)+struct.pack("<I", 0)+extra
    assert len(head) == body
    return head+b"".join(packed)


def test_codes_come_from_the_right_place_and_the_sea_has_no_file(ctx):
    pixels = np.zeros((192, 192), np.uint8)
    pixels[:64, :64], pixels[100, 150] = 10, 50
    file, asked = tiff(pixels), []

    def read(url, offset, length):
        asked.append((url[-24:], offset))
        return file[offset:offset+length] if "N00E000" in url else None

    centre = lambda k: (k+.5)*3/192
    lats, lons = 3-centre(np.arange(192)), centre(np.arange(192))
    np.testing.assert_array_equal(landcover.cover(ctx, lats, lons, read), pixels)
    assert not landcover.cover(ctx, lats, lons+3, read).any()
    before = len(asked)
    landcover.cover(ctx, lats, lons, read)
    assert len(asked) == before  # kept on disk


def test_land_is_measured_without_the_sea_and_the_lakes(ctx):
    pixels = np.zeros((192, 192), np.uint8)
    pixels[:, :96], pixels[:96, :48] = 10, 80  # the west is land, but its north has a lake in half of it
    file = tiff(pixels)
    read = lambda url, offset, length: file[offset:offset+length] if "N00E000" in url else None
    found = landcover.land_area(ctx, 0, 0, 3, 3, read)
    assert found["area_km2"] == pytest.approx((3*111.3195)**2, rel=.002)
    assert found["land_percent"] == pytest.approx(37.5, abs=.3)
    assert found["land_km2"] == pytest.approx(found["area_km2"]*.375, rel=.01)
    assert landcover.land_area(ctx, 0, 3, 3, 6, read)["land_km2"] == 0  # only sea: no file
    with pytest.raises(landcover.FeatureError):
        landcover.land_area(ctx, -70, 0, -65, 5, read)


def test_bare_ground_becomes_rock_sand_or_soil():
    n = 60
    codes = np.full((n, n), 60, np.uint8)
    heights = np.full((n, n), 100, np.float32)
    photo = np.full((n, n, 3), (120, 90, 60), np.uint8)
    codes[:, :10], heights[:, :10] = 0, 0  # the sea, with a beach beside it
    heights[:, 10:20] = 3
    photo[:20, 30:] = (120, 120, 122)
    heights[40:, 30:] = 100+np.arange(30)*12
    codes[30, 25] = 10
    land = landcover.refine(codes, heights, 10, photo)
    assert land[30, 5] == ID["water"] and land[30, 14] == ID["sand"]
    assert land[30, 45] == ID["soil"] and land[5, 45] == ID["rock"] and land[50, 45] == ID["rock"]
    assert land[30, 25] == ID["tree"]


def test_the_picture_of_the_map_reads_back_the_same():
    land = np.array([[c[0] for c in landcover.CLASSES]], np.uint8).repeat(3, axis=0)
    np.testing.assert_array_equal(landcover.from_picture(landcover.picture(land)), land)
    assert sum(landcover.shares(land).values()) == pytest.approx(100, abs=.1)
    speck = np.full((9, 9), ID["grass"], np.uint8)
    speck[4, 4] = ID["rock"]
    assert (landcover.cleaned(speck, 1) == ID["grass"]).all() and landcover.cleaned(speck, 0)[4, 4] == ID["rock"]


def graph(size=65):
    land = np.full((size, size), ID["grass"], np.uint8)
    land[:, size//2:] = ID["tree"]
    buffer = io.BytesIO()
    Image.fromarray(landcover.picture(land)).save(buffer, "PNG")
    image = base64.b64encode(buffer.getvalue()).decode()
    return [{"op": "mountain", "amount": 40}, {"op": "textureFile", "amount": 100, "image": image},
            {"op": "landYL", "amount": 0, "a": 1, "set": {"from": "tree", "to": "crop"}}], land


def test_nodes_correct_the_map_and_pick_a_class():
    nodes, land = graph()
    also = {2: None}
    evaluate({"nodes": nodes, "output": 0}, size=129, also=also)
    fixed = landcover.from_picture(np.rint(also[2]*255))
    assert set(np.unique(fixed)) == {ID["grass"], ID["crop"]}  # no third class on the border, though the picture grew
    picked = [*nodes, {"op": "landMaskYL", "amount": 0, "a": 1, "set": {"class": "tree"}}]
    also = {3: None}
    evaluate({"nodes": picked, "output": 0}, size=65, also=also)
    np.testing.assert_array_equal(also[3] > .5, land == ID["tree"])


def test_unity_tiles_carry_the_corrected_map():
    nodes, _ = graph()
    doc = {"graph": {"nodes": nodes, "output": 0}, "terrain": {"size": 129}}
    with zipfile.ZipFile(io.BytesIO(build.files(doc, tiles=2, width=1280))) as z:
        legend = json.loads(z.read("unity/land.json"))
        left, right = (np.asarray(Image.open(io.BytesIO(z.read(f"unity/tiles/{x}_0.land.png")))) for x in (0, 1))
        assert "unity/land.png" in z.namelist()
    assert left.shape == (legend["resolution"],)*2 == (65, 65) and left.dtype == np.uint8
    np.testing.assert_array_equal(left[:, -1], right[:, 0])
    assert left[0, 0] == ID["grass"] and right[0, -1] == ID["crop"]
    assert {c["id"]: c["name"] for c in legend["classes"]}[ID["crop"]] == "crop"
    with zipfile.ZipFile(io.BytesIO(build.files({**doc, "graph": {"nodes": nodes[:1], "output": 0}}, tiles=2))) as z:
        assert not any("land" in name for name in z.namelist() if "/tiles/" in name)


def test_gaps_tell_a_poor_map_from_a_wild_place():
    town = {"built": 10.0, "tree": 20.0}
    assert landcover.gaps(town, 10, road_km=30) == {}
    assert landcover.gaps(town, 10, road_km=3)["few_roads"] == {"road_km": 3, "built_km2": 1.0}
    assert landcover.gaps(town, 10, road_km=3, main_only=True) == {}
    assert landcover.gaps(town, 10, trees=12)["few_trees"] == {"trees": 12, "forest_km2": 2.0}
    assert landcover.gaps({"tree": 100.0}, 0.05, road_km=0, trees=0) == {}
