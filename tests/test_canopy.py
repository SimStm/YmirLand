"""Trees read from a drawn aerial photo: no network."""
import numpy as np
import shapely as sh
from PIL import Image, ImageDraw

from ymirland import canopy

GREY, LAWN, LEAF = (120, 124, 132), (90, 140, 70), (60, 85, 55)


def scene(crowns, size=100, scale=2, cast=0):
    """Grey ground with speckled dark green discs, 2 pixels per metre; ``cast`` shifts green like a badly balanced camera."""
    image = Image.new("RGB", (size*scale, size*scale), GREY)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 160, 60, 199), fill=LAWN)
    for x, z, r in crowns:
        draw.ellipse([v*scale for v in (x-r, z-r, x+r, z+r)], fill=LEAF)
    pixels = np.asarray(image).astype(int)
    noise = np.random.default_rng(1).integers(-16, 17, pixels.shape[:2])[..., None]
    leaf = (pixels == LEAF).all(2)[..., None]
    pixels = pixels+noise*leaf+np.array([0, cast, 0])
    return Image.fromarray(pixels.clip(0, 255).astype(np.uint8))


def street(z=50, width=8, **extra):
    return dict(dict(xyz=[0, 0, z, 100, 0, z], width=width, bridge=False, tunnel=False, **{"class": "residential"}), **extra)


def plant(photo, roads=(), footprints=(), trees=(), water=()):
    return canopy.plant(photo, 100, 100, list(footprints), list(roads), list(water), list(trees), lambda x, z: 7.0)


def test_crowns_are_found_and_lawns_and_roofs_are_not():
    roof = sh.box(60, 10, 80, 30)
    plants, limited = plant(scene([(20, 20, 5), (40, 70, 3.5), (70, 20, 5)]), [street()], [roof])
    assert not limited and len(plants) == 2
    big, small = plants
    assert abs(big["x"]-20) < 2 and abs(big["z"]-20) < 2 and big["crown_m"] > small["crown_m"]
    assert big["y"] == 7 and big["height"] > small["height"] and big["id"].startswith("photo:")
    assert plant(scene([(20, 20, 5)])) == plant(scene([(20, 20, 5)]))


def test_asphalt_sets_the_grey_of_the_photo():
    for cast in (-14, 14):
        assert len(plant(scene([(20, 20, 5)], cast=cast), [street()])[0]) == 1


def test_trunks_leave_the_street():
    tree, = plant(scene([(30, 53, 5)]), [street()])[0]
    assert tree["z"] >= 55 and abs(tree["x"]-30) < 2
    wall = sh.box(0, 54, 100, 60)
    assert not plant(scene([(30, 53, 5)]), [street()], [wall])[0]
    assert abs(plant(scene([(30, 53, 5)]), [street(), street(90)|{"bridge": True}])[0][0]["z"]-55) < 1


def test_mapped_trees_and_water_win():
    photo = scene([(20, 20, 5)])
    assert not plant(photo, [street()], trees=[dict(x=21, z=19)])[0]
    pond = dict(rings=[dict(hole=False, xz=[10, 10, 30, 10, 30, 30, 10, 30])])
    assert not plant(photo, [street()], water=[pond])[0]


def test_limit_and_coarse_photos(monkeypatch):
    photo = scene([(20, 20, 5), (80, 80, 5)])
    monkeypatch.setattr(canopy, "LIMIT", 1)
    plants, limited = plant(photo, [street()])
    assert len(plants) == 1 and limited
    assert plant(photo.resize((60, 60)), [street()]) == ([], False)
