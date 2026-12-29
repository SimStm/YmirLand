"""World-space sources and independent package boundaries."""
import io
import json
import zipfile

import numpy as np
from PIL import Image
import pytest

from ymirland.build import files
from ymirland.graph import validate_graph
from ymirland.terrain import evaluate
from ymirland.tiles import codes_of


def cell(x,z,op="ridges"):
    return {"nodes":[{"op":op,"amount":34}],"output":0,"world":{"x":x,"z":z,"width":2048}}


@pytest.mark.parametrize("op",["ridges","noise"])
@pytest.mark.parametrize("x,z",[(999999,-1000000),(-1000000,999999),(-1,-1)])
def test_neighbors(x,z,op):
    def source(col,row):
        return evaluate(cell(col,row,op),size=257,seed=97,relief=1000)
    field=source(x,z)
    east=source(x+1,z)
    south=source(x,z+1)
    assert not np.array_equal(field,east)
    assert 0<=field.min()<field.max()<=1000
    np.testing.assert_array_equal(field[:,-1],east[:,0])
    np.testing.assert_array_equal(field[-1,:],south[0,:])


def test_cache_and_preview_origin():
    def cached(x):
        graph=cell(x,15)
        graph["nodes"].append(dict(op="cacheYL",a=0,amount=0))
        graph["output"]=1
        return evaluate(graph,size=257)
    a=cached(42)
    b=cached(43)
    assert not np.array_equal(a,b)
    np.testing.assert_array_equal(a[:,-1],b[:,0])
    assert evaluate(cell(42,15),size=257,render=True)["world_range"]==600


@pytest.mark.parametrize("op",["ridges","noise"])
def test_independent_world_packages(op):
    def package(x,z):
        document={"graph":cell(x,z,op),"terrain":{"size":257,"relief":1300}}
        blob=files(document,width=456,tiles=1,tile_resolution=513,detail=60)
        with zipfile.ZipFile(io.BytesIO(blob)) as zf:
            meta=json.loads(zf.read("manifest.json"))
            assert meta["world"]["origin_east_south_m"]==[2048*x,2048*z]
            grid=meta["unity"]
            assert grid["cellX"]==x and grid["cellSouth"]==z and grid["cellWidth"]==2048
            assert grid["tileSize"]==2048 and grid["fullCell"]
            assert (grid["originX"],grid["originZ"],grid["baseY"],grid["height"])==(0,-2048,0,1300)
            raw=codes_of(zf.read("unity/tiles/0_0.r16z"), 513)
            color=np.asarray(Image.open(io.BytesIO(zf.read("unity/tiles/0_0.png"))))
            return raw,color
    x,z=999999,-999999
    for center,east,south in zip(package(x,z),package(x+1,z),package(x,z+1)):
        np.testing.assert_array_equal(center[:,-1],east[:,0])
        np.testing.assert_array_equal(center[-1],south[0])


@pytest.mark.parametrize("world",[None,{},{"x":True,"z":0,"width":12},{"x":0,"z":1000001,"width":12},
                                  {"x":0,"z":-1,"width":0}])
def test_invalid_world(world):
    assert not validate_graph({**cell(0,0),"world":world})


def test_real_area_width_reaches_export():
    import io, json, zipfile
    from PIL import Image
    from ymirland.build import files, ground_width
    from ymirland.graph import validate_graph
    from ymirland.project import new_document
    from ymirland.terrain import encode
    from ymirland.geography import overpass_query
    image=encode(Image.fromarray((np.arange(65*65).reshape(65,65)%65535).astype(np.uint16)))
    graph={"nodes":[{"op":"heightfile","amount":100,"image":image,"low":10,"high":410,"width_m":3517.5}],"output":0}
    assert validate_graph(graph) and ground_width(graph,2000)==3517.5
    assert not validate_graph({"nodes":[{"op":"ridges","amount":0,"width_m":10}],"output":0})
    doc=new_document("Real")
    doc.update(graph=graph,terrain={"size":257,"seed":42,"relief":600,"roughness":60,"erosion":0})
    with zipfile.ZipFile(io.BytesIO(files(doc,width=2000,tiles=1))) as z:
        manifest=json.loads(z.read("manifest.json"))
        unity=json.loads(z.read("unity/terrain.json"))
    assert abs(manifest["pixel_m"]*(manifest["side_pixels"]-1)-3517.5)<1e-6
    assert abs(unity["tileSize"]-3517.5)<1e-6
    assert "building:part" in overpass_query(0,0,.01,.01)
