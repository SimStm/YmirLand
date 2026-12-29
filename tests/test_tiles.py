"""Validate the Unity payload outside the importer, including every shared sample."""
import io
import json
import zipfile

import numpy as np
import pytest
from PIL import Image

from ymirland.build import files
from ymirland.build_cost import estimate
from ymirland.features import FeatureError
from ymirland import tiles as grid
from ymirland.tiles import codes_of


SOURCE = {"graph":{"nodes":[{"op":"mountain","amount":38},{"op":"lutYL","a":0,"amount":75},
                            {"op":"surfaceYL","amount":100,"a":0,"b":1}],"output":2},
          "terrain":{"size":257}}


@pytest.mark.parametrize("count,extent",[(1,None),(2,None),(4,None),(8,None),(16,None),
                                         (2,[.25,.125,.5]),(4,[.25,.25,.33])])
def test_grid(count,extent):
    options=dict(tiles=count,width=1024,extent=extent)
    with zipfile.ZipFile(io.BytesIO(files(SOURCE,**options))) as archive:
        spec=json.loads(archive.read("unity/terrain.json"))
        assert spec==json.loads(archive.read("manifest.json"))["unity"]
        assert json.loads(archive.read("unity/Package/package.json"))["name"]=="br.dev.sims.ymirland.importer"
        for file in ("Runtime/TerrainGrid.cs","Editor/TerrainImporter.cs","LICENSE.md","Kit/house/kit.fbx","Kit/house/kit.fbx.meta",
                     "Shaders/YmirTerrain.shader","Shaders/YmirTerrainCore.hlsl","Shaders/YmirTerrainBuiltIn.cginc",
                     "Shaders/Graphs/Ymir Break Tiling.shadersubgraph","Ground/rock_color.jpg","Ground/rock_mask.png"):
            assert archive.read("unity/Package/"+file)
        n=spec["resolution"]
        assert n==estimate(SOURCE,options)["tile_resolution"]
        assert n in (33,65,129,257,513,1025,2049)
        assert spec["tileSize"]*count == (spec["sourceSide"]-1)*4
        assert spec["spacing"]*(n-1)==pytest.approx(spec["tileSize"])
        left,top,_=extent or (0,0,1)
        assert spec["originX"]==left*1024
        assert spec["originZ"]==-top*1024-spec["tileSize"]*count
        full=np.empty((spec["side"],)*2,dtype=np.uint16)
        m=spec["colorResolution"]
        assert m==n-1  # a power of two: engines compress no other size with mip levels
        colors={}
        for y in range(count):
            for x in range(count):
                key=f"unity/tiles/{x}_{y}"
                h=codes_of(archive.read(key+".r16z"), n)
                color=np.asarray(Image.open(io.BytesIO(archive.read(key+".png"))))
                r,c=y*(n-1),x*(n-1)
                assert color.shape==(m,m,3)
                colors[x,y]=color
                if y:
                    np.testing.assert_array_equal(full[r,c:c+n],h[0])
                    np.testing.assert_array_equal(colors[x,y-1][-1],color[0])
                if x:
                    np.testing.assert_array_equal(full[r:r+n,c],h[:,0])
                    np.testing.assert_array_equal(colors[x-1,y][:,-1],color[:,0])
                full[r:r+n,c:c+n]=h
        source=np.load(io.BytesIO(archive.read("height.npy")))
        decoded=full.astype(float)/65535*spec["height"]+spec["baseY"]
        tolerance=spec["height"]/65535+.0001
        if source.shape==full.shape:
            np.testing.assert_allclose(decoded,source,atol=tolerance)
            base=np.asarray(Image.open(io.BytesIO(archive.read("base-color.png"))))
            for (x,y),color in colors.items():
                window=base[y*(n-1):y*(n-1)+n,x*(n-1):x*(n-1)+n]
                np.testing.assert_array_equal(color[[0,0,-1,-1],[0,-1,0,-1]],window[[0,0,-1,-1],[0,-1,0,-1]])
                assert np.abs(color.mean((0,1))-window.mean((0,1))).max()<3
        else:
            np.testing.assert_allclose(decoded[::len(full)-1,::len(full)-1],
                                       source[::len(source)-1,::len(source)-1],atol=tolerance)


@pytest.mark.parametrize("samples,side",[(9,32),(33,32),(129,128),(700,512),(800,1024),(4097,4096),(8193,4096)])
def test_colour_side_is_a_power_of_two(samples,side):
    from ymirland.tiles import colour_side
    assert colour_side(samples)==side


@pytest.mark.parametrize("count,samples",[(1,0),(2,513),(4,257)])
def test_the_disk_estimate_covers_the_package(count,samples):
    options={"tiles":count,"tile_resolution":samples}
    said=estimate(SOURCE,options)
    package=files(SOURCE,**options)
    assert len(package)<said["zip_bytes"]<len(package)*2
    with zipfile.ZipFile(io.BytesIO(package)) as archive:
        spec=json.loads(archive.read("unity/terrain.json"))
        tiles=sum(i.file_size for i in archive.infolist() if i.filename.startswith("unity/tiles/") and i.filename.endswith(".png"))
        tiles+=spec["resolution"]**2*2*count**2  # Unity keeps the heights as plain numbers
    assert tiles<said["unity_bytes"]<tiles*4
    assert estimate(SOURCE,{})["unity_bytes"]==0


def test_a_grid_larger_than_unity_takes_is_refused(monkeypatch):
    assert grid.resolution(1024,16,4097)==4097  # 65,537 samples a side: the largest there is
    monkeypatch.setattr(grid,"LARGEST",32768)
    for call in (estimate,lambda doc,options:files(doc,**options)):
        with pytest.raises(FeatureError,match="largest"):
            call(SOURCE,{"tiles":16,"tile_resolution":4097})


def test_tiles_require_height_and_valid_count():
    with pytest.raises(FeatureError):
        files(SOURCE,tiles=3)
    with pytest.raises(FeatureError,match="height"):
        files({"graph":dict(SOURCE["graph"],output=1)},tiles=2)


def test_global_refinement_matches_single_tile(tmp_path):
    from ymirland.build_worker import run_worker
    options={"tile_resolution":257,"tiles":4,"detail":65}
    path=tmp_path/"tiles.zip"
    measured=run_worker(SOURCE,options,path)
    assert measured is None or measured>0
    with zipfile.ZipFile(path) as archive:
        spec=json.loads(archive.read("unity/terrain.json"))
        assert spec["side"]==1025 and spec["detail"]==65
        combined=np.empty((1025,1025),np.uint16)
        for y in range(4):
            for x in range(4):
                data=codes_of(archive.read(f"unity/tiles/{x}_{y}.r16z"), 257)
                j,i=y*256,x*256
                if y:
                    np.testing.assert_array_equal(combined[j,i:i+257],data[0])
                if x:
                    np.testing.assert_array_equal(combined[j:j+257,i],data[:,0])
                combined[j:j+257,i:i+257]=data
        coarse=np.frombuffer(archive.read("height.r16"),"<u2").reshape(257,257)
        np.testing.assert_allclose(combined[::4,::4],coarse,atol=1)
    def whole(detail):
        with zipfile.ZipFile(io.BytesIO(files(SOURCE,tiles=1,tile_resolution=1025,detail=detail))) as archive:
            return codes_of(archive.read("unity/tiles/0_0.r16z"), 1025)
    np.testing.assert_array_equal(combined,whole(65))
    assert np.count_nonzero(combined!=whole(0)) > 100000


def test_detail_is_seeded_and_anchored():
    from ymirland.tiles import relief_detail
    x=np.arange(129)/8
    values=relief_detail(x,x,8,17)
    assert np.all(values[::8,::8]==0)
    assert np.any(values!=relief_detail(x,x,8,18))
    np.testing.assert_array_equal(values[48:,24:],relief_detail(x[24:],x[48:],8,17))


def test_disallow_unsupported_refinement():
    for options in ({"tiles":4,"tile_resolution":258},{"tiles":0,"detail":50},
                    {"tiles":2,"tile_resolution":129,"detail":50}):
        with pytest.raises(FeatureError):
            files(SOURCE,**options)


def test_native_photo_keeps_its_resolution():
    import base64
    side=1025
    gradient=np.linspace(0,255,side).astype(np.uint8)
    photo=np.stack([np.tile(gradient,(side,1)),np.tile(gradient[:,None],(1,side)),np.full((side,side),90,np.uint8)],axis=2)
    stream=io.BytesIO()
    Image.fromarray(photo).save(stream,format="PNG")
    doc={"graph":{"nodes":[{"op":"mountain","amount":38},
                           {"op":"textureFile","amount":100,"image":base64.b64encode(stream.getvalue()).decode()},
                           {"op":"surfaceYL","amount":100,"a":0,"b":1}],"output":2},"terrain":{"size":257}}
    with zipfile.ZipFile(io.BytesIO(files(doc,tiles=2,width=1024))) as archive:
        manifest=json.loads(archive.read("manifest.json"))
        base=np.asarray(Image.open(io.BytesIO(archive.read("base-color.png"))))
        assert base.shape==(side,side,3) and manifest["base_color_side"]==side
        np.testing.assert_array_equal(base,photo)
        spec=manifest["unity"]
        m=spec["colorResolution"]
        assert m==512 and spec["resolution"]<m
        tiles={(x,y):np.asarray(Image.open(io.BytesIO(archive.read(f"unity/tiles/{x}_{y}.png")))) for x in (0,1) for y in (0,1)}
        assert all(t.shape==(m,m,3) for t in tiles.values())
        np.testing.assert_array_equal(tiles[0,0][:,-1],tiles[1,0][:,0])  # shared edge texels
        np.testing.assert_array_equal(tiles[0,0][-1],tiles[0,1][0])
        np.testing.assert_array_equal(tiles[1,1][-1,-1],photo[-1,-1])
        np.testing.assert_array_equal(tiles[0,0][0,0],photo[0,0])
    # A mask or a partial blend keeps the grid-sized texture.
    doc["graph"]["nodes"][2]["amount"]=60
    with zipfile.ZipFile(io.BytesIO(files(doc,tiles=2,width=1024))) as archive:
        spec=json.loads(archive.read("manifest.json"))["unity"]
        assert spec["colorResolution"]==spec["resolution"]-1
        assert Image.open(io.BytesIO(archive.read("base-color.png"))).size==(257,257)
