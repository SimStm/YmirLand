"""Displaced surfaces keep the same underlying heightfield and UV domain."""
import io
import json
import zipfile

import numpy as np
import pytest

from ymirland.build import files
from ymirland.graph import validate_graph
from ymirland.mesh import adaptive, spatial_error
from ymirland.terrain import evaluate,lateral_shift


def cliff(**changes):
    surface = dict(op="surfaceYL",a=0,b=1,amount=100,overhang=16,bearing=90,ledge=60,transition=36)
    surface.update(changes)
    return {"nodes":[{"op":"mesa","amount":42},{"op":"lutYL","a":0,"amount":80},surface],"output":2}


def archive(graph,**kwargs):
    return zipfile.ZipFile(io.BytesIO(files({"graph":graph,"terrain":{"size":257}},width=1000,**kwargs)))


def test_mesh_overhang_and_export_parity():
    with archive(cliff()) as z, archive(cliff(overhang=0)) as base:
        assert z.read("height.r16")==base.read("height.r16")
        assert z.read("height.npy")==base.read("height.npy")
        assert "lateral-distance.png" in z.namelist() and "lateral-distance.png" not in base.namelist()
        meta=json.loads(z.read("manifest.json"))
        assert meta["displacement"]["max_m"]==pytest.approx(160)
        xyz=z.read("points.xyz").decode().splitlines()
        assert xyz==[s[2:] for s in z.read("terrain.obj").decode().splitlines() if s.startswith("v ")]
        usd=z.read("terrain.usda").decode()
        assert "point3f[] points = ["+", ".join("("+s.replace(" ",", ")+")" for s in xyz)+"]" in usd
        points=np.loadtxt(io.BytesIO(z.read("points.xyz"))).reshape(129,129,3)
        assert np.diff(points[64,:,0]).min()<0
        np.testing.assert_allclose(points[64,:,2],500,atol=1e-5)
        preview=evaluate(cliff(),size=257,render=True,samples=257)
        np.testing.assert_allclose(points[:,:,0],np.linspace(0,1000,129)+
                                   np.array(preview["displacement"]["shift"])[::2,::2]*1000,atol=.001)


def test_crop_is_in_world_units():
    with archive(cliff(bearing=0),extent=[.25,.25,.5]) as z:
        xyz=np.loadtxt(io.BytesIO(z.read("points.xyz"))).reshape(129,129,3)
        np.testing.assert_allclose(xyz[64,64,[0,2]],[500,340],atol=.001)


def test_mask_and_bypass():
    node=cliff()["nodes"][-1]
    field=np.array([[0,1,1]],np.float32)
    _,shift=lateral_shift(node,field,np.array([[1,0,.5]],np.float32))
    np.testing.assert_allclose(shift,[[0,0,.08]])
    assert "displacement" not in evaluate(cliff(bypass=True),size=257,render=True)


def test_adaptive_uses_horizontal_error():
    y,x=np.mgrid[:65,:65]
    field=np.zeros((65,65),np.float32)
    shift=100*np.exp(-((x-26)**2+(y-34)**2)/60)
    rows,cols,error=adaptive(field,2,shift=shift)
    assert len(rows)>2 and len(cols)>2 and error<=2
    assert error==pytest.approx(spatial_error(field,rows,cols,shift).max())


@pytest.mark.parametrize("bad",[{"overhang":26},{"transition":0},{"ledge":True},{"bearing":361}])
def test_bad_controls(bad):
    assert not validate_graph(cliff(**bad))


def test_dense_mesh_all_vertices_and_triangles():
    with archive(cliff()) as z:
        header,raw=z.read("terrain-full.ply").split(b"end_header\n",1)
        n=257
        assert b"element vertex 66049" in header and b"element face 131072" in header
        points=np.frombuffer(raw,dtype="<f4",count=n*n*5).reshape(n,n,5)
        field=np.load(io.BytesIO(z.read("height.npy")))
        np.testing.assert_array_equal(points[:,:,1],field)
        regular=np.loadtxt(io.BytesIO(z.read("points.xyz"))).reshape(129,129,3)
        np.testing.assert_allclose(points[::2,::2,:3],regular,atol=.0001)
        np.testing.assert_array_equal(points[0,0,3:],(0,1))
        np.testing.assert_array_equal(points[-1,-1,3:],(1,0))
        faces=np.frombuffer(raw,dtype=[("count","u1"),("indices","<i4",(3,))],offset=n*n*20)
        assert len(faces)==2*(n-1)**2 and np.all(faces["count"]==3)
        idx=faces["indices"]
        assert idx.min()==0 and idx.max()==n*n-1
        np.testing.assert_array_equal(idx[:2],[[0,n,1],[1,n,n+1]])
        np.testing.assert_array_equal(idx[-1],[n*n-1-n,n*n-2,n*n-1])
