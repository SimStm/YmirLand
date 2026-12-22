"""Offline 2x2 Unity fixture using the same extract and heightfile path as the editor."""
import sys
import base64
import io
import json
import shutil
import zipfile
import numpy as np
from PIL import Image
from city_fixture import geography, vectors, Path
from ymirland.build import files
from ymirland.project import new_document
from ymirland.tasks import Task  # noqa: E402
from types import SimpleNamespace  # noqa: E402

root=Path(__file__).resolve().parents[1]
work=root/"out/CityGrid"
project=work/"Check"
for directory in ("Assets/Editor","ProjectSettings","Packages"):
    (project/directory).mkdir(exist_ok=True,parents=True)
shutil.copyfile(root/"scripts/CityGridCheck.cs",project/"Assets/Editor/CityGridCheck.cs")


def offline(ctx,url,**kwargs):
    if "overpass" in url:
        data=vectors()
        styles=["house","industrial","office","retail","apartments"]
        for i,b in enumerate(e for e in data["elements"] if "building" in e["tags"]):
            b["tags"]["building"]=styles[i%5]
            if i%5==4 and i%2:
                # Apartments with painted render and a green metal roof (OSM building:colour / roof:* tags).
                b["tags"].update({"building:colour":"#d9a441","roof:material":"metal","roof:colour":"green"})
            if i%5==2 and i%2==0:
                b["tags"]["building:material"]="concrete"
            if i%5<2:
                b["tags"].update({"building:levels":"2","roof:height":"2","roof:shape":["gabled","hipped","skillion"][i%3]})
                if i%2==0:
                    # A shallow notch in the north wall: not a rectangle, but the roof still fits its rotated box.
                    g=b["geometry"]
                    (x1,y1),(x0,y0)=(g[2]["lon"],g[2]["lat"]),(g[3]["lon"],g[3]["lat"])
                    dy=(g[1]["lat"]-g[2]["lat"])*.12
                    lerp=lambda t:(x1+(x0-x1)*t,y1+(y0-y1)*t)
                    notch=[lerp(.4),(lerp(.4)[0],lerp(.4)[1]-dy),(lerp(.6)[0],lerp(.6)[1]-dy),lerp(.6)]
                    b["geometry"]=g[:3]+[dict(lon=x,lat=y) for x,y in notch]+g[3:]
                else:
                    # An L: the north-east quarter cut away, so the roof splits into two rectangles.
                    g=b["geometry"]
                    mx=(g[0]["lon"]+g[1]["lon"])/2; my=(g[1]["lat"]+g[2]["lat"])/2
                    b["geometry"]=[g[0],g[1],dict(lon=g[1]["lon"],lat=my),dict(lon=mx,lat=my),dict(lon=mx,lat=g[2]["lat"]),g[3],g[4]]
        roads=[e for e in data["elements"] if "highway" in e["tags"]]
        for road,surface in zip(roads,["asphalt","gravel","dirt","sett","asphalt","gravel"]):
            road["tags"]["surface"]=surface
        # Keep the synthetic park trees outside the added courtyard footprint.
        for item in data["elements"]:
            if item["type"]=="node" and item["lat"]>-22.9485:
                item["lat"]=-22.9485+(.5-.10)*.028
                item["lon"]=-43.18+(-.38+.021*(item["id"]//8%4*4+item["id"]%8))*.030
        for item in data["elements"]:
            for p in item.get("geometry",[item]):
                p["lon"]=(p["lon"]+43.18)*.14
                p["lat"]=(p["lat"]+22.9485)*.15
        def ring(role,size):
            return dict(type="way",role=role,ref=10000+size,geometry=[
                dict(lat=.00093+z*size*.00001,lon=-.00093+x*size*.00001)
                for x,z in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]])
        data["elements"].append(dict(type="relation",id=700,tags={"building":"school","height":"22"},
                                     members=[ring("outer",65),ring("inner",35)]))
        data["elements"].append(dict(type="way",id=701,tags=dict(landuse="forest"),
            geometry=[dict(lon=x,lat=z) for x,z in [(-.0013,-.00185),(-.0006,-.00185),
                (-.0006,-.00025),(-.0013,-.00025),(-.0013,-.00185)]]))
        return json.dumps(data).encode()
    tile=io.BytesIO()
    if "terrarium" in url:
        image=np.zeros((256,256,3),np.uint8)
        image[:,:,0]=128
        image[:,:,1]=(np.arange(256)+32)%256//4
        Image.fromarray(image).save(tile,format="PNG")
    else:
        Image.new("RGB",(256,256),(86,120,101)).save(tile,format="PNG")
    return tile.getvalue()


geography.fetch=offline
result=geography.extract(SimpleNamespace(task=Task()),-.0022,-.0022,.0022,.0022,14,True,forest_spacing=14)
city=result["city"]
with zipfile.ZipFile(io.BytesIO(base64.b64decode(result["bundle"]))) as source:
    source.extract("city.json",work/"Fixture")
doc=new_document("City")
doc.update(terrain={"size":257},graph={"nodes":[
    dict(op="heightfile",amount=100,image=result["png"],low=result["min_m"],high=result["max_m"],
         width_m=round(city["frame"]["width_m"],2),credits=json.dumps(result["metadata"])),
    dict(op="textureFile",amount=100,image=result["texture"]),dict(op="surfaceYL",amount=100,a=0,b=1)],"output":2})
oak=work/"Vegetation/export/english_oak.fbx"
if oak.exists():
    shutil.copyfile(oak,project/"Assets/english_oak.fbx")
archive=work/"City.zip"
files(doc,tiles=2,destination=archive)
with zipfile.ZipFile(archive,"a") as bundle:
    bundle.write(root/"engine/unity/README.md","README.md")
    if "--kits" in sys.argv:
        bundle.write(root/"out/city-kit/kit.json","YmirLandKit/kit.json")
        for kit in (root/"out/city-kit").glob("*/kit.fbx"):
            name=f"YmirLandKit/{kit.parent.name}/kit.fbx"
            target=project/"Assets"/name
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(kit,target)
            bundle.write(kit,name)
    if oak.exists():
        bundle.write(oak,"Vegetation/english_oak.fbx")
        graph=work/"Vegetation/Oak.treegen.json"
        if graph.exists():
            bundle.write(graph,"Vegetation/Oak.treegen.json")
    bundle.write(work/"Fixture/city.json","city.json")
    if "--materials" in sys.argv:
        keys=["road_asphalt_new","road_gravel","road_rural_dirt","road_cobblestone"]
        if "--kits" in sys.argv:
            catalog=json.loads((root/"out/city-kit/kit.json").read_text(encoding="utf8"))
            keys.extend(sorted({key for item in catalog["modules"] for key in item["materials"]}))
        for key in keys:
            for channel in ("albedo","normal","ao","metallic_smoothness"):
                name=f"textures/{key}/{channel}.png"
                if (root/"out"/name).exists():   # window_interior is a flat colour, without a texture set
                    bundle.write(root/"out"/name,name)
with zipfile.ZipFile(archive) as bundle:
    bundle.extractall(work/"Fixture")
(project/"ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 6000.6.10f1\n",encoding="utf8")
manifest={"dependencies":{"com.simsdev.ymirland":"file:../../Fixture/unity/Package"}}
(project/"Packages/manifest.json").write_text(json.dumps(manifest),encoding="utf8")
print(city["frame"],len(city["buildings"]))
