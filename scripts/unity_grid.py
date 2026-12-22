"""Prepare an isolated Unity project and an actual 4x4 export for UnityGridCheck.Run."""
from pathlib import Path
import json
import shutil
import sys
import zipfile
import tarfile

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from ymirland.build import files

alluvial="--alluvial" in sys.argv
work=root/("out/AlluvialGrid" if alluvial else "out/UnityGrid")
project=work/"Check"
for directory in ("Assets/Editor","ProjectSettings","Packages"):
    (project/directory).mkdir(exist_ok=True,parents=True)
shutil.copyfile(root/"scripts/UnityGridCheck.cs",project/"Assets/Editor/UnityGridCheck.cs")
doc=json.loads((root/"samples/welcome/welcome.ymirland").read_text(encoding="utf8"))
doc.update(name="Fjord",items=[],graph={"nodes":[{"op":"mountain","amount":38},
    {"op":"thermal","amount":7,"a":0},{"op":"lutYL","amount":80,"a":1},
    {"op":"surfaceYL","a":1,"b":2,"amount":100}],"output":3})
if alluvial:
    settings = dict(a=0,amount=65,iterations=24)
    doc["graph"] = dict(nodes=[
        dict(op="mountain",amount=42),dict(op="hydroYL",**settings),
        dict(op="sedimentYL",channel="flow",**settings),
        dict(op="sedimentYL",channel="deposits",**settings),
        dict(op="mineralYL",a=1,b=2,mask=3,amount=85),
        dict(op="surfaceYL",a=1,b=4,amount=100)],output=5)
refine="--refine" in sys.argv
bundle=work/("Fjord-4097.zip" if refine else "Fjord-4x4.zip")
with bundle.open("wb") as out:
    files(doc,tiles=4,width=2000,tile_resolution=1025 if refine else 0,detail=42 if refine else 0,destination=out)
with zipfile.ZipFile(bundle) as archive:
    archive.extractall(work/"Fixture")
(project/"ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 6000.6.10f1\n",encoding="utf8")
package=work/"Fixture/unity/Package"
info=json.loads((package/"package.json").read_text(encoding="utf8"))
tarball=work/(info["name"]+"-"+info["version"]+".tgz")
with tarfile.open(tarball,"w:gz") as tar:
    for file in sorted((root/"engine/unity").rglob("*")):
        if file.is_file():
            tar.add(file,arcname="package/"+file.relative_to(root/"engine/unity").as_posix())
source="../../"+tarball.name if "--tarball" in sys.argv else "../../Fixture/unity/Package"
manifest={"dependencies":{"com.simsdev.ymirland":"file:"+source}}
(project/"Packages/manifest.json").write_text(json.dumps(manifest),encoding="utf8")
print(bundle)
