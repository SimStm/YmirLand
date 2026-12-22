"""Independent mesh reader checks. Requires optional trimesh and usd-core."""
import io
import json
from pathlib import Path
import sys
import zipfile

import numpy as np
from pxr import Usd, UsdGeom
import trimesh

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ymirland.build import files
from ymirland.mesh import import_obj

root=Path("out/mesh").resolve()
root.mkdir(parents=True,exist_ok=True)
doc={"graph":{"nodes":[{"op":"mountain","amount":48}],"output":0},"terrain":{"size":257}}
with zipfile.ZipFile(io.BytesIO(files(doc,width=1024,tolerance=5))) as z:
    for name in ("terrain.obj","terrain.usda","manifest.json","height.npy"):
        z.extract(name,root)
mesh=trimesh.load_mesh(root/"terrain.obj",process=False)
stage=Usd.Stage.Open(str(root/"terrain.usda"))
assert UsdGeom.GetStageUpAxis(stage)=="Y"
assert UsdGeom.GetStageMetersPerUnit(stage)==1
prim=UsdGeom.Mesh(stage.GetDefaultPrim())
points=np.asarray(prim.GetPointsAttr().Get())
faces=np.asarray(prim.GetFaceVertexIndicesAttr().Get()).reshape(-1,3)
np.testing.assert_allclose(points,mesh.vertices,atol=.0001)
np.testing.assert_array_equal(faces,mesh.faces)
assert np.all(mesh.face_normals[:,1]>0)
assert np.ptp(points[:,0])==1024 and np.ptp(points[:,2])==1024
field=np.load(root/"height.npy")
for x,y,z in points:
    assert abs(y-field[round(z/4),round(x/4)])<.0002
reloaded=import_obj({"model":(root/"terrain.obj").read_text()},257)
report=json.loads((root/"manifest.json").read_text())["mesh"]
observed=float(np.abs(field-reloaded).max())
assert report["target_met"] and observed<=5
assert abs(observed-report["max_error_m"])<.001
print(len(points),"vertices",len(faces),"faces",observed,"metres",report)
