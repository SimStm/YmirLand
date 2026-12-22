"""Copernicus DEM reader on small Cloud Optimized GeoTIFFs written here, in the public bucket's layout (no network)."""
import io
import struct
import zlib

import numpy as np
import pytest
from PIL import Image

import ymirland.api  # noqa: F401  (registers features)
from ymirland import copernicus, geography
from ymirland.features import Context, FeatureError
from ymirland.home import Home


def height(lat, lon):
    return 500 + 40*(lat+23) + 25*(lon+46)


def predictor(block):
    """The floating point predictor (3): big-endian bytes as four planes per row, differenced."""
    h, w = block.shape
    planes = block.astype(">f4").view(np.uint8).reshape(h, w, 4).transpose(0, 2, 1).reshape(h, w*4)
    return np.diff(planes, axis=1, prepend=np.zeros((h, 1), np.uint8)).astype(np.uint8).tobytes()


def cog(lat, lon, rows=64, cols=64, block=32, field=height):
    """A tile of the degree at (lat, lon): pixels are points from the north-west corner, plus one averaged overview."""
    base = field(lat+1 - np.arange(rows)[:, None]/rows, lon + np.arange(cols)[None, :]/cols).astype(np.float32)
    levels = [base, base.reshape(rows//2, 2, cols//2, 2).mean(axis=(1, 3))]
    blocks = []
    for grid in levels:
        full = np.zeros((-(-grid.shape[0]//block)*block, -(-grid.shape[1]//block)*block), np.float32)
        full[:grid.shape[0], :grid.shape[1]] = grid
        blocks.append([zlib.compress(predictor(full[y:y+block, x:x+block]))
                       for y in range(0, full.shape[0], block) for x in range(0, full.shape[1], block)])

    def directory(at, grid, offsets, sizes, geo):
        tags = [(256, 3, [grid.shape[1]]), (257, 3, [grid.shape[0]]), (258, 3, [32]), (259, 3, [8]), (317, 3, [3]),
                (322, 3, [block]), (323, 3, [block]), (324, 4, offsets), (325, 4, sizes), (339, 3, [3])]
        if geo:
            tags += [(33550, 12, [1/cols, 1/rows, 0.0]), (33922, 12, [0.0, 0.0, 0.0, float(lon), float(lat+1), 0.0]),
                     (34735, 3, [1, 1, 0, 1, 1025, 0, 1, 2])]
        extra, entries = b"", b""
        start = at + 2 + 12*len(tags) + 4
        for tag, kind, values in tags:
            data = struct.pack(f"<{len(values)}{ {3: 'H', 4: 'I', 12: 'd'}[kind]}", *values)
            if len(data) > 4:
                entries += struct.pack("<HHII", tag, kind, len(values), start+len(extra))
                extra += data
            else:
                entries += struct.pack("<HHI", tag, kind, len(values)) + data.ljust(4, b"\0")
        return struct.pack("<H", len(tags)) + entries, extra

    def lay(data_at):
        offsets, at = [], data_at
        for group in blocks:
            offsets.append([])
            for data in group:
                offsets[-1].append(at)
                at += len(data)
        ifds, at = b"", 8
        for i, grid in enumerate(levels):
            head, extra = directory(at, grid, offsets[i], [len(d) for d in blocks[i]], i == 0)
            size = len(head) + 4 + len(extra)
            ifds += head + struct.pack("<I", at+size if i+1 < len(levels) else 0) + extra
            at += size
        return b"II*\0" + struct.pack("<I", 8) + ifds
    head = lay(len(lay(0)))
    return head + b"".join(d for group in blocks for d in group)


class Bucket:
    """Fake of ``copernicus.read_range``: files by (metres, lat, lon), counting reads."""

    def __init__(self, files):
        self.files = {copernicus.tile_url(*key): data for key, data in files.items()}
        self.reads = []

    def __call__(self, url, offset, length):
        self.reads.append((url, offset))
        data = self.files.get(url)
        return None if data is None else data[offset:offset+length]


def context(tmp_path):
    home = Home(tmp_path / "home")
    home.ensure()
    return Context(home)


def test_tile_names_follow_the_south_west_corner():
    assert copernicus.tile_url(30, -24, -47).endswith("/Copernicus_DSM_COG_10_S24_00_W047_00_DEM.tif")
    assert copernicus.tile_url(90, 40, 44).startswith("https://copernicus-dem-90m.s3.")
    assert "COG_30_N40_00_E044_00" in copernicus.tile_url(90, 40, 44)


def test_the_block_decoder_undoes_the_float_predictor():
    values = np.linspace(-430, 8800, 64, dtype=np.float32).reshape(8, 8)
    assert np.array_equal(copernicus.decode_block(zlib.compress(predictor(values)), 8, 8), values)
    with pytest.raises(ValueError):
        copernicus.decode_block(zlib.compress(b"short"), 8, 8)


def test_pixel_centres_and_seams_across_four_tiles(tmp_path):
    bucket = Bucket({(30, lat, lon): cog(lat, lon) for lat in (-24, -23) for lon in (-47, -46)})
    lats, lons = -23 - np.arange(-3, 4)/64, -46 + np.arange(-3, 4)/64
    grid, info = copernicus.heights(context(tmp_path), lats, lons, read=bucket)
    assert np.allclose(grid, height(lats[:, None], lons[None, :]), atol=1e-3)
    assert info["models_m"] == [30] and info["ocean_tiles"] == 0
    # Between centres, and with the point spacing of the averaged overview: a linear field comes back unchanged.
    for count in (41, 3):
        lats, lons = np.linspace(-22.9, -23.1, count), np.linspace(-46.1, -45.9, count)
        grid, _ = copernicus.heights(context(tmp_path), lats, lons, read=bucket)
        assert np.allclose(grid, height(lats[:, None], lons[None, :]), atol=1e-3)


def test_only_the_needed_blocks_are_read_and_the_area_is_cached(tmp_path):
    bucket = Bucket({(30, -24, -47): cog(-24, -47)})
    lats, lons = np.linspace(-23.10, -23.20, 8), np.linspace(-46.90, -46.80, 8)
    ctx = context(tmp_path)
    first, info = copernicus.heights(ctx, lats, lons, read=bucket)
    assert len(bucket.reads) == 2 and info["bytes"] > 0  # the header and one block of the full-resolution level

    def offline(*args):
        raise AssertionError("network used")
    again, info = copernicus.heights(ctx, lats, lons, read=offline)
    assert np.array_equal(first, again) and info["bytes"] == 0
    assert len(geography.cache_files(ctx)) == 2


def test_ocean_is_zero_and_unreleased_tiles_come_from_glo90(tmp_path):
    flat = lambda lat, lon: np.full(np.broadcast_shapes(lat.shape, lon.shape), 100.0)  # noqa: E731
    bucket = Bucket({(30, -24, -47): cog(-24, -47, field=flat), (90, -24, -46): cog(-24, -46, 32, 32, field=flat)})
    lats, lons = np.array([-23.5]), np.array([-46.5, -45.5, -44.5])
    ctx = context(tmp_path)
    grid, info = copernicus.heights(ctx, lats, lons, read=bucket)
    assert np.allclose(grid, [[100, 100, 0]]) and info["ocean_tiles"] == 1 and info["models_m"] == [30, 90]
    assert [c.split()[3] for c in copernicus.credits(info)] == ["WorldDEM-30", "WorldDEM-90"]
    bucket.reads.clear()
    copernicus.heights(ctx, lats, lons, read=bucket)
    assert not bucket.reads  # a missing degree is remembered too


def test_a_failed_download_caches_nothing(tmp_path):
    whole = cog(-24, -47)
    lats, lons = np.array([-23.1]), np.array([-46.9])
    ctx = context(tmp_path)

    def cut(url, offset, length):  # the header arrives, the block comes short
        return whole[offset:offset+length] if offset == 0 else whole[offset:offset+length//2]
    with pytest.raises(ValueError):
        copernicus.heights(ctx, lats, lons, read=cut)
    assert len(geography.cache_files(ctx)) == 1  # the header only
    grid, _ = copernicus.heights(ctx, lats, lons, read=Bucket({(30, -24, -47): whole}))
    assert np.allclose(grid, height(-23.1, -46.9), atol=1e-3)


def test_narrower_tiles_toward_the_poles_keep_the_seam(tmp_path):
    field = lambda lat, lon: 100 + 10*lat + 10*lon  # noqa: E731
    bucket = Bucket({(30, 49, 10): cog(49, 10, 64, 64, field=field), (30, 50, 10): cog(50, 10, 64, 48, field=field)})
    lats, lons = np.linspace(50.1, 49.9, 21), np.linspace(10.3, 10.6, 21)
    grid, _ = copernicus.heights(context(tmp_path), lats, lons, read=bucket)
    assert np.abs(grid - field(lats[:, None], lons[None, :])).max() < .15  # half a pixel of the other width


def test_a_wide_low_zoom_area_reads_small_overviews(tmp_path):
    bucket = Bucket({(30, lat, lon): cog(lat, lon) for lat in range(-27, -20) for lon in range(-49, -42)})
    lats, lons = np.linspace(-20.6, -25.4, 6), np.linspace(-47.4, -42.6, 6)  # 6 x 6 degrees, one point per degree
    grid, _ = copernicus.heights(context(tmp_path), lats, lons, read=bucket)
    assert np.allclose(grid, height(lats[:, None], lons[None, :]), atol=1e-2)


def test_large_areas_are_refused(tmp_path):
    with pytest.raises(FeatureError, match="too large"):
        copernicus.heights(context(tmp_path), np.linspace(10, 0, 20), np.linspace(0, 10, 20), read=Bucket({}))


def test_extract_uses_copernicus_heights_and_credit(tmp_path, monkeypatch):
    bucket = Bucket({(30, -24, -47): cog(-24, -47)})
    monkeypatch.setattr(copernicus, "read_range", bucket)
    tile = io.BytesIO()
    Image.new("RGB", (256, 256), (128, 1, 0)).save(tile, format="PNG")
    asked = []

    def fetch(ctx, url, **kwargs):
        asked.append(url)
        return tile.getvalue()
    monkeypatch.setattr(geography, "fetch", fetch)
    result = geography.extract(context(tmp_path), -23.56, -46.67, -23.54, -46.65, zoom=14, elevation="copernicus")
    meta = result["metadata"]
    assert meta["sources"]["elevation"] == "copernicus"
    assert meta["min_m"] == pytest.approx(height(-23.56, -46.67), abs=.5)
    assert meta["max_m"] == pytest.approx(height(-23.54, -46.65), abs=.5)
    assert any("Copernicus WorldDEM-30" in c and "do not incur any liability" in c for c in meta["credits"])
    assert not [u for u in asked if "terrarium" in u]
    with pytest.raises(FeatureError, match="above 14"):
        geography.extract(context(tmp_path), -23.56, -46.67, -23.54, -46.65, zoom=15, elevation="copernicus")
