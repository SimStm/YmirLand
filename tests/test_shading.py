import base64
import io
import zipfile

import numpy as np
from PIL import Image

from ymirland.build import files
from ymirland.shading import normals,visibility
from ymirland.terrain import evaluate


def test_metric_plane():
    y,x=np.mgrid[:65,:65].astype(np.float32)
    field=2*x+4*y
    np.testing.assert_allclose(visibility(field,2),1)
    np.testing.assert_allclose(normals(field,2)[32,32],np.array([-1,2,1])/np.sqrt(6),rtol=1e-6)


def test_valley_and_no_wrap():
    field=np.zeros((65,65),np.float32)
    field[:,0]=100
    light=visibility(field,1)
    assert light[32,-1]==1 and light[32,2]<1
    field[:]=100
    field[30:35,30:35]=0
    assert visibility(field,1)[32,32]<.01
    assert visibility(field,100)[32,32]>.9


def test_preview_maps_match_world_export():
    graph={"nodes":[{"op":"ridges","amount":12}],"output":0,"world":{"x":4,"z":2,"width":2048}}
    doc={"graph":graph,"terrain":{"size":257}}
    preview=evaluate(graph,render=True,size=257,samples=65,shading_width=2048)
    assert len(preview["preview"])==65
    def decode(blob):
        return np.asarray(Image.open(io.BytesIO(blob)),dtype=int)
    with zipfile.ZipFile(io.BytesIO(files(doc,tiles=2))) as archive:
        sky=decode(base64.b64decode(preview["sky"]))
        assert sky.shape==(257,257)
        np.testing.assert_array_equal(sky,decode(archive.read("occlusion.png")))
        obj=decode(base64.b64decode(preview["object_normal"]))
        gl=decode(archive.read("normal-opengl.png"))
        np.testing.assert_array_equal(obj[:,:,:2],gl[:,:,[0,2]])
        assert abs(obj[:,:,2]+gl[:,:,1]-255).max()<=1
        assert "unity/terrain.json" in archive.namelist()
