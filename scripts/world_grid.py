"""Isolated large-world integration fixture for WorldGridCheck.Run."""
from pathlib import Path
import json
import shutil
import sys
import zipfile

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from ymirland.build import files
from ymirland.project import new_document

work=root/"out/WorldGrid"
project=work/"Check"
for directory in ("Assets/Editor","ProjectSettings","Packages"):
    (project/directory).mkdir(exist_ok=True,parents=True)
shutil.copyfile(root/"scripts/WorldGridCheck.cs",project/"Assets/Editor/WorldGridCheck.cs")
for name,x,z in [("Center",999999,-999999),("East",1000000,-999999),("South",999999,-999998)]:
    doc=new_document(name)
    doc.update(graph={"nodes":[{"op":"ridges","amount":0}],"output":0,"world":{"x":x,"z":z,"width":2048}},
               terrain={"size":257,"seed":42,"relief":600,"roughness":60,"erosion":0})
    archive=work/(name+".zip")
    files(doc,tiles=2,tile_resolution=257,detail=0,destination=archive)
    with zipfile.ZipFile(archive) as bundle:
        bundle.extractall(work/name)
(project/"ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 6000.6.10f1\n",encoding="utf8")
manifest={"dependencies":{"com.simsdev.ymirland":"file:../../Center/unity/Package"}}
(project/"Packages/manifest.json").write_text(json.dumps(manifest),encoding="utf8")
print(work)

with zipfile.ZipFile(work/"WorldGrid.zip","w",compression=zipfile.ZIP_DEFLATED) as combined:
    combined.write(root/"engine/unity/README.md","README.md")
    for name in ("Center","East","South"):
        with zipfile.ZipFile(work/(name+".zip")) as source:
            for filename in source.namelist():
                if filename.startswith("unity/Package/"):
                    if name!="Center":
                        continue
                    combined.writestr(filename.removeprefix("unity/"),source.read(filename))
                elif filename.startswith("unity/") or filename in ("project.ymirland","manifest.json"):
                    combined.writestr(name+"/"+filename,source.read(filename))
