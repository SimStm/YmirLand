import base64
import io
import json
import sys
from types import SimpleNamespace
import zipfile

import numpy as np
from PIL import Image
import pytest

from engine.houdini import heightfield as hf
from engine.unreal.landscape import sync
from ymirland.build import files
from ymirland.features import FeatureError
from ymirland.terrain import raster


SOURCE = {"graph":{"nodes":[{"op":"mountain","amount":40}],"output":0},"terrain":{"size":257}}


@pytest.fixture(scope="module")
def package(tmp_path_factory):
    root = tmp_path_factory.mktemp("bundle")
    with zipfile.ZipFile(io.BytesIO(files(SOURCE,width=1024,target="both"))) as archive:
        archive.extractall(root)
    return root


def test_landscape(package,tmp_path):
    src = package/"unreal"
    target = tmp_path/"stage"
    info = sync(src,target)
    n = info["vertices"]
    assert n == 253 == info["components_per_axis"]*info["sections_per_component_axis"]*63+1
    x,y,z = info["scale_xyz_cm"]
    assert x == y and x*(n-1) == pytest.approx(102400)
    field = np.load(package/"height.npy")
    codes = np.fromfile(target/"height.r16","<u2").reshape(n,n)
    meters = (codes.astype(float)-32768)*z/12800
    np.testing.assert_allclose(meters[::126,::126],field[::128,::128],atol=2048/32768)
    weights = [np.asarray(Image.open(target/(name+".png")),int) for name in info["layers"]]
    assert np.all(sum(weights)==255)
    (target/"height.r16").write_bytes(b"old")
    sync(src,target)
    assert (target/"height.r16").read_bytes() == codes.tobytes()
    info["first_vertex_cm"][0] += 20
    (target/"landscape.json").write_text(json.dumps(info))
    with pytest.raises(ValueError,match="origin"):
        sync(src,target)


def test_cropped(package,tmp_path):
    with zipfile.ZipFile(io.BytesIO(files(SOURCE,width=1024,extent=[.25,.5,.5],target="both"))) as archive:
        archive.extractall(tmp_path)
    spec,layers = hf.load(tmp_path/"houdini")
    assert spec["origin_xz"] == [256,512]
    assert spec["spacing"] == 4
    np.testing.assert_array_equal(layers["height"],np.load(package/"height.npy")[128:,64:193])
    info = sync(tmp_path/"unreal",tmp_path/"stage")
    assert info["first_vertex_cm"] == [25600,51200,0]
    (tmp_path/"unreal"/"height.r16").write_bytes(b"x")
    with pytest.raises(ValueError,match="R16"):
        sync(tmp_path/"unreal",tmp_path/"stage")


@pytest.mark.parametrize("vertical",[0,1,100001])
def test_range(vertical):
    with pytest.raises(FeatureError):
        files(SOURCE,target="unreal",vertical=vertical)


class Volume:
    def __init__(self,n,step=4):
        self.n,self.step = n,step
        self.name,self.data = "height",None

    def resolution(self):
        return self.n,self.n,1

    def indexToPos(self,index):
        i,j,_ = index
        return (j*self.step,0,-i*self.step)

    def attribValue(self,key):
        return self.name

    def setAttribValue(self,key,value):
        self.name = value

    def setAllVoxelsFromString(self,data):
        self.data = data

    def allVoxelsAsString(self):
        return self.data


def test_sop(package,tmp_path):
    folder = package/"houdini"
    height,mask,other = Volume(257),Volume(257,5),Volume(257)
    mask.name,other.name = "rock","paint"
    geo = SimpleNamespace(prims=lambda:[height,mask,other])
    with pytest.raises(ValueError,match="Spacing"):
        hf.update(geo,folder)
    assert height.data is None
    mask.step = 4
    assert hf.update(geo,folder) == ["height","rock"]
    assert other.data is None
    expected = np.load(package/"height.npy").T[:,::-1]
    assert height.data == expected.tobytes()
    painted = np.arange(257**2,dtype=np.uint8).reshape(257,257).astype(np.float32)/255
    mask.data = painted.T[:,::-1].tobytes()
    path = tmp_path/"paint.png"
    hf.write_mask(mask,folder,path)
    result = raster({"op":"maskFile","image":base64.b64encode(path.read_bytes())},257,100)
    np.testing.assert_array_equal(result,painted)
    with pytest.raises(FileExistsError):
        hf.write_mask(mask,folder,path)


def test_create(package,monkeypatch):
    volumes = []
    def create(x,y,z,bounds):
        assert (x,y,z)==(257,1,257)
        assert bounds==(-2,-2,-2,1026,2,1026)
        volume = Volume(x)
        volume.resolution = lambda:(x,y,z)
        volume.indexToPos = lambda p:np.array(p)*4
        volumes.append(volume)
        return volume
    geo = SimpleNamespace(prims=lambda:volumes,points=lambda:[],findPrimAttrib=lambda key:True,createVolume=create)
    monkeypatch.setitem(sys.modules,"hou",SimpleNamespace(BoundingBox=lambda *args:args))
    hf.create(geo,package/"houdini")
    assert [v.name for v in volumes] == ["height","soil","rock","snow"]
    assert volumes[0].data == np.load(package/"height.npy").astype(np.float32).tobytes()
