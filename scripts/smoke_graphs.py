"""Build small deterministic documents for visual and numeric checks without external requests."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

import numpy as np
from PIL import Image
from ymirland.graph import PORTS
from ymirland.terrain import evaluate, encode, generate, output


def fixtures():
    field=generate(size=257,seed=19)
    y,x=np.mgrid[0:257,0:257]
    pattern=np.stack([90+45*np.sin(x*.16),110+30*np.sin(y*.33),70+25*np.cos((x+y)*.2)],axis=2)
    photos={"heightfile":output(field)["png"],"maskFile":encode(Image.fromarray(x.clip(0,255).astype(np.uint8))),
            "textureFile":encode(Image.fromarray(pattern.astype(np.uint8)))}
    for op,(kind,ports) in PORTS.items():
        nodes=[]
        def add(name,amount=50,**args):
            nodes.append({"op":name,"amount":amount,**args})
            return len(nodes)-1
        def height():
            if not nodes:
                add("mountain",42)
            return 0
        args={}
        for key,typ in zip(("a","b","mask","c"),ports):
            if typ=="-" or key=="mask":
                continue
            if typ=="h":
                args[key]=height() if key=="a" else add("crater" if key=="b" else "ridges")
            if typ=="m":
                args[key]=add("slopeYL" if key=="a" else "altitudeYL",22,a=height())
            if typ=="t":
                args[key]=add("textureFile",image=photos["textureFile"]) if key=="b" else add("colorYL",a=height())
        if op in ("glacierYL","polarYL","floesYL"):
            args.update(sea=21,snowline=34,fragment=55,freeze=48,drift=70,bearing=37,iterations=18)
        if op=="transferYL":
            args.update(radius=48,destX=60,destY=50)
        if op=="receiveYL":
            nodes[0]["group"]="Fjord/Serra"
            args["a"]=add("portalYL",a=0,label="Fjord",group="Fjord/Serra")
            args["group"]="Fjord/Litoral"
        if op=="stackYL":
            args.update(loops=2,layers=[{"op":"terraces","amount":8},{"op":"smoothYL","amount":10}])
        if op=="modelYL":
            args["model"]="v -1 0 -1\nv 1 0 -1\nv 1 0 1\nv -1 0 1\nv 0 950 0\nf 1 2 5\nf 2 3 5\nf 3 4 5\nf 4 1 5"
        if op in photos:
            args["image"]=photos[op]
        if op in ("surfaceYL","blendYL","thermal"):
            args["mask"]=add("altitudeYL",26,a=height())
        if op=="tapYL":
            args["a"]=add("erodeYL",50,a=height())
            args["set"]={"map":"wear"}
        if op=="layerYL":
            args["set"]={"blend":"overlay","altLow":30}
        if op=="roadYL":
            args["mask"]=add("pathYL",25)
        amount={"transferYL":100,"swatchYL":50,"stackYL":100,"thermal":12,"brushYL":84,"moveYL":72,"gradeYL":90,"repeatYL":15,"logicYL":45,"terraces":6,
                "mix":50,"sandYL":75,"wetYL":20,"lutYL":75,"switchYL":0,"invert":0,"surfaceYL":100}.get(op,42)
        out=add(op,amount,**args)
        yield op,{"nodes":nodes,"output":out}


if __name__=="__main__":
    folder=Path("out/visual")
    folder.mkdir(exist_ok=True,parents=True)
    docs=dict(fixtures())
    for op,g in docs.items():
        try:
            result=evaluate(g,size=257,render=True)
            assert np.isfinite(result["preview"]).all()
            assert result["png"]
            if result["kind"]!="h":
                assert result["texture"]
        except Exception:
            print("FAILED",op,g["output"])
            raise
    (folder/"fixtures.json").write_text(json.dumps(docs))
    print(len(docs),"graphs checked")
