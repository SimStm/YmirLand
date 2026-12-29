"""Relief from an elevation service: blocks it leaves out, level water, and the comparison with a second source."""
import struct
from io import BytesIO

import numpy as np
import pytest
from PIL import Image

from ymirland import geography
from ymirland.features import Context, FeatureError
from ymirland.home import Home


@pytest.fixture
def ctx(tmp_path):
    h = Home(tmp_path / "home")
    h.ensure()
    return Context(h)


def tiled(heights, west=0., north=1., step=.001, side=64, absent=()):
    """A tiled float GeoTIFF such as an ArcGIS image server writes: the blocks in ``absent`` have no data in the file."""
    rows, columns = (v//side for v in heights.shape)
    entries = 12
    doubles = struct.pack("<3d", step, step, 0) + struct.pack("<6d", 0, 0, 0, west, north, 0)
    at = 8 + 2 + entries*12 + 4
    lists = at + len(doubles)
    start = lists + rows*columns*8
    offsets, counts, body = [], [], b""
    for r in range(rows):
        for c in range(columns):
            if (r, c) in absent:
                offsets.append(0)
                counts.append(0)
                continue
            offsets.append(start+len(body))
            counts.append(side*side*4)
            body += heights[r*side:(r+1)*side, c*side:(c+1)*side].astype("<f4").tobytes()
    n = len(offsets)
    tags = [(256, 4, 1, heights.shape[1]), (257, 4, 1, heights.shape[0]), (258, 3, 1, 32), (259, 3, 1, 1), (262, 3, 1, 1),
            (277, 3, 1, 1), (322, 3, 1, side), (323, 3, 1, side), (324, 4, n, lists), (325, 4, n, lists+n*4),
            (339, 3, 1, 3), (33550, 12, 3, at)]
    tags.append((33922, 12, 6, at+24))
    head = b"II*\0" + struct.pack("<I", 8) + struct.pack("<H", len(tags))
    shift = (len(tags)-entries)*12
    out = head
    for tag, kind, count, value in tags:
        if tag in (324, 325, 33550, 33922):
            value += shift
        out += struct.pack("<HHI", tag, kind, count) + (struct.pack("<HH", value, 0) if kind == 3 else struct.pack("<I", value))
    out += struct.pack("<I", 0) + doubles
    out += struct.pack(f"<{n}I", *(o and o+shift for o in offsets)) + struct.pack(f"<{n}I", *counts)
    return out + body


def island(n=384):
    y, x = np.mgrid[:n, :n]/(n/2) - 1
    rough = np.random.default_rng(3).normal(size=(n, n))*4
    h = np.maximum(0, 900*(1-3*np.hypot(x, y)) + 60*np.sin(x*70)*np.cos(y*60) + rough)
    return np.where(np.hypot(x, y) < .32, h, 0).astype(np.float32)


def test_blocks_left_out_of_the_file_are_sea_and_the_island_stays_sharp():
    h = island()
    empty = {(r, c) for r in range(6) for c in range(6) if not h[r*64:r*64+64, c*64:c*64+64].any()}
    assert len(empty) > 20
    data = tiled(h, absent=empty)
    with Image.open(BytesIO(data)) as raw:  # what the file gives without care: its own header, once per empty block
        with np.errstate(invalid="ignore"):
            assert (np.asarray(raw)[:64, :64] != 0).any()
    grid, west, north, dx, dy = geography.geotiff_grid(data)
    np.testing.assert_array_equal(grid, h)
    assert (west, north, dx) == (0, 1, .001)
    assert np.isnan(geography.geotiff_grid(data, fill=False)[0][:64, :64]).all()


def test_block_left_out_of_high_ground_is_filled_from_around_it():
    y, x = np.mgrid[:256, :256].astype(np.float32)
    h = 800 + x*.5 + y*.25
    grid = geography.geotiff_grid(tiled(h, absent={(1, 1)}))[0]
    hole = grid[64:128, 64:128]
    assert 800 < hole.min() and hole.max() < 1000
    # On a coast with a missing block inland, each one gets what lies around it.
    h[:, 192:] = 0
    grid = geography.geotiff_grid(tiled(h, absent={(1, 0), (1, 3)}))[0]
    assert grid[64:128, :64].min() > 700 and not grid[64:128, 192:].any()


def test_file_with_nothing_in_it_is_no_data():
    with pytest.raises(FeatureError, match="has no data"):
        geography.geotiff_grid(tiled(np.zeros((128, 128), np.float32), absent={(r, c) for r in (0, 1) for c in (0, 1)}))


def test_level_water_is_not_an_enlargement():
    h = island()
    assert np.mean(np.diff(h, axis=0) == 0) > .8
    np.testing.assert_array_equal(geography.destair(h), h)
    lake = np.random.default_rng(1).normal(300, 20, (256, 256)).astype(np.float32)
    lake[40:200, 30:230] = 281.5
    np.testing.assert_array_equal(geography.destair(lake), lake)


def test_enlarged_relief_beside_the_sea_is_still_smoothed():
    small = island(96)
    enlarged = np.repeat(np.repeat(small, 4, axis=0), 4, axis=1)
    smooth = geography.destair(enlarged)
    land = np.repeat(np.repeat(small > 50, 4, axis=0), 4, axis=1)
    assert np.mean(np.diff(smooth, axis=0)[land[1:] & land[:-1]] == 0) < .05
    assert smooth.max() > .8*small.max()


@pytest.mark.parametrize("change,differs", [(lambda h: h, False), (lambda h: h*.75, True),
                                            (lambda h: geography.box_blur(h, 40), True)])
def test_relief_is_compared_with_a_second_source(ctx, monkeypatch, change, differs):
    whole = island(1024)

    def tiles(ctx_, zoom, left, top, width, height, secret="", load=None, limit=None):
        side = 1024 >> (12-zoom)
        assert width*height <= 4
        view = np.asarray(Image.fromarray(whole).resize((side, side), Image.BOX))
        ox, oy = left - (400 >> 12-zoom), top - (800 >> 12-zoom)
        return view[oy*256:(oy+height)*256, ox*256:(ox+width)*256]

    monkeypatch.setattr(geography, "terrain_tiles", tiles)
    report = geography.relief_check(ctx, change(whole), 12, 400, 800, 4, 4)
    assert report["differs"] is differs
    assert report["reference_top_m"] > 700


def test_shore_blended_with_the_no_data_marker():
    """The French service interpolates between its -99999 and the shore."""
    from tests.test_keys import geotiff
    y, x = np.mgrid[:200, :200].astype(np.float32)
    h = np.maximum(120 - x, 0)*3 + np.sin(y/7) + 2
    h[:, 120:] = -99999
    h[:, 119] = .92*h[:, 119] - .08*99999
    h[::3, 118] -= 60
    grid = geography.geotiff_grid(geotiff(h, 6, 43, .0001))[0]
    assert grid.min() > -1
    assert grid[:, 125:].max() < 12  # sea level off the shore, not the mean of the hills
    np.testing.assert_array_equal(grid[:, :110], h[:, :110])


def test_threads_of_false_depth_are_mended_and_deep_ground_stays():
    y, x = np.mgrid[:256, :256].astype(np.float32)
    h = np.where(x < 128, 3 + np.sin(y/9), -(x-128)*4)  # a shore, and a sea floor down to -500 m
    torn = h.copy()
    torn[100:220, 60:64] = -10850
    torn[100, 40:64] = -1472
    torn[0:4, 90] = -8757  # at the border of the block
    mended = geography.mend_tears(torn)
    assert np.abs(mended-h).max() < 1.1
    np.testing.assert_array_equal(mended[:, 134:], h[:, 134:])
    basin = np.full((256, 256), 20, np.float32)
    basin[60:180, 60:180] = -420  # wide and deep, like the shore of the Dead Sea
    np.testing.assert_array_equal(geography.mend_tears(basin), basin)


def test_single_false_peaks_are_cut_and_mountains_stay():
    y, x = np.mgrid[:256, :256].astype(np.float32)
    h = np.maximum(0, 3700 - np.hypot(x-128, y-128)*200)  # a cone of 40 degrees at 240 m a sample
    torn = h.copy()
    torn[20, 30], torn[20, 31], torn[0, 200], torn[200, 128] = 32767, 1835, 12581, 5729
    mended = geography.cut_spikes(torn, 240)
    np.testing.assert_allclose(mended, h, atol=300)
    assert mended.max() == h.max()
    np.testing.assert_array_equal(geography.cut_spikes(h, 240), h)


def test_false_land_in_the_sea_goes_down_to_the_level_of_the_sea(monkeypatch):
    from ymirland import copernicus
    asked = []
    y, x = np.mgrid[:256, :256].astype(np.float32)
    real = np.maximum(150-x, 0)  # a coast at x = 150

    def heights(ctx, lats, lons, read=None):
        asked.append(1)
        return real.copy(), {"models_m": [30], "ocean_tiles": 0, "bytes": 0}

    monkeypatch.setattr(copernicus, "heights", heights)
    field = np.where(x < 150, real+2, -20)
    field[96:160, 170:234] = 90  # land spread into the water
    clean, credits = geography.clear_sea(None, field, 12, 2000, 1200, 1, 1)
    assert clean[96:160, 170:234].max() == 0 and credits
    np.testing.assert_array_equal(clean[:, :150], field[:, :150])  # the land stays as Terrarium has it
    assert clean[0, 200] == -20  # and so does the sea floor

    inland = field*0 + 300
    assert geography.clear_sea(None, inland, 12, 2000, 1200, 1, 1)[0] is inland and len(asked) == 1

    def broken(*a, **k):
        raise OSError("no network")

    monkeypatch.setattr(copernicus, "heights", broken)
    assert geography.clear_sea(None, field, 12, 2000, 1200, 1, 1)[0] is field
