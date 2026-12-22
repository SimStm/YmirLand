"""Measure two cold Unity exports and validate seams without stitching a global raster."""
import json
from pathlib import Path
import sys
import tempfile
import time
import zipfile

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ymirland.build_cost import estimate
from ymirland.build_worker import run_worker


def check(archive,count):
    previous={}
    for y in range(count):
        for x in range(count):
            data=archive.read(f"unity/tiles/{x}_{y}.r16")
            tile=np.frombuffer(data,"<u2").reshape(1025,1025)
            if x:
                np.testing.assert_array_equal(left,tile[:,0])
            if y:
                np.testing.assert_array_equal(previous[x],tile[0])
            left=tile[:,-1].copy()
            previous[x]=tile[-1].copy()


if __name__=="__main__":
    doc={"terrain":{"size":513},"graph":{"nodes":[{"op":"mountain","amount":38},
         {"op":"thermal","amount":7,"a":0},{"op":"lutYL","amount":80,"a":1},
         {"op":"surfaceYL","a":1,"b":2,"amount":100}],"output":3}}
    results=[]
    with tempfile.TemporaryDirectory() as temp:
        for count in (4,8):
            dst=Path(temp)/f"grid-{count}.zip"
            args=dict(tiles=count,tile_resolution=1025,detail=42)
            predicted=estimate(doc,args)["estimated_peak_bytes"]
            start=time.perf_counter()
            peak=run_worker(doc,args,dst)
            seconds=time.perf_counter()-start
            with zipfile.ZipFile(dst) as archive:
                assert archive.testzip() is None
                check(archive,count)
            row=dict(side=count*1024+1,tiles=count**2,peak_bytes=peak,estimate_bytes=predicted,
                     zip_bytes=dst.stat().st_size,seconds=round(seconds,2))
            print(row,flush=True)
            results.append(row)
    Path("out").mkdir(exist_ok=True)
    Path("out/tiles-memory.json").write_text(json.dumps(results,indent=2),encoding="utf8")
