"""MIT. Stage or refresh a fixed Landscape import folder. No Unreal installation needed."""
import argparse
import json
import math
from pathlib import Path
import tempfile


def sync(source,destination):
    source,destination=Path(source).resolve(),Path(destination).resolve()
    if source==destination:
        raise ValueError("Use a separate destination")
    info=json.loads((source/"landscape.json").read_text(encoding="utf8"))
    side=info["vertices"]
    if info["version"]!=1 or side not in (64,127,253,505,1009,2017):
        raise ValueError("Unsupported landscape")
    if len(info["scale_xyz_cm"])!=3 or not all(math.isfinite(v) and v>0 for v in info["scale_xyz_cm"]):
        raise ValueError("Invalid scale")
    names=["height.r16","soil.png","rock.png","snow.png","landscape.json"]
    data={name:(source/name).read_bytes() for name in names}
    if len(data["height.r16"])!=side**2*2:
        raise ValueError("Invalid R16 length")
    for name in names[1:4]:
        png=data[name]
        if png[:8]!=bytes.fromhex("89504e470d0a1a0a") or png[16:24]!=side.to_bytes(4,"big")*2:
            raise ValueError("Layer size mismatch")
    destination.mkdir(parents=True,exist_ok=True)
    marker=destination/"landscape.json"
    if marker.exists():
        if json.loads(marker.read_text(encoding="utf8"))!=info:
            raise ValueError("Grid, origin or scale changed. Choose a new destination.")
    elif any(destination.iterdir()):
        raise ValueError("Choose an empty directory for the first import")
    with tempfile.TemporaryDirectory(dir=destination) as temp:
        for name in names:
            (Path(temp)/name).write_bytes(data[name])
        for name in names:
            (Path(temp)/name).replace(destination/name)
    return info


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    args=parser.parse_args()
    print(json.dumps(sync(Path(__file__).parent,args.destination),indent=2))
