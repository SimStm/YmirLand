"""Benchmark isolated export RSS against a prediction made before the build."""
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ymirland.build_cost import estimate
from ymirland.build_worker import run_worker


def cases():
    mountain = {"op":"mountain","amount":38}
    for size in (257,513,1025,2049):
        yield "ridge",size,[mountain],{}
    for size in (257,513,1025):
        nodes = [mountain,{"op":"thermal","a":0,"amount":7},{"op":"altitudeYL","a":1,"amount":45},
                 {"op":"lutYL","a":1,"amount":80},{"op":"surfaceYL","a":1,"b":3,"mask":2,"amount":100}]
        yield "surface",size,nodes,{"target":"both","tolerance":5}
        yield "crop",size,nodes,{"extent":[.25,.25,.25]}
        yield "mask",size,nodes[:3],{}
        yield "erosion",size,[mountain,{"op":"hydroYL","amount":65,"a":0}],{}


    # Additional workloads with different operators and resolution overrides.
    for size in (513,1025):
        yield "polar",size,[mountain,{"op":"polarYL","a":0,"amount":42}],{}
        yield "relief",size,[{"op":"ridges","amount":6},{"op":"thermal","a":0,"amount":7,"resolution":257}],{}
        yield "snow",size,[mountain,{"op":"snowDepthYL","a":0,"amount":42}],{}


def main():
    results=[]
    with tempfile.TemporaryDirectory() as folder:
        for name,size,nodes,options in cases():
            doc={"graph":{"nodes":nodes,"output":len(nodes)-1},"terrain":{"size":size}}
            memory=estimate(doc,options)
            actual=run_worker(doc,options,Path(folder)/f"{name}-{size}.zip")
            if not actual:
                raise RuntimeError("Peak RSS unavailable")
            difference=round(100*(memory["estimated_peak_bytes"]/actual-1),1)
            print(name,size,round(memory["estimated_peak_bytes"]/2**20,1),round(actual/2**20,1),difference,flush=True)
            results.append(dict(case=name,**memory,measured_peak_bytes=actual,error_percent=difference))
    path=Path("out/build-memory.json")
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(results,indent=2),encoding="utf8")


if __name__=="__main__":
    main()
