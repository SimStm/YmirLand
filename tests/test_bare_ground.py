import json
import math

import numpy as np
import pytest

from ymirland import bare_ground, geography
from ymirland.features import Context
from ymirland.home import Home

ZOOM = 15
SIDE = 256
UNIT = 156543.03392/2**ZOOM
ORIGIN = 256*2**(ZOOM-1)
META = dict(zoom=ZOOM, pixel_origin=[ORIGIN, ORIGIN], width=SIDE, height=SIDE, requested_bbox_4326=[-.01, 0, 0, .01],
            credits=["", "", ""])


@pytest.fixture
def ctx(tmp_path):
    home = Home(tmp_path / "home")
    home.ensure()
    return Context(home)


def block(x, z, size, height, **tags):
    """A square building, in metres from the northwest corner."""
    def point(px, pz):
        return dict(lon=px/UNIT/ORIGIN*180, lat=math.degrees(math.atan(math.sinh(-pz/UNIT/ORIGIN*math.pi))))
    corners = [(x, z), (x+size, z), (x+size, z+size), (x, z+size), (x, z)]
    return dict(type="way", id=int(x*1000+z), tags=dict(building="yes", height=str(height), **tags),
                geometry=[point(*c) for c in corners])


def bump(x, z, radius, height):
    at = (np.arange(SIDE)+.5)*UNIT
    return (height*np.exp(-((at-x)**2 + (at[:, None]-z)**2)/(2*radius**2))).astype(np.float32)


def slope():
    return np.tile(np.arange(SIDE)*UNIT*.05, (SIDE, 1)).astype(np.float32)


def towers(height=60):
    return dict(elements=[block(560+dx, 560+dz, 30, height) for dx in (-60, 0, 60) for dz in (-60, 0, 60)])


def test_hill_under_towers_goes_and_the_slope_stays():
    ground = slope()
    field, report = bare_ground.clean(ground+bump(575, 575, 45, 40), towers(), META, UNIT)
    assert 30 < report["lowered_max_m"] <= 41
    centre = int(575/UNIT)
    assert abs(field[centre, centre]-ground[centre, centre]) < 10
    assert np.abs(field-ground)[:40].max() < .5  # far from the towers nothing moved


def test_real_hills_stay():
    ground = slope()
    hill = ground+bump(575, 575, 45, 40)
    for data in (dict(elements=[]), towers(9)):  # no towers, only houses
        field, report = bare_ground.clean(hill, data, META, UNIT)
        assert report is None and field is hill
    wide = ground+bump(575, 575, 300, 60)  # wider than the disc, with towers on it
    field, _ = bare_ground.clean(wide, towers(), META, UNIT)
    assert np.abs(field-wide).max() < 12
    coarse, report = bare_ground.clean(hill, towers(), META, 60)
    assert report is None and coarse is hill


def test_bad_elements_and_relations():
    ring = block(500, 500, 100, 50)
    data = dict(elements=[None, {}, dict(type="way", tags=dict(building="yes", height="50")),
                          dict(type="relation", id=1, tags=ring["tags"], members=[
                              dict(type="way", role="outer", geometry=ring["geometry"]), dict(type="node", ref=3)])])
    share = bare_ground.tall_buildings(data, META, (SIDE, SIDE))
    assert share.sum()*UNIT**2 == pytest.approx(100*100, rel=.1)


def test_disc_matches_a_plain_search():
    heights = np.random.default_rng(3).random((23, 19))
    for radius in (1, 2.5, 5):
        for pick in (np.minimum, np.maximum):
            padded = np.pad(heights, 5, mode="edge")
            near = [padded[5+j:5+j+23, 5+i:5+i+19] for j in range(-5, 6) for i in range(-5, 6) if i*i+j*j <= radius**2]
            np.testing.assert_array_equal(bare_ground._disc(heights, radius, pick), pick.reduce(near))


@pytest.mark.parametrize("names,expected", [("srtm/S24W047.tif, gmted/x.tif", True), ("eudem/a.tif", True),
                                            ("ned13/imgn44w080_13.tif", False), ("nzlinz/a.tif, srtm/b.tif", False), ("", False)])
def test_surveys(ctx, monkeypatch, names, expected):
    asked = []
    monkeypatch.setattr(geography, "fetch", lambda ctx, url, **kw: asked.append(url) or names.encode())
    assert bare_ground.holds_buildings(ctx, "terrarium", 16, 0, 0, 2, 2) is expected
    assert asked == ["https://s3.amazonaws.com/elevation-tiles-prod/terrarium/15/0/0.png#sources"]
    assert bare_ground.holds_buildings(ctx, "copernicus", 14, 0, 0, 1, 1)
    assert not bare_ground.holds_buildings(ctx, "usgs3dep", 14, 0, 0, 1, 1)


def extract(ctx, monkeypatch, names=b"srtm/N00E000.tif", **options):
    field = slope()+bump(575, 575, 45, 40)
    monkeypatch.setattr(geography, "_elevation", lambda ctx, name, zoom, left, top, w, h: (np.tile(field, (h, w)), ["relief"]))
    from PIL import Image
    monkeypatch.setattr(geography, "_imagery", lambda ctx, name, zoom, left, top, w, h, *a: (Image.new("RGB", (w*256, h*256)), []))

    def fetch(ctx, url, *args, **kw):
        if url.endswith("#sources"):
            if isinstance(names, Exception):
                raise names
            return names
        return json.dumps(towers()).encode()
    monkeypatch.setattr(geography, "fetch", fetch)
    end = 360/2**ZOOM
    south = -math.degrees(math.atan(math.sinh(2*math.pi/2**ZOOM)))
    return geography.extract(ctx, south*.99999, end*.00001, -end*.00001, end*.99999, ZOOM, True, **options)


def test_extract(ctx, monkeypatch):
    clean = extract(ctx, monkeypatch)
    raw = extract(ctx, monkeypatch, bare_ground=False)
    bare = extract(ctx, monkeypatch, b"ned13/a.tif")
    lost = extract(ctx, monkeypatch, OSError("offline"))
    assert clean["metadata"]["bare_ground"]["lowered_max_m"] > 30
    assert clean["max_m"] == clean["metadata"]["max_m"] < raw["max_m"]
    assert clean["city"]["frame"]["datum_m"] == pytest.approx(clean["min_m"])
    lowest = [max(b["base_y"] for b in r["city"]["buildings"]) for r in (clean, raw)]
    assert lowest[0] < lowest[1]-20  # the buildings stand on the new ground
    assert "bare_ground" not in raw["metadata"] and "bare_ground" not in bare["metadata"]
    assert raw["png"] == bare["png"] == lost["png"]
    assert lost["metadata"]["bare_ground"] == {"unavailable": "offline"}
