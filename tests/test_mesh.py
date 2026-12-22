import io
import json
import zipfile

import numpy as np
import pytest

from ymirland.build import files
from ymirland.mesh import adaptive, import_obj
from ymirland.features import FeatureError


def test_cube_axis_units_and_top_face():
    cube = "\n".join(f"v {x} {y} {z}" for z in [0,200] for y in [0,200] for x in [0,200])
    cube += "\nf -4 -3 -1 -2\nf 1 2 4 3\nf 1 3 7 5\nf 2 4 8 6\nf 1 2 6 5\nf 3 4 8 7"
    for up in ["Y","Z"]:
        surface = import_obj({"model":cube,"metres":.01,"up":up},65)
        np.testing.assert_allclose(surface,2)


def test_ridge_and_budget():
    x = np.arange(257,dtype=np.float32)
    ridge = np.tile(100-np.abs(x-79),(257,1))
    rows,cols,error = adaptive(ridge,.001)
    assert error<.001 and 79 in cols and len(rows)*len(cols)<32
    assert adaptive(ridge,.001,2)[2]>10


@pytest.mark.parametrize("data",["","v 0 0 0\nf 1 2 3","v nan 1 2\nf 1 1 1","f 0 -1 2"])
def test_invalid(data):
    with pytest.raises(FeatureError):
        import_obj({"model":data},65)


def test_roundtrip_deviation():
    source={"graph":{"nodes":[{"op":"mountain","amount":40}],"output":0},"terrain":{"size":257}}
    with zipfile.ZipFile(io.BytesIO(files(source,tolerance=.001))) as z:
        field=np.load(io.BytesIO(z.read("height.npy")))
        result=import_obj({"model":z.read("terrain.obj").decode()},257)
        meta=json.loads(z.read("manifest.json"))["mesh"]
        assert not meta["target_met"]
        assert abs(np.abs(field-result).max()-meta["max_error_m"])<.001
        assert meta["rows"]<=200 and meta["columns"]<=200
