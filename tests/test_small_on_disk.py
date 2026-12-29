"""Regions and packages take little room on disk, and give back what went in."""
import io
import json
import zipfile

import numpy as np
import pytest
from PIL import Image
from .test_region import BOX, ctx, slope, world  # noqa: F401  (fixtures)

from ymirland import geography, mosaic, region
from ymirland.features import run
from ymirland.tiles import codes_of


def hills(side, seed=1):
    x, y = np.meshgrid(np.arange(side), np.arange(side))
    rough = np.random.default_rng(seed).normal(0, .4, (side, side))
    return (900*np.sin(x/90)*np.cos(y/70)+rough).astype(np.float32)


@pytest.mark.parametrize("bits", (16, 32))
def test_differences_give_back_the_same_numbers(bits):
    top = 2**(bits-1)
    rng = np.random.default_rng(3)
    for values in (rng.integers(0, 2**16, (65, 65)), np.zeros((33, 33), int), np.full((33, 33), 65535),
                   np.indices((129, 129)).sum(0) % 2*65535):
        assert (mosaic.unpack(mosaic.pack(values, bits), len(values), bits) == values).all()
    if bits == 32:
        deep = rng.integers(-11_000*1024, 9_000*1024, (64, 64))
        assert (mosaic.unpack(mosaic.pack(deep, 32), 64, 32).astype(np.int32) == deep).all() and top > 9_000*1024


def test_heights_of_the_map_tiles_come_back_exact_and_small(tmp_path):
    field = np.rint(hills(1024)*256)/np.float32(256)
    store = mosaic.Mosaic(tmp_path/"heights", 6, 4, 4)
    store.put(0, 0, field)
    store.put(4, 0, field[:, :512])  # the last piece of a row is narrower
    assert store.shape == (1024, 1536) and store.dtype == np.float32
    np.testing.assert_array_equal(store[:, :1024], field)
    np.testing.assert_array_equal(store[200:900, 900:1300], np.hstack([field, field[:, :512]])[200:900, 900:1300])
    assert store[511, 1030] == field[511, 6] and store[-1, -1] == field[-1, 511]
    assert (tmp_path/"heights"/"0_0").stat().st_size < field.nbytes*.4
    assert store.max() == field.max()
    # A finer source is kept to half a millimetre.
    fine = field+np.float32(.0013)
    store.put(0, 0, fine)
    assert 0 < np.abs(store[:1024, :1024]-fine).max() <= .00055


def test_a_piece_that_has_not_come_reads_as_zeros(tmp_path):
    store = mosaic.Mosaic(tmp_path/"heights", 8, 4, 4)
    store.put(4, 0, np.full((1024, 1024), 7, np.float32))
    assert store[5, 1000:1050].tolist() == [0]*24+[7]*26


def test_the_photo_keeps_the_files_of_the_service(tmp_path):
    noise = np.random.default_rng(5).integers(60, 160, (512, 512, 3), np.uint8)
    files, whole = {}, np.empty_like(noise)
    for c in range(2):
        for r in range(2):
            at = np.s_[r*256:(r+1)*256, c*256:(c+1)*256]
            stream = io.BytesIO()
            Image.fromarray(noise[at]).save(stream, "JPEG", quality=60)
            files[c, r] = stream.getvalue()
            whole[at] = np.asarray(Image.open(stream).convert("RGB"))
    store = mosaic.Mosaic(tmp_path/"photo", 2, 2, 4, 256, True)
    store.put(0, 0, whole, files)
    np.testing.assert_array_equal(store[:, :], whole)  # decoded once, never pressed again
    assert (tmp_path/"photo"/"0_0").stat().st_size < sum(map(len, files.values()))+400
    del files[1, 1]  # not the whole piece: it is written again
    store.put(0, 0, whole, files)
    assert np.abs(store[:, :].astype(int)-whole).mean() < 2


def test_a_photo_with_some_files_missing_is_not_stretched(tmp_path):
    """Four files of a piece of sixteen tiles: neither taken for the whole piece, nor looked up where there is none."""
    tones = np.arange(16, dtype=np.uint8).reshape(4, 4)*15
    whole = np.repeat(np.repeat(tones, 256, 0), 256, 1)[..., None].repeat(3, 2)
    def files(keys):
        found = {}
        for c, r in keys:
            stream = io.BytesIO()
            Image.fromarray(whole[r*256:(r+1)*256, c*256:(c+1)*256]).save(stream, "JPEG", quality=95)
            found[c, r] = stream.getvalue()
        return found
    for keys in ([(0, 0), (1, 0), (0, 1), (1, 1)], [(1, 1), (0, 1), (1, 2), (0, 3)], [(3, 3)]):
        store = mosaic.Mosaic(tmp_path/"photo", 4, 4, 4, 256, True)
        store.put(0, 0, whole, files(keys))
        assert np.abs(store[:, :].astype(int)-whole).max() < 4


def test_roads_of_a_large_region_come_in_the_order_of_the_map():
    from ymirland.city import place
    def way(lat, lon):
        return {"type": "way", "id": 1, "geometry": [{"lat": lat, "lon": lon}, {"lat": 0, "lon": 0}]}
    assert place(way(35.01, 139.01)) == place(way(35.04, 139.04)) < place(way(35.01, 139.06)) < place(way(35.06, 139.01))
    assert place({"type": "node", "lat": 35.01, "lon": 139.01}) == place(way(35.01, 139.01))
    assert place({"type": "relation", "members": [{"geometry": way(35.01, 139.01)["geometry"]}]}) == place(way(35.01, 139.01))
    assert place({"type": "way"}) == (0, 0)


def test_the_photo_source_hands_over_its_files(ctx, monkeypatch):  # noqa: F811
    stream = io.BytesIO()
    Image.new("RGB", (256, 256), (40, 90, 30)).save(stream, "JPEG")
    monkeypatch.setattr(geography, "fetch", lambda *_, **__: stream.getvalue())
    files = {}
    photo, _ = geography._imagery(ctx, "eox", 12, 100, 200, 2, 3, 0, files=files)
    assert photo.size == (512, 768) and sorted(files) == [(c, r) for c in range(2) for r in range(3)]
    files = {}
    geography._imagery(ctx, "eox", 18, 100, 200, 1, 1, 0, files=files)  # enlarged from a coarser tile
    assert files == {}


def test_a_region_of_before_goes_on_with_its_plain_files(ctx, world):  # noqa: F811
    new = run(ctx, "import_region", {**BOX, "spacing": 40, "name": "New"})
    field = np.array(region.cropped(ctx, region.load(ctx, new["id"]))[0])
    at = region.folder(ctx, new["id"])
    heights, photo = region.arrays(ctx, region.load(ctx, new["id"]))
    np.array(heights).tofile(at/"heights.f32")
    np.array(photo).tofile(at/"photo.rgb")
    data = json.loads((at/"region.json").read_text(encoding="utf-8"))
    first = next(iter(data["elevation"]))
    data.update(version=1, complete=False, joined=False)
    data["elevation"][first] = data["imagery"][first] = "waiting"
    (at/"region.json").write_text(json.dumps(data), encoding="utf-8")
    for old in ("heights", "photo"):
        for file in (at/old).iterdir():
            file.unlink()
        (at/old).rmdir()
    assert [r["id"] for r in region.listing(ctx)] == [new["id"]]
    again = run(ctx, "import_region", {**BOX, "spacing": 40, "name": "New"})
    assert again["complete"] and not (at/"heights").exists()
    np.testing.assert_allclose(np.array(region.cropped(ctx, region.load(ctx, new["id"]))[0]), field, rtol=0, atol=.0006)
    assert run(ctx, "export_region", {"region": new["id"], "tiles": 2, "tile_resolution": 257, "land": False})["bytes"] > 0


def test_tiles_of_open_sea_have_fewer_samples_and_still_meet(ctx, world, monkeypatch):  # noqa: F811
    def shore(ctx, name, zoom, left, top, width, height):
        plane = slope(zoom, left, top, width, height)
        rough = np.sin(plane/shore.wave)*shore.rough  # a sea floor with hills smaller than the few samples can follow
        return (plane-shore.level+rough).astype(np.float32), ["relief credit"]
    x = slope(*(lambda f: (f["zoom"], f["left"], f["top"], f["width"], f["height"]))(region.plan(ctx, **BOX, spacing=40)["frame"]))
    shore.level = float(x.min()*.4+x.max()*.6)  # the north-west is under water
    shore.wave, shore.rough = float(np.ptp(x))/300, float(np.ptp(x))/200
    monkeypatch.setattr(geography, "_elevation", shore)
    made = run(ctx, "import_region", {**BOX, "spacing": 40, "name": "Shore"})
    out = run(ctx, "export_region", {"region": made["id"], "tiles": 4, "tile_resolution": 257, "land": False})
    with zipfile.ZipFile(out["file"]) as archive:
        spec = json.loads(archive.read("unity/terrain.json"))
        assert spec["version"] == 2 and "0_0" in spec["sea"] and "3_3" not in spec["sea"] and 0 < len(spec["sea"]) < 16
        assert spec["seaResolution"] == 33 and spec["seaColorResolution"] == 32
        side = lambda k: 33 if k in spec["sea"] else 257  # noqa: E731
        tiles = {k: codes_of(archive.read(f"unity/tiles/{k}.r16z"), side(k)) for k in (f"{x}_{y}" for x in range(4) for y in range(4))}
        for x in range(4):
            for y in range(4):
                here = tiles[f"{x}_{y}"]
                assert Image.open(io.BytesIO(archive.read(f"unity/tiles/{x}_{y}.jpg"))).size[0] == (32 if len(here) == 33 else 256)
                for there, a, b in ((tiles.get(f"{x+1}_{y}"), here[:, -1], 0), (tiles.get(f"{x}_{y+1}"), here[-1], 1)):
                    if there is None:
                        continue
                    b = there[0] if b else there[:, 0]
                    most = max(len(a), len(b))
                    a, b = (np.interp(np.linspace(0, len(e)-1, most), np.arange(len(e)), e) for e in (a, b))
                    np.testing.assert_allclose(a, b, rtol=0, atol=.51)  # every sample, not only the shared ones
                if len(here) == 33:
                    assert here.max()/65535*spec["height"]+spec["baseY"] < region.DEEP
