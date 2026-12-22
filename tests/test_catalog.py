"""Contract-level terrain checks with deterministic fixtures."""
import base64
import json
import zipfile
from io import BytesIO

import numpy as np
from PIL import Image
import pytest

from ymirland.graph import PORTS, validate_graph
from ymirland.terrain import evaluate, generate, relax
from ymirland.build import files
from scripts.smoke_graphs import fixtures


GRAPHS=dict(fixtures())


@pytest.mark.parametrize("op",list(PORTS))
def test_node(op):
    g=GRAPHS[op]
    result=evaluate(g,size=257,render=True,samples=65)
    assert result["kind"]==PORTS[op][0]
    field=evaluate(g,size=257)
    assert field.shape[:2]==(257,257) and np.isfinite(field).all()
    if result["kind"]!="h":
        assert -1e-5<=field.min() and field.max()<=1.00001
        assert Image.open(BytesIO(base64.b64decode(result["texture"]))).size==(257,257)
    assert len(result["preview"])==65
    assert result["report"]["nodes"]==len(g["nodes"])


def test_invalid_links():
    g={"nodes":[{"op":"altitudeYL","a":1,"amount":10},{"op":"crater","amount":45}],"output":0}
    assert validate_graph(g)
    g["nodes"][1]={"op":"thermal","amount":1,"a":0}
    assert not validate_graph(g)
    g["nodes"][0]={"op":"invert","amount":1,"a":1}
    assert not validate_graph(g)


def test_build_region():
    source={"graph":GRAPHS["surfaceYL"],"terrain":{"size":513}}
    with zipfile.ZipFile(BytesIO(files(source,profile="draft",extent=[.25,.25,.5],width=1024))) as z:
        manifest=json.loads(z.read("manifest.json"))
        assert manifest["origin_xz"]==[256,256]
        h=np.load(BytesIO(z.read("height.npy")))
        ref=evaluate(source["graph"],size=257)[64:193,64:193]
        np.testing.assert_allclose(h,ref,atol=.03)
        assert len(z.read("height.r16"))==129*129*2
        assert len(z.read("points.xyz").splitlines())==129**2
        assert z.read("terrain.obj").count(b"\nf ")==128**2*2
        maps=[np.array(Image.open(BytesIO(z.read("weights/"+k+".png"))),int) for k in ("snow","soil","rock")]
        assert (sum(maps)==255).all()
        normal=np.array(Image.open(BytesIO(z.read("normal-opengl.png"))))/127.5-1
        np.testing.assert_allclose(np.linalg.norm(normal,axis=2),1,atol=.008)
        for name in ("metallic","roughness","base-color","occlusion"):
            assert Image.open(BytesIO(z.read(name+".png"))).size==(129,129)


def test_cache_and_inactive_branches():
    g=GRAPHS["cacheYL"]
    evaluate(g,size=257)
    assert evaluate(g,size=257,render=True)["report"]["profile"][0]["hit"]
    changed=evaluate(g,size=257,seed=12234,render=True)
    assert not any(row.get("hit") for row in changed["report"]["profile"])
    assert evaluate(GRAPHS["switchYL"],size=257,render=True)["report"]["evaluated"]==2


def test_mask_and_volume():
    g=GRAPHS["thermal"]
    result=evaluate(g,size=257)
    field=evaluate({**g,"output":0},size=257)
    mask=evaluate({**g,"output":1},size=257)
    assert (mask==0).any()
    assert np.array_equal(result[mask==0],field[mask==0])
    assert np.abs(field-result).max()>1
    ramp=np.tile(np.arange(257,dtype=np.float32)*100,(257,1))
    assert relax(ramp.copy(),8).sum()==pytest.approx(ramp.sum(),rel=1e-6)
    assert np.array_equal(generate(257,42),generate(257,42))
