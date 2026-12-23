"""EXR, 32-bit TIFF and GLB: read back, every digit of the heights is there."""
import io
import json
import struct
import zipfile

import numpy as np
import pytest
from PIL import Image

from ymirland import exchange
from ymirland.build import files
from ymirland.build_cost import estimate
from ymirland.features import FeatureError
from ymirland.height_files import node, read
from ymirland.shading import normals

SOURCE = {"graph": {"nodes": [{"op": "mountain", "amount": 38}, {"op": "slopeYL", "a": 0, "amount": 50, "export": True}], "output": 0},
          "terrain": {"size": 257}}


def package(doc=SOURCE, **options):
    return zipfile.ZipFile(io.BytesIO(files(doc, width=1024, **options)))


def test_the_same_heights_in_every_format():
    with package(formats=["exr", "tiff"]) as z:
        heights = np.load(io.BytesIO(z.read("height.npy")))
        steps = (heights-heights.min())/np.ptp(heights).astype(np.float64)*65535
        assert heights.dtype == np.float32 and np.abs(steps-np.rint(steps)).mean() > .15  # not rounded to 16 bits on the way
        for name in ("height.exr", "height.tif"):
            grid = read(name, z.read(name))
            assert np.array_equal(grid.z, heights) and grid.metric
        assert read("height.tif", z.read("height.tif")).step == 4
        assert {"layers/02-slope.exr", "layers/02-slope.tif"} <= set(z.namelist())
        mask = read("a.exr", z.read("layers/02-slope.exr")).z
        assert 0 <= mask.min() and mask.max() <= 1
        assert node("height.exr", z.read("height.exr"))["node"]["high"] == pytest.approx(float(heights.max()), abs=.001)
    with package() as z:
        assert not [n for n in z.namelist() if n.endswith((".exr", ".tif", ".glb"))]


def test_a_mask_output():
    with package({**SOURCE, "graph": {**SOURCE["graph"], "output": 1}}, formats=["exr", "glb"]) as z:
        assert set(z.namelist()) == {"project.ymirland", "mask.png", "mask.exr", "manifest.json"}


@pytest.mark.parametrize("shape", [(33, 33), (17, 40), (5, 2)])
def test_exr_blocks(shape):
    field = np.random.default_rng(1).normal(0, 1e4, shape).astype(np.float32)
    b = io.BytesIO()
    exchange.write_exr(b, field, "note")
    assert np.array_equal(exchange.read_exr(b.getvalue()), field)
    with pytest.raises(FeatureError):
        read("a.exr", b.getvalue()[:len(b.getvalue())//2])


def glb(data):
    magic, version, length = struct.unpack_from("<4sII", data)
    assert (magic, version, length) == (b"glTF", 2, len(data)) and not length % 4
    size, kind = struct.unpack_from("<I4s", data, 12)
    scene = json.loads(data[20:20+size])
    assert kind == b"JSON" and data[24+size:28+size] == b"BIN\0"
    return scene, data[28+size:]


def values(scene, body, index):
    a = scene["accessors"][index]
    v = scene["bufferViews"][a["bufferView"]]
    wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    return np.frombuffer(body, {5126: "<f4", 5125: "<u4"}[a["componentType"]], a["count"]*wide, v["byteOffset"]).reshape(-1, wide)


@pytest.mark.parametrize("tolerance", [0, 5])
def test_glb(tolerance):
    with package(formats=["glb"], tolerance=tolerance, extent=[.25, .25, .5]) as z:
        scene, body = glb(z.read("terrain.glb"))
        heights = np.load(io.BytesIO(z.read("height.npy")))
        info = json.loads(z.read("manifest.json"))["glb"]
    part = scene["meshes"][0]["primitives"][0]
    points, up, along, uv = (values(scene, body, part["attributes"][k]) for k in ("POSITION", "NORMAL", "TANGENT", "TEXCOORD_0"))
    faces = values(scene, body, part["indices"]).reshape(-1, 3)
    assert info["vertices"] == len(points) and info["triangles"] == len(faces) and faces.max() == len(points)-1
    a, b, c = (points[faces[:, k]].astype(float) for k in range(3))
    assert (np.cross(b-a, c-a)[:, 1] > 0).all()  # every triangle faces the sky
    assert np.allclose(np.linalg.norm(up, axis=1), 1, atol=1e-4) and (up[:, 1] > 0).all()
    assert np.allclose((up*along[:, :3]).sum(1), 0, atol=1e-4) and (along[:, 3] == 1).all()
    assert points[:, 0].min() == 256 and points[:, 0].max() == 768
    cell = np.rint(uv*len(heights)-.5).astype(int)
    assert np.array_equal(heights[cell[:, 1], cell[:, 0]], points[:, 1])
    assert len(scene["images"]) == 3
    # The normal map over the smooth normals gives back the terrain's own normals.
    v = scene["bufferViews"][scene["images"][2]["bufferView"]]
    fine = np.asarray(Image.open(io.BytesIO(body[v["byteOffset"]:v["byteOffset"]+v["byteLength"]])))[cell[:, 1], cell[:, 0]]/127.5-1
    side = np.cross(up, along[:, :3])
    lit = fine[:, :1]*along[:, :3]+fine[:, 1:2]*side+fine[:, 2:]*up
    true = normals(heights, 4)[cell[:, 1], cell[:, 0]]
    assert np.abs(lit-np.stack((true[:, 0], true[:, 2], -true[:, 1]), 1)).max() < .03


def test_options():
    with pytest.raises(FeatureError):
        files(SOURCE, formats=["fbx"])
    assert estimate(SOURCE, {"formats": ["exr", "tiff", "glb"]})["package_bytes"] > estimate(SOURCE, {})["package_bytes"]
