from types import SimpleNamespace
import base64
import zipfile
from io import BytesIO

import numpy as np
import pytest
from PIL import Image

from ymirland import terrain, geography as geo
from ymirland.features import FeatureError
from ymirland.tasks import Task


def test_thermal():
    a = terrain.generate(257, erosion=0)
    b = terrain.generate(257)
    np.testing.assert_allclose(a.sum(), b.sum(), rtol=1e-5)
    assert np.array_equal(b, terrain.generate(257))
    assert not np.array_equal(b, terrain.generate(257, seed=2))
    assert np.abs(np.diff(b)).mean() < np.abs(np.diff(a)).mean()
    png = Image.open(BytesIO(base64.b64decode(terrain.output(b)["png"])))
    assert png.size == (257, 257) and png.getextrema() == (0, 65535)


def test_coordinates():
    assert geo.tilexy(0, 0, 4) == (8, 8)
    assert geo.terrarium([[[127, 255, 128]]])[0, 0] == -0.5
    with pytest.raises(FeatureError):
        geo.extract(SimpleNamespace(task=Task()), -20, -20, 20, 20)
    with pytest.raises(FeatureError):
        geo.extract(SimpleNamespace(task=Task()), 10, 20, 5, 30)


def test_region(monkeypatch):
    calls = []

    def fake(ctx, url, body=None, ttl=None, **budget):
        calls.append(url)
        if url.startswith(geo.OVERPASS[0]):
            raise OSError()
        if url.startswith(geo.OVERPASS[1]):
            assert "bbox%3A-23.56%2C-46.64%2C-23.54%2C-46.62" in url
            return b'{"elements":[]}'
        return base64.b64decode(terrain.encode(Image.new("RGB", (256,256), (128,1,128))))

    monkeypatch.setattr(geo, "fetch", fake)
    r = geo.extract(SimpleNamespace(task=Task()),-23.56,-46.64,-23.54,-46.62,zoom=8,vectors=True)
    assert calls[0].endswith("8/94/145.png") and calls[1].endswith("8/145/94.jpg")
    assert r["min_m"] == r["max_m"] == 1.5
    with zipfile.ZipFile(BytesIO(base64.b64decode(r["bundle"]))) as z:
        assert "EOX" in z.read("metadata.json").decode()
        assert "osm.json" in z.namelist()

    def unavailable(ctx, url, *args, **kwargs):
        if "overpass" in url:
            return b"<html>Unavailable</html>"
        return fake(ctx, url)

    monkeypatch.setattr(geo, "fetch", unavailable)
    r = geo.extract(SimpleNamespace(task=Task()),-23.56,-46.64,-23.54,-46.62,zoom=8,vectors=True)
    assert r["metadata"]["vectors_unavailable"] and "vectors" not in r


def test_graph_branch_isolation_and_cycles():
    nodes = [{"op":"ridges","amount":0}, {"op":"thermal","amount":4,"a":0},
             {"op":"mix","amount":50,"a":1,"b":0}]
    def evaluate(output):
        return terrain.evaluate({"nodes": nodes, "output": output}, size=257)
    np.testing.assert_allclose(evaluate(1), terrain.generate(257))
    np.testing.assert_allclose(evaluate(2), (evaluate(0)+evaluate(1))/2)
    nodes[1]["a"] = 2
    with pytest.raises(FeatureError):
        evaluate(2)
