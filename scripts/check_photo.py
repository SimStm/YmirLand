"""Check actual browser downloads and summarize sampled process working sets."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image


def check(folder):
    restored = json.loads((folder/"restored.json").read_text())
    assert restored["cancelled"] and restored["width"]>0
    stats = {}
    samples = []
    if (folder/"rss.csv").exists():
        with (folder/"rss.csv").open(encoding="utf-8-sig") as file:
            samples = [(int(a), int(b)) for a,b in list(csv.reader(file))[1:]]
        assert len(samples)>2, "missing working set samples"
    for label,size in (("first",2048),("medium",4096),("large",8192),("repeat",2048)):
        path = folder/label/f"YmirLand-{size}.png"
        timings = json.loads((path.parent/"times.json").read_text())
        with Image.open(path) as photo:
            assert photo.size==(size,size) and photo.mode=="RGBA"
            photo.load()
            if label=="first":
                baseline=photo.tobytes()
            if label=="repeat":
                assert baseline==photo.tobytes(), "fixed camera changed"
            # Boundaries across the center of the mountain must be opaque on both sides.
            for axis in range(2):
                for i in range(size*3//8, size*5//8+1):
                    if i%1024 not in (0,1023):
                        continue
                    x,y=(i,size//2) if axis else (size//2,i)
                    assert photo.getpixel((x,y))[3]==255,(x,y)
            reduced=np.asarray(photo.resize((256,256)),dtype=float)
            assert reduced[:,:,0].std()>10
            if label=="first":
                reference=reduced
            delta=float(np.mean(abs(reference-reduced)))
            assert delta<1.5, delta
        stats[label]=dict(pixels=size,bytes=path.stat().st_size,render_ms=timings["rendered"]-timings["start"],
                          mean_difference=round(delta,4))
        if samples:
            frame=[rss for t,rss in samples if timings["start"]<=t<=timings["end"]]
            stats[label].update(peak_mib=round(max(frame)/2**20,1),samples=len(frame))
    if samples:
        stats["baseline_mib"]=round(samples[0][1]/2**20,1)
    (folder/"report.json").write_text(json.dumps(stats,indent=2))
    print(stats)


if __name__=="__main__":
    check(Path(sys.argv[1]) if len(sys.argv)>1 else max(Path("out/photo").iterdir()))
