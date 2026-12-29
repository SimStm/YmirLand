"""Real-area Unity fixture: DEM, imagery and OSM vectors from the public endpoints (with the OSM API fallback).

Usage: python scripts/real_grid.py [south west north east] [--zoom 14] [--forest 20] [--elevation usgs3dep] [--imagery naip] [--detail 2] [--size 2049] [--vector-sources osm,overture] [--raw-ground] [--out RealGrid]
Writes out/RealGrid/City.zip and the isolated project out/RealGrid/Check for RealGridCheck.Run (--out: another folder name
under out/, so two sessions do not share a Unity project). No source falls back to another except the vector ones."""
import base64
import io
import json
import shutil
import math
import sys
import zipfile
from pathlib import Path

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from ymirland import geography
from ymirland.build import files
from ymirland.project import new_document
from ymirland.tasks import Task  # noqa: E402

valued={"--zoom","--forest","--elevation","--imagery","--detail","--size","--vector-sources","--out"}
args=[a for i,a in enumerate(sys.argv[1:],1) if not a.startswith("--") and sys.argv[i-1] not in valued]
opt=lambda name,default:int(sys.argv[sys.argv.index(name)+1]) if name in sys.argv else default
south,west,north,east=map(float,args[:4]) if len(args)>=4 else (52.481,13.247,52.485,13.25357)


def square(south, west, north, east):
    """Square in Web Mercator, like the editor's squareArea: widen or heighten around the centre."""
    y = lambda lat: math.log(math.tan(math.pi/4+lat*math.pi/360))/(2*math.pi)
    lat = lambda v: 360/math.pi*math.atan(math.exp(v*2*math.pi))-90
    w, n, s = (east-west)/360, y(north), y(south)
    if w < n-s:
        c = (east+west)/2
        return south, c-(n-s)*180, north, c+(n-s)*180
    c = (n+s)/2
    return lat(c-w/2), west, lat(c+w/2), east


south, west, north, east = square(south, west, north, east)  # the importer needs a square frame
work=root/"out"/(sys.argv[sys.argv.index("--out")+1] if "--out" in sys.argv else "RealGrid")
project=work/"Check"
for directory in ("Assets/Editor","ProjectSettings","Packages"):
    (project/directory).mkdir(exist_ok=True,parents=True)
shutil.copyfile(root/"scripts/RealGridCheck.cs",project/"Assets/Editor/RealGridCheck.cs")


class Cache:
    task=Task()
    def path(self,p):
        return work/p


area=dict(south=south,west=west,north=north,east=east,zoom=opt("--zoom",14))
result=geography.extract(Cache(),south,west,north,east,area["zoom"],True,forest_spacing=opt("--forest",20),
                          buildings="osm+overture" if "--overture" in sys.argv else "osm",
                          vector_sources=sys.argv[sys.argv.index("--vector-sources")+1].split(",") if "--vector-sources" in sys.argv else ["osm","overture"],
                          elevation=sys.argv[sys.argv.index("--elevation")+1] if "--elevation" in sys.argv else "terrarium",
                          imagery=sys.argv[sys.argv.index("--imagery")+1] if "--imagery" in sys.argv else "eox",
                          imagery_detail=opt("--detail",0),photo_trees="--photo-trees" in sys.argv,
                          bare_ground="--raw-ground" not in sys.argv)
if "city" not in result:
    sys.exit("No vector data from any source")
city=result["city"]
fixture=work/"Fixture"
shutil.rmtree(fixture,ignore_errors=True)
fixture.mkdir(parents=True)
(fixture/"city.json").write_text(json.dumps(city),encoding="utf8")
doc=new_document("Real")
doc.update(terrain={"size":opt("--size",257)},graph={"nodes":[
    dict(op="heightfile",amount=100,image=result["png"],low=result["min_m"],high=result["max_m"],
         width_m=round(city["frame"]["width_m"],2),credits=json.dumps(result["metadata"])),
    dict(op="textureFile",amount=100,image=result["texture"]),dict(op="surfaceYL",amount=100,a=0,b=1)],"output":2})
archive=work/"City.zip"
files(doc,tiles=2,destination=archive)
oak=root/"out/CityGrid/Vegetation/export/english_oak.fbx"
catalog=json.loads((root/"out/city-kit/kit.json").read_text(encoding="utf8"))
keys=["road_asphalt_new","road_gravel","road_rural_dirt","road_cobblestone",
      *sorted({key for item in catalog["modules"] for key in item["materials"]})]
with zipfile.ZipFile(archive,"a") as bundle:
    bundle.write(root/"engine/unity/README.md","README.md")
    bundle.write(fixture/"city.json","city.json")
    bundle.write(root/"out/city-kit/kit.json","SIMSDEV/YmirLand/Kit/kit.json")
    for kit in (root/"out/city-kit").glob("*/kit.fbx"):
        name=f"SIMSDEV/YmirLand/Kit/{kit.parent.name}/kit.fbx"
        (project/"Assets"/name).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(kit,project/"Assets"/name)
        bundle.write(kit,name)
    for model in (oak,oak.with_name("scots_pine.fbx")):
        if model.exists():
            shutil.copyfile(model,project/"Assets"/model.name)
            bundle.write(model,"Vegetation/"+model.name)
    for key in keys:
        for channel in ("albedo","normal","ao","metallic_smoothness"):
            name=f"textures/{key}/{channel}.png"
            if (root/"out"/name).exists():
                bundle.write(root/"out"/name,name)
with zipfile.ZipFile(archive) as bundle:
    bundle.extractall(fixture)
(project/"ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 6000.6.10f1\n",encoding="utf8")
manifest={"dependencies":{"br.dev.sims.ymirland.importer":"file:../../Fixture/unity/Package"}}
(project/"Packages/manifest.json").write_text(json.dumps(manifest),encoding="utf8")
summary=dict(source=result["metadata"].get("vector_source"),width_m=city["frame"]["width_m"],
             buildings=len(city["buildings"]),roads=len(city["roads"]),trees=len(city["vegetation"]["instances"]),
             generated=city["vegetation"].get("generated",0))
(work/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf8")
print(json.dumps(summary))
