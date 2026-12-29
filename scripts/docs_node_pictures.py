"""Before-and-after pictures of every node, for its page in the documentation.

    .venv/Scripts/python scripts/docs_node_pictures.py [--only a,b] [--out DIR]

Each node runs in a small example graph (``example``) and the core draws it (``ymirland/portrait.py``), so the pictures
need no window and no graphics card. Writes docs/site/public/images/nodes/<op>.webp: the input on the left and the
result on the right, or one picture for a node without a terrain before it. Run it again after a node changes its look.
"""
import argparse
import sys
from base64 import b64encode
from concurrent.futures import ProcessPoolExecutor
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SIZE = (560, 315)
TERRAIN = {"seed": 21, "relief": 560, "roughness": 55}
LOW = {"dunes": 150}  # peak elevation of the examples that need another one
NATURAL = {"style": "natural"}
RANGE = [{"op": "mountain", "amount": 45, "set": NATURAL}]
HILLS = [{"op": "noise", "amount": 40}, {"op": "erodeYL", "amount": 50, "a": 0, "set": {"style": "valleys", "fill": 45}}]
ROUGH = [{"op": "noise", "amount": 40}]
MESA = [{"op": "mesa", "amount": 52}]
ISLANDS = [{"op": "islands", "amount": 30, "set": NATURAL}]
CANYON = [{"op": "canyon", "amount": 35, "set": NATURAL}]
VOLCANO = [{"op": "volcano", "amount": 34, "set": NATURAL}]
DUNES = [{"op": "dunes", "amount": 48}, {"op": "scaleYL", "amount": 8, "a": 0}]
BUMPS = [{"op": "cellsYL", "amount": 45, "set": {"cells": 5}}]
PLAIN = [{"op": "noise", "amount": 40}, {"op": "scaleYL", "amount": 12, "a": 0}]
# The terrain each node starts from; the others start from RANGE.
BASE = {
    "erodeYL": ROUGH, "hydroYL": ROUGH, "rainYL": ROUGH, "thermal": ROUGH, "repeatYL": ROUGH, "smoothYL": ROUGH, "stackYL": ROUGH,
    "talusYL": MESA, "rockfallYL": CANYON, "bedsYL": RANGE, "jointsYL": MESA, "surfaceYL": MESA, "mineralYL": HILLS,
    "waterYL": HILLS, "floodYL": HILLS, "depthYL": HILLS, "wetYL": HILLS, "meanderYL": HILLS, "plantsYL": HILLS, "forestYL": HILLS,
    "ecologyYL": HILLS, "biomeYL": HILLS, "riverYL": HILLS, "flowYL": HILLS, "runoffYL": HILLS, "sedimentYL": HILLS, "streamYL": HILLS,
    "roadYL": HILLS, "windSandYL": PLAIN, "sandYL": DUNES, "shoreYL": ISLANDS, "glacierYL": ISLANDS, "floesYL": ISLANDS,
    "polarYL": ISLANDS, "brushYL": PLAIN, "strataYL": CANYON, "terraces": VOLCANO, "transferYL": PLAIN, "snowfieldYL": HILLS,
    "snowYL": HILLS, "snowDepthYL": HILLS, "iceYL": HILLS, "aoYL": HILLS, "debrisYL": ROUGH, "curvatureYL": HILLS, "wearYL": HILLS, "weatherYL": HILLS, "carryYL": HILLS, "pigmentYL": HILLS,
}
# What the example changes in the node itself.
SETUP = {
    "erodeYL": {"amount": 65, "set": {"style": "valleys", "fill": 40}}, "snowfieldYL": {"amount": 70, "set": {"bury": 50, "line": 45}},
    "talusYL": {"amount": 70, "iterations": 24, "set": {"style": "repose"}}, "iceCutYL": {"amount": 80, "set": {"style": "trough"}},
    "bedsYL": {"amount": 90, "set": {"style": "steps", "spacing": 60, "depth": 15, "hard": 80}}, "jointsYL": {"amount": 80, "set": {"shift": 60, "cells": 7}},
    "slabsYL": {"amount": 100, "set": {"density": 80, "block": 80, "cover": 60}},
    "rockfallYL": {"amount": 100, "set": {"stone": 100, "gravel": 100, "angle": 20}},
    "windSandYL": {"amount": 60}, "meanderYL": {"amount": 70, "set": {"river": 60}}, "surfaceYL": {"amount": 100, "overhang": 14},
    "hydroYL": {"amount": 100, "iterations": 48, "rain": 100, "broad": 60}, "thermal": {"amount": 30}, "smoothYL": {"amount": 60},
    "warpYL": {"amount": 60}, "waterYL": {"amount": 22}, "floodYL": {"iterations": 48, "rain": 12, "evaporation": 0, "amount": 100}, "depthYL": {"iterations": 48, "rain": 12, "evaporation": 0, "amount": 100},
    "tapYL": {"set": {"map": "flow"}}, "sedimentYL": {"channel": "flow", "iterations": 24}, "levelsYL": {"set": {"gamma": 220}},
    "gradientYL": {"set": {"shape": "cone"}}, "rangeYL": {"set": {"slopeLow": 45}}, "scaleYL": {"amount": 25}, "moveYL": {"amount": 75},
    "mergeYL": {"set": {"mode": "max"}}, "streamYL": {"amount": 100, "iterations": 48, "threshold": 4, "rain": 100},
    "iceYL": {"amount": 100, "iterations": 48, "snowline": 35}, "riverYL": {"amount": 60}, "flowYL": {"amount": 0}, "sandYL": {"amount": 90},
    "snowYL": {"amount": 40}, "snowDepthYL": {"amount": 5}, "rainYL": {"amount": 100}, "rocksYL": {"amount": 60}, "repeatYL": {"amount": 60},
    "layerYL": {"set": {"slopeLow": 40}}, "landYL": {"set": {"from": "crop", "to": "sand"}}, "landMaskYL": {"amount": 10, "set": {"class": "tree"}}, "weatherYL": {"amount": 100, "set": {"dirt": 90, "edges": 90}}, "carryYL": {"amount": 100, "set": {"streams": 100}},
    "roadYL": {"amount": 60}, "plantsYL": {"amount": 90, "iterations": 24, "set": {"canopy": 100}}, "glacierYL": {"sea": 35, "snowline": 40},
    "floesYL": {"sea": 35}, "polarYL": {"sea": 35, "snowline": 40}, "subtract": {"amount": 30}, "addHeight": {"amount": 40},
    "transferYL": {"destX": 60, "radius": 34}, "gradeYL": {"amount": 90}, "brushYL": {"amount": 100, "brushWidth": 70}, "switchYL": {"amount": 100},
    "stackYL": {"layers": [{"op": "terraces", "amount": 10}, {"op": "smoothYL", "amount": 20}]}, "slopeRock": {"amount": 90}, "wearYL": {"amount": 90},
    "ecologyYL": {"iterations": 30, "amount": 70, "sea": 10}, "forestYL": {"iterations": 30, "amount": 70, "sea": 10}, "aoYL": {"amount": 20},
    "pigmentYL": {"iterations": 40, "rain": 100, "amount": 100}, "blendYL": {"amount": 100},
}
# What a height node lays on the ground, so its result can be told from the relief: colour, and metres for the full colour.
CHANGED = ("weatherYL", "carryYL", "gradeYL", "landYL", "landMaskYL", "layerYL", "blendYL", "pigmentYL", "reverseYL", "maskMix", "logicYL")
LAID = {"snowfieldYL": ((.93, .95, .98), 5), "snowYL": ((.93, .95, .98), 5), "waterYL": ((.10, .30, .42), 1), "floodYL": ((.10, .30, .42), 9),
        "windSandYL": ((.85, .68, .42), 4), "sandYL": ((.85, .68, .42), 12), "rockfallYL": ((.45, .43, .41), 1.5)}
# The second height of the nodes that join two.
OTHER = {"subtract": BUMPS, "addHeight": BUMPS, "maximum": VOLCANO, "mergeYL": VOLCANO, "transferYL": VOLCANO, "mix": MESA,
         "combineYL": MESA, "switchYL": MESA}
PATH = [[.02, .62], [.2, .55], [.38, .62], [.55, .47], [.74, .5], [.98, .3]]


def sent(op):
    """The file an importing node opens, made here: a relief, a mask, a photo of the ground and a stepped pyramid."""
    if op == "modelYL":
        lines = []
        for k in range(5):  # a pyramid of five steps
            r = 5-k
            lines += [f"v {x} {y} {z}" for y in (k, k+1) for x, z in ((-r, -r), (r, -r), (r, r), (-r, r))]
            b = 8*k+1
            lines += [f"f {b+4} {b+5} {b+6} {b+7}", *(f"f {b+i} {b+(i+1)%4} {b+(i+1)%4+4} {b+i+4}" for i in range(4))]
        return {"model": "\n".join(lines), "metres": 1}
    y, x = np.mgrid[-1:1:512j, -1:1:512j]
    far = np.hypot(x, y)
    if op == "heightfile":
        pixels = np.clip(1-far, 0, 1)**.7*(.75+.25*np.cos(6*np.arctan2(y, x)+8*far))
    elif op == "maskFile":
        pixels = np.clip((.16-np.abs(far-.6))*30, 0, 1)+np.clip((.25-far)*30, 0, 1)
    else:
        from ymirland.surface import noise
        n = noise(512, 4, 5)[..., None]
        pixels = np.array((.34, .42, .20))*(1-n)+np.array((.80, .66, .45))*n
    buffer = BytesIO()
    Image.fromarray(np.rint(np.clip(pixels, 0, 1)*255).astype(np.uint8)).save(buffer, "PNG")
    return {"image": b64encode(buffer.getvalue()).decode()}


def classes():
    """A map of what covers the ground: woods and crops on grass, a lake and a village."""
    from ymirland.landcover import ID, picture
    from ymirland.surface import noise
    woods, fields = noise(512, 4, 5), noise(512, 9, 7)
    y, x = np.mgrid[0:512, 0:512]
    land = np.full((512, 512), ID["grass"], np.uint8)
    land[fields > .58], land[woods > .55] = ID["crop"], ID["tree"]
    land[np.hypot(x-150, (y-330)*1.6) < 70] = ID["water"]
    land[np.hypot(x-370, y-170) < 55] = ID["built"]
    buffer = BytesIO()
    Image.fromarray(picture(land)).save(buffer, "PNG")
    return b64encode(buffer.getvalue()).decode()


def example(op):
    """``(graph, index of the input, or None)`` that shows ``op`` at work."""
    from ymirland.graph import OPTIONAL, PORTS
    out, ports = PORTS[op]
    nodes = [dict(n) for n in BASE.get(op, RANGE)] if ports else []
    relief = len(nodes)-1 if ports else None

    def add(node):
        nodes.append(node)
        return len(nodes)-1

    node = {"op": op, "amount": 50, **AMOUNTS.get(op, {}), **SETUP.get(op, {})}
    if op in ("landYL", "landMaskYL"):
        node["a"] = add({"op": "textureFile", "amount": 100, "image": classes()})
    elif op == "receiveYL":
        node["a"] = add({"op": "portalYL", "amount": 0, "a": relief})
    elif op == "tapYL":
        relief = 1
        nodes[:] = [dict(n) for n in HILLS]
        node["a"] = 1
    elif op == "mineralYL":
        node.update(a=relief, b=add({"op": "sedimentYL", "amount": 60, "iterations": 24, "a": relief, "channel": "flow"}))
        node["mask"] = add({"op": "sedimentYL", "amount": 60, "iterations": 24, "a": relief, "channel": "deposits"})
    else:
        for i, kind in enumerate(ports):
            port = ("a", "b", "mask", "c")[i]
            if kind == "-" or port == "mask" and op != "combineYL":
                continue
            if kind == "h":
                ground = port == "a" or port == "c" and op == "layerYL" or ports[0] in "tm"
                node[port] = relief if ground else add(dict(OTHER.get(op, CANYON)[0]) if port == "b" else {"op": "crater", "amount": 48})
            elif kind == "m":
                node[port] = add({"op": "altitudeYL", "amount": 45, "a": relief} if port == "a" else
                                 {"op": "slopeYL", "amount": 35, "a": relief})
            else:
                ramps = ("alpine-forest", "sandstone") if op in ("blendYL", "layerYL") else ("sandstone", "rust-hills")
                node[port] = add({"op": "rampYL", "amount": 30, "a": relief, "set": {"ramp": ramps[port == "b"]}})
        if op == "blendYL":
            node["mask"] = add({"op": "slopeYL", "amount": 35, "a": relief})
    if op in ("textureFile", "maskFile", "heightfile", "modelYL"):
        node.update(sent(op))
    if op in ("pathYL", "roadYL", "maskPaint", "brushYL"):
        node["points"] = PATH
    if op in ("ridges", "mountain", "volcano", "canyon", "islands"):
        node["set"] = NATURAL
    return {"nodes": [*nodes, node], "output": len(nodes)}, relief


AMOUNTS = {}


def draw(graph, laid=None, before=None, terrain=TERRAIN):
    from types import SimpleNamespace

    from ymirland import portrait
    ctx = SimpleNamespace(home=SimpleNamespace(path=ROOT/".cache"))
    field, image, real = portrait.final(ctx, {"graph": graph, "terrain": terrain})
    y = portrait.scene(field.astype(np.float32), real or 2000)
    if y.shape != field.shape:
        raise ValueError("size")
    paint = portrait.dress(field) if image is None else image
    if laid:
        colour, metres = laid
        weight = np.clip((field-before)/metres, 0, 1)[..., None]
        paint = portrait.dress(before)*(1-weight)+np.array(colour)*weight
    lit = portrait.light(y).astype(np.float32)
    return portrait.view(y, portrait.linear(paint).astype(np.float32), lit, SIZE), field


def make(job):
    op, folder, amount = job
    AMOUNTS[op] = {"amount": amount}
    try:
        graph, before = example(op)
        shots, start = [], None
        # A colour node that changes a colour is compared with that colour, a mask node with its mask.
        node = graph["nodes"][-1]
        if before is not None:
            first = node["a"] if op in CHANGED else before
            shot, start = draw({**graph, "output": first})
            shots.append(shot)
        shots.append(draw(graph, LAID.get(op), start, {**TERRAIN, "relief": LOW.get(op, TERRAIN["relief"])})[0])
        gap = np.ones((SIZE[1], 6, 3))
        sheet = shots[0] if len(shots) == 1 else np.concatenate((shots[0], gap, shots[1]), axis=1)
        Image.fromarray(np.rint(np.clip(sheet, 0, 1)*255).astype(np.uint8)).save(folder/f"{op}.webp", quality=80, method=6)
        return op, None
    except Exception as err:  # noqa: BLE001
        return op, repr(err)


def main():
    from docs_nodes import catalog
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--only", default="")
    cli.add_argument("--out", type=Path, default=ROOT/"docs"/"site"/"public"/"images"/"nodes")
    cli.add_argument("--workers", type=int, default=4)
    options = cli.parse_args()
    options.out.mkdir(parents=True, exist_ok=True)
    wanted = [op for op in options.only.split(",") if op]
    jobs = [(op, options.out, n["amount"]) for op, n in catalog().items() if not wanted or op in wanted]
    with ProcessPoolExecutor(options.workers) as pool:
        for op, failure in pool.map(make, jobs):
            print(op, failure or "ok")


if __name__ == "__main__":
    main()
