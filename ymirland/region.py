"""Large real areas, brought in pieces and kept on disk at their measured resolution.

``geography.extract`` answers one area of up to 16 map tiles in memory, for a graph. A region is for what does not fit
there: tens of kilometres, or a 16k grid. It lives in ``<home>/regions/<id>/``:

- ``region.json``: the request, the frame, the state of every piece, the credits;
- ``heights.f32`` and ``photo.rgb``: the whole frame as flat arrays, opened as memory maps, so neither the import nor
  the export holds them in memory;
- ``roads/<cell>.json.gz``: the vectors of each cell, joined by id at the end;
- ``city.json``: the roads, and the buildings when asked for, in local metres.

Every finished piece is written down at once. The same request again, after a failure or a cancel, continues from there.
"""
from __future__ import annotations

import copy
import gzip
import hashlib
import json
import math
import re
import shutil
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np

from . import geography, landcover
from .features import FeatureError
from .home import read_json, write_json

VERSION = 1
PIECE = 4  # map tiles along a side of one piece: 16 tiles, the most one source call answers
LARGEST = 16640  # samples along a side: a 16,385 grid and the pixels its frame is rounded to
STAGES = ("elevation", "imagery", "vectors", "join", "city")
TRIES = 3
AT_ONCE = 3  # pieces asked together of a source that answers each with one file; tile services already get several
MAIN = ("motorway", "trunk", "primary", "secondary", "tertiary")
STREETS = (*MAIN, "unclassified", "residential", "living_street", "service", "busway", "road", "unknown")
# What is brought over the relief: degrees of a cell, Overture types and road classes.
CONTENT = {"none": (0, (), ()), "main_roads": (.5, ("segment",), MAIN), "roads": (.25, ("segment",), STREETS),
           "everything": (.1, None, ())}
MOST_CELLS = 64
# Metres between the samples each source really measured, best case. Finer grids only smooth.
MEASURED = {"terrarium": 30, "maptiler": 30, "opentopography": 30, "copernicus": 30, "usgs3dep": 10, "ahn": .5, "ign": 1,
            "nrw": 1, "bavaria": 1}
BYTES = {"elevation": 2.2e6, "imagery": .35e6, "vectors": 3e6}  # typical download of a piece, or of a cell
SECONDS = {"elevation": 4.0, "imagery": 2.5, "vectors": 15.0}
BUSY: set[str] = set()
GUARD = threading.Lock()


class Quiet:
    """The task of a call inside a stage: it can be cancelled, and does not move the count of the stage."""

    def __init__(self, task):
        self.task = task
        self.check, self.wait = task.check, task.wait
        self.ended = task.ended

    cancelled = property(lambda self: self.task.cancelled)

    def step(self, *_):
        self.check()

    def plan(self, *_):
        pass

    tick = skip = fail = end = plan


def metres_per_pixel(south, north, zoom):
    return 156543.03392*math.cos(math.radians((north+south)/2))/2**zoom


def stretch(south, north):
    """How far the scale strays from 1 at the northern and southern ends, in percent. The map has one scale, right at the
    middle latitude: a country that spans many degrees is too large at one end and too small at the other."""
    middle = math.cos(math.radians((north+south)/2))
    return round(100*max(abs(middle/math.cos(math.radians(v)) - 1) for v in (south, north)), 1)


def frame_of(south, west, north, east, zoom):
    """The square of pixels that holds the area, and the map tiles it lies on."""
    x0, y0 = geography.tilexy(north, west, zoom)
    x1, y1 = geography.tilexy(south, east, zoom)
    side = max(2, round(max(x1-x0, y1-y0)*256))
    x = round((x0+x1)*128 - side/2)
    y = round((y0+y1)*128 - side/2)
    left, top = x//256, y//256
    return {"zoom": zoom, "left": left, "top": top, "width": (x+side-1)//256-left+1, "height": (y+side-1)//256-top+1,
            "x": x-left*256, "y": y-top*256, "side": side}


def suggest(side_m, spacing_m, source_m):
    """Tiles and samples for Unity: tiles near 1.5 km, for driving, and no more samples than the area has."""
    finest = max(spacing_m, source_m)
    count = min((1, 2, 4, 8, 16), key=lambda c: abs(math.log(side_m/c/1500)))
    wanted = side_m/finest/count
    samples = next((q for q in (32, 64, 128, 256, 512, 1024, 2048, 4096) if q >= wanted*.75), 4096)
    return {"tiles": count, "tile_resolution": samples+1, "tile_m": round(side_m/count, 1),
            "spacing_m": round(side_m/count/samples, 2), "measured_m": round(finest, 2),
            "smooths": side_m/count/samples < finest*.6}


def plan(ctx, south, west, north, east, spacing=20, elevation="terrarium", imagery="eox", imagery_detail=0,
         content="main_roads"):
    """What a region will take, before anything is asked of a server."""
    if not (-85 <= south < north <= 85 and -180 <= west < east <= 180):
        raise FeatureError("Invalid bounds. Split areas crossing the antimeridian.")
    if not .25 <= spacing <= 1000:
        raise FeatureError("Choose a spacing from 0.25 to 1000 metres.")
    zoom = max(1, math.ceil(math.log2(metres_per_pixel(south, north, 0)/spacing) - .01))
    deepest = geography._limit(ctx, "elevation", elevation)
    if zoom > deepest:
        raise FeatureError(f"{elevation} goes down to {metres_per_pixel(south, north, deepest):.1f} m here. "
                           "Choose a larger spacing.")
    deepest = geography._limit(ctx, "imagery", imagery)
    if zoom + imagery_detail > deepest and not imagery.startswith("custom:"):
        raise FeatureError(f"{imagery} has no more detail than zoom {deepest}. Lower the image detail.")
    frame = frame_of(south, west, north, east, zoom)
    unit = metres_per_pixel(south, north, zoom)
    side, photo_side = frame["side"], frame["side"]*2**imagery_detail
    if side < 32:
        raise FeatureError("Area too small for this spacing.")
    if side > LARGEST or photo_side > LARGEST:
        fits = max(north-south, (east-west)*math.cos(math.radians((north+south)/2)))*111320/(LARGEST/2**imagery_detail)
        raise FeatureError(f"{max(side, photo_side)} samples a side are too many (maximum {LARGEST}). "
                           f"Use a spacing of {math.ceil(fits)} m or more, a smaller area, or less image detail.")
    pieces = math.ceil(frame["width"]/PIECE)*math.ceil(frame["height"]/PIECE)
    boxes = cells(south, west, north, east, content)
    if len(boxes) > MOST_CELLS:
        raise FeatureError(f"{len(boxes)} cells of vectors are too many (maximum {MOST_CELLS}). "
                           "Bring only the main roads, or a smaller area.")
    raw = (frame["width"]*frame["height"]*65536)*(4+3*4**imagery_detail)
    count = {"elevation": pieces, "imagery": pieces, "vectors": len(boxes)}
    download = sum(BYTES[k]*v*(4**imagery_detail if k == "imagery" else 1) for k, v in count.items())
    seconds = sum(SECONDS[k]*v*(2**imagery_detail if k == "imagery" else 1) for k, v in count.items()) + side**2*6e-8
    free = shutil.disk_usage(ctx.home.path if ctx.home.path.exists() else ctx.home.path.anchor or ".").free
    return {"frame": frame, "zoom": zoom, "side": side, "spacing_m": round(unit, 3), "width_m": round(side*unit, 2),
            "pieces": pieces, "cells": len(boxes), "download_bytes": int(download), "disk_bytes": int(raw),
            "free_bytes": free, "fits": free > raw*1.2 + 1e9, "seconds": round(seconds),
            "scale_error_percent": stretch(south, north), "suggestion": suggest(side*unit, unit, MEASURED.get(elevation, unit))}


def cells(south, west, north, east, content):
    """Boxes of the vector requests. Aligned to the globe, so two regions side by side share their downloads."""
    step = CONTENT[content][0]
    if not step:
        return []
    def span(a, b):
        return range(math.floor(a/step + 1e-9), math.ceil(b/step - 1e-9))
    return [tuple(round(v*step, 6) for v in (j, i, j+1, i+1)) for j in span(south, north) for i in span(west, east)]


def folder(ctx, ident):
    if not isinstance(ident, str) or not re.fullmatch(r"[a-z0-9-]{1,80}", ident):
        raise FeatureError("Invalid region id")
    return ctx.home.path/"regions"/ident


def load(ctx, ident):
    data = read_json(folder(ctx, ident)/"region.json")
    if not isinstance(data, dict) or data.get("version") != VERSION:
        raise FeatureError(f"No region {ident!r}. List them with list_regions.", 404)
    return data


def arrays(ctx, data, mode="r"):
    """Heights (metres) and photo (RGB) of the whole tile frame, as files."""
    frame, detail, at = data["frame"], data["request"]["imagery_detail"], folder(ctx, data["id"])
    shape = (frame["height"]*256, frame["width"]*256)
    heights = np.memmap(at/"heights.f32", np.float32, mode, shape=shape)
    photo = np.memmap(at/"photo.rgb", np.uint8, mode, shape=(shape[0]*2**detail, shape[1]*2**detail, 3))
    return heights, photo


def cropped(ctx, data):
    """The square the person chose, out of the tile frame. Views, still on disk."""
    heights, photo = arrays(ctx, data)
    f, k = data["frame"], 2**data["request"]["imagery_detail"]
    return (np.asarray(heights)[f["y"]:f["y"]+f["side"], f["x"]:f["x"]+f["side"]],
            np.asarray(photo)[f["y"]*k:(f["y"]+f["side"])*k, f["x"]*k:(f["x"]+f["side"])*k])


def extremes(field):
    low, high = math.inf, -math.inf
    for start in range(0, len(field), 512):
        strip = field[start:start+512]
        low, high = min(low, float(strip.min())), max(high, float(strip.max()))
    return low, high


def summary(data):
    states = {k: {"done": sum(v == "done" for v in data[k].values()), "total": len(data[k]),
                  "failed": {n: data["errors"].get(f"{k}:{n}", "") for n, v in data[k].items() if v == "failed"}}
              for k in ("elevation", "imagery", "vectors")}
    return {"id": data["id"], "name": data["name"], "complete": data["complete"], "updated": data["updated"],
            "request": data["request"], "width_m": data["width_m"], "spacing_m": data["spacing_m"],
            "side": data["frame"]["side"], "progress": states, **data.get("result", {})}


def listing(ctx):
    root = ctx.home.path/"regions"
    found = []
    for path in sorted(root.glob("*/region.json")) if root.is_dir() else []:
        data = read_json(path)
        if isinstance(data, dict) and data.get("version") == VERSION:
            size = sum(p.stat().st_size for p in path.parent.rglob("*") if p.is_file())
            found.append(summary(data) | {"bytes": size})
    return found


def delete(ctx, ident):
    data, at = load(ctx, ident), folder(ctx, ident)
    with GUARD:
        if ident in BUSY:
            raise FeatureError("This region is being imported or exported.", 409)
    size = sum(p.stat().st_size for p in at.rglob("*") if p.is_file())
    shutil.rmtree(at)
    return {"deleted": data["id"], "freed": size}


class working:
    """One import or export of a region at a time."""

    def __init__(self, ident):
        self.ident = ident

    def __enter__(self):
        with GUARD:
            if self.ident in BUSY:
                raise FeatureError("This region is already being imported or exported.", 409)
            BUSY.add(self.ident)

    def __exit__(self, *_):
        with GUARD:
            BUSY.discard(self.ident)


def start(ctx, name, request, planned):
    """The region of this request: the one on disk, to continue, or a new one."""
    digest = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()[:10]
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40] or "region"
    for path in (ctx.home.path/"regions").glob(f"*-{digest}/region.json"):
        return load(ctx, path.parent.name)
    if not planned["fits"]:
        raise FeatureError(f"This region needs {planned['disk_bytes']/1e9:.1f} GB on disk and only "
                           f"{planned['free_bytes']/1e9:.1f} GB are free.")
    frame = planned["frame"]
    pieces = [f"{x}_{y}" for y in range(0, frame["height"], PIECE) for x in range(0, frame["width"], PIECE)]
    box = [request[k] for k in ("south", "west", "north", "east")]
    data = {"version": VERSION, "id": f"{slug}-{digest}", "name": name, "request": request, "frame": frame,
            "width_m": planned["width_m"], "spacing_m": planned["spacing_m"], "complete": False, "joined": False,
            "elevation": dict.fromkeys(pieces, "waiting"), "imagery": dict.fromkeys(pieces, "waiting"),
            "vectors": {",".join(f"{v:g}" for v in b): "waiting" for b in cells(*box, request["content"])},
            "filled": [], "errors": {}, "credits": [], "created": time.time(), "updated": time.time()}
    at = folder(ctx, data["id"])
    at.mkdir(parents=True, exist_ok=True)
    shape = frame["width"]*frame["height"]*65536
    for file, size in (("heights.f32", shape*4), ("photo.rgb", shape*3*4**request["imagery_detail"])):
        with (at/file).open("wb") as stream:
            stream.truncate(size)
    write_json(at/"region.json", data)
    return data


def attempt(task, work):
    """``work()``, again after a pause when the network failed."""
    for left in range(TRIES-1, -1, -1):
        try:
            return work()
        except geography.TooMuch:
            raise
        except (OSError, geography.http.client.HTTPException, ValueError, KeyError):
            if not left:
                raise
            task.wait(2*(TRIES-left))


def imported(ctx, south, west, north, east, name="Region", spacing=20, elevation="terrarium", imagery="eox",
             imagery_detail=0, content="main_roads", vector_sources=("overture", "osm")):
    """Bring the region, or what is missing of it. A piece that fails does not stop the others."""
    request = {"south": south, "west": west, "north": north, "east": east, "spacing": spacing, "elevation": elevation,
               "imagery": imagery, "imagery_detail": imagery_detail, "content": content}
    planned = plan(ctx, **request)
    task = ctx.task
    task.plan(*STAGES)
    data = start(ctx, name, request, planned)
    at = folder(ctx, data["id"])
    quiet = copy.copy(ctx)
    quiet.task = Quiet(task)

    def save(kind=None, key=None, state=None, error="", credits=()):
        if kind:
            data[kind][key] = state
            data["errors"].pop(f"{kind}:{key}", None)
            if error:
                data["errors"][f"{kind}:{key}"] = error[:300]
        data["credits"] = [*dict.fromkeys([*data["credits"], *(c for c in credits if c)])]
        data["updated"] = time.time()
        write_json(at/"region.json", data)

    def run(kind, bring):
        """Every piece of ``kind`` that is not done."""
        todo = [k for k, state in data[kind].items() if state != "done"]
        if not todo:
            task.skip(kind)
            return
        task.step(kind, len(data[kind]), len(data[kind])-len(todo))
        lost = ""
        together = AT_ONCE if kind == "elevation" and elevation in geography.LIDAR else 1

        def one(key):
            task.check()
            try:
                return key, attempt(task, lambda: bring(key)), ""
            except geography.TooMuch:
                raise
            except geography.SOURCE_ERRORS as e:
                return key, (), str(getattr(e, "reason", "") or e or type(e).__name__)[:200]

        with ThreadPoolExecutor(together) as pool:
            waiting = [pool.submit(one, key) for key in todo]
            try:
                for answer in as_completed(waiting):
                    key, credits, error = answer.result()
                    lost = error or lost
                    save(kind, key, "failed" if error else "done", error, credits)
                    if not error:
                        task.tick()
            except BaseException:
                for later in waiting:
                    later.cancel()
                raise
        failed = sum(state == "failed" for state in data[kind].values())
        if failed:
            task.fail(f"{failed} of {len(data[kind])}: {lost}")

    with working(data["id"]):
        heights, photo = arrays(ctx, data, "r+")
        frame, detail = data["frame"], imagery_detail

        def tiles(key):
            x, y = map(int, key.split("_"))
            return x, y, min(PIECE, frame["width"]-x), min(PIECE, frame["height"]-y)

        def relief(key):
            x, y, w, h = tiles(key)
            where = (frame["zoom"], frame["left"]+x, frame["top"]+y, w, h)
            filled = False
            try:
                field, credits = geography._elevation(quiet, elevation, *where)
            except geography.TooMuch:
                raise
            except FeatureError:  # the source does not reach here: open sea, or past a border
                if elevation == "terrarium":
                    raise
                field, credits = geography._elevation(quiet, "terrarium", *where)
                field, filled = np.maximum(field, 0), True
            heights[y*256:(y+h)*256, x*256:(x+w)*256] = field
            with GUARD:
                data["joined"] = data["complete"] = False
                data["filled"] = [*(k for k in data["filled"] if k != key), *([key] if filled else [])]
            return credits

        def picture(key):
            x, y, w, h = tiles(key)
            where = (frame["zoom"], frame["left"]+x, frame["top"]+y, w, h, detail)
            try:
                pixels, credits = geography._imagery(quiet, imagery, *where)
            except geography.TooMuch:
                raise
            except FeatureError:
                if imagery == "eox":
                    raise
                pixels, credits = geography._imagery(quiet, "eox", *where, True)
            k = 256*2**detail
            photo[y*k:(y+h)*k, x*k:(x+w)*k] = np.asarray(pixels)
            return credits

        (at/"roads").mkdir(exist_ok=True)

        def vectors(key):
            answer = vector_cell(quiet, tuple(map(float, key.split(","))), content, vector_sources, len(data["vectors"]))
            text = json.dumps(answer["elements"], separators=(",", ":"), ensure_ascii=False).encode()
            (at/"roads"/(key.replace(",", "_")+".json.gz")).write_bytes(gzip.compress(text, 5))
            data["complete"] = False
            return [answer.get("credit", "")]

        try:
            run("elevation", relief)
            run("imagery", picture)
            run("vectors", vectors)
        finally:
            heights.flush()
            photo.flush()
        if "failed" in data["elevation"].values():
            task.skip("join")
            task.skip("city")
            save()
            return summary(data)
        if data["joined"]:
            task.skip("join")
        else:
            task.step("join", len(data["filled"]))
            join(heights, data, task)
            heights.flush()
            data["joined"] = True
            save()
        if data["complete"]:
            task.skip("city")
        else:
            finish(ctx, data, task)
            data["complete"] = all(v == "done" for k in ("elevation", "imagery", "vectors") for v in data[k].values())
            save()
        task.end()
        return summary(data)


def vector_cell(ctx, box, content, sources, count):
    """The vectors of one cell, from the first source that answers. OpenStreetMap's shared servers are not for long
    lists of cells: they are asked only when the region has few, and never for a cell larger than they accept."""
    from . import overture_query, vector_sources
    _, kinds, classes = CONTENT[content]
    failures = []
    for source in sources:
        try:
            if source == "overture":
                return overture_query.vectors(ctx, *box, kinds, classes)
            if content != "everything" or count > 4:
                continue
            for _, _, read in vector_sources.attempts(ctx, box, ("osm",)):
                try:
                    answer = read()
                    if "remark" in answer or "elements" not in answer:
                        raise ValueError("Incomplete response")
                    return answer
                except (OSError, ValueError, KeyError) as e:
                    failures.append(f"osm: {str(e)[:120]}")
        except (OSError, ValueError, KeyError) as e:
            failures.append(f"{source}: {str(e)[:160]}")
    raise ValueError(" ".join(failures) or "No source of vectors")


def join(heights, data, task, reach=128):
    """A piece another source had to fill does not start with a step: the difference at each border fades inside it."""
    filled = set(data["filled"])
    frame = data["frame"]
    fade = np.linspace(1, 0, reach, dtype=np.float32)
    for key in sorted(filled):
        x, y = map(int, key.split("_"))
        w, h = min(PIECE, frame["width"]-x)*256, min(PIECE, frame["height"]-y)*256
        piece = heights[y*256:y*256+h, x*256:x*256+w]
        for dx, dy in ((-PIECE, 0), (PIECE, 0), (0, -PIECE), (0, PIECE)):
            if f"{x+dx}_{y+dy}" not in data["elevation"] or f"{x+dx}_{y+dy}" in filled:
                continue
            if dx:
                near = heights[y*256:y*256+h, x*256-1 if dx < 0 else x*256+w]
                line = piece[:, :reach] if dx < 0 else piece[:, ::-1][:, :reach]
                line += (near-line[:, 0])[:, None]*fade[None, :line.shape[1]]
            else:
                near = heights[y*256-1 if dy < 0 else y*256+h, x*256:x*256+w]
                line = piece[:reach] if dy < 0 else piece[::-1][:reach]
                line += (near-line[0])[None]*fade[:line.shape[0], None]
        task.tick()


def metadata(data):
    frame, request = data["frame"], data["request"]
    origin = [frame["left"]*256+frame["x"], frame["top"]*256+frame["y"]]
    pinned = [frame["zoom"], *origin, frame["side"], frame["side"]]
    return {"requested_bbox_4326": [request[k] for k in ("south", "west", "north", "east")], "crs": "EPSG:3857",
            "zoom": frame["zoom"], "pixel_origin": origin, "width": frame["side"], "height": frame["side"],
            "sources": {k: request[k] for k in ("elevation", "imagery", "imagery_detail", "content")},
            "credits": [*data["credits"], "© OpenStreetMap contributors https://www.openstreetmap.org/copyright ODbL"],
            "frame_id": hashlib.sha256(json.dumps(pinned).encode()).hexdigest(), "region": data["id"]}


def elements(ctx, data):
    """The vectors of every cell, each id once: a road or a building across a border is whole in both cells."""
    seen, found = set(), []
    for path in sorted((folder(ctx, data["id"])/"roads").glob("*.json.gz")):
        for element in json.loads(gzip.decompress(path.read_bytes())):
            key = (element.get("type"), element.get("id"))
            if key not in seen:
                seen.add(key)
                found.append(element)
    return found


def finish(ctx, data, task):
    """Heights of the whole region, and its city.json."""
    field, _ = cropped(ctx, data)
    low, high = extremes(field)
    result = {"min_m": round(low, 3), "max_m": round(high, 3), "roads": 0, "road_km": 0, "buildings": 0}
    path = folder(ctx, data["id"])/"city.json"
    if data["request"]["content"] == "none":
        task.skip("city")
        path.unlink(missing_ok=True)
    else:
        from .city import derive
        found = elements(ctx, data)
        task.step("city", len(found))
        city = derive({"elements": found}, metadata(data), field, tick=task.tick)
        if any("Overture" in c for c in data["credits"]):
            from .overture_query import CREDIT
            city["attribution"].append(dict(text=CREDIT, license="ODbL-1.0", url="https://docs.overturemaps.org/attribution/"))
        path.write_text(json.dumps(city, ensure_ascii=False, separators=(",", ":"), allow_nan=False), encoding="utf-8")
        metres = sum(math.dist(a, b) for r in city["roads"] for p in [list(zip(r["xyz"][::3], r["xyz"][2::3]))]
                     for a, b in zip(p, p[1:]))
        result.update(roads=len({r["id"] for r in city["roads"]}), road_km=round(metres/1000, 1), buildings=len(city["buildings"]))
    data["result"] = result


def preview(ctx, ident, side=1025, land=False):
    """The region small enough for a graph, in the shape of ``geography.extract``."""
    from PIL import Image
    data = load(ctx, ident)
    if "result" not in data:
        raise FeatureError("This region is not complete. Import it again to continue.", 409)
    field, photo = cropped(ctx, data)
    size = min(side, len(field))
    result = geography.output(reduced(field, size))
    result["texture"] = geography.photo_text(Image.fromarray(reduced(photo, min(2048, len(photo)))))
    result["metadata"] = metadata(data) | {"min_m": result["min_m"], "max_m": result["max_m"], "width": size, "height": size,
                                           "width_m": data["width_m"], "measured_side": len(field)}
    result["region"] = summary(data)
    if land:
        own = {"metadata": metadata(data)}
        geography.land_into(ctx, own, field, photo, data["spacing_m"])
        result["land"], result["metadata"]["land"] = own["land"], own["metadata"]["land"]
    return result


def reduced(field, side):
    """``field`` averaged down to ``side`` samples, read a strip at a time."""
    n = len(field)
    if side >= n:
        return np.array(field)
    edges = np.linspace(0, n, side+1).astype(int)
    out = np.empty((side, side, *field.shape[2:]), np.float32)
    counts = np.diff(edges).reshape(-1, *[1]*(field.ndim-2))
    for k in range(side):
        line = field[edges[k]:edges[k+1]].mean(axis=0, dtype=np.float32)
        out[k] = np.add.reduceat(line, edges[:-1], axis=0)/counts
    return np.rint(out).astype(np.uint8) if field.dtype == np.uint8 else out


class Folder:
    """A folder with the two calls of ``ZipFile`` the package uses."""

    def __init__(self, root):
        self.root = root

    def writestr(self, name, data):
        path = self.root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode())

    def write(self, source, name):
        path = self.root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, path)


def export(ctx, ident, tiles=0, tile_resolution=0, packed=True, out="", land=True):
    """A Unity package straight from the measured samples: no graph, and only one tile in memory at a time."""
    import zipfile

    from . import tiles as grid
    from .build_cost import unity_seconds
    data = load(ctx, ident)
    if "result" not in data:
        raise FeatureError("This region is not complete. Import it again to continue.", 409)
    unit = data["spacing_m"]
    advice = suggest(data["width_m"], unit, MEASURED.get(data["request"]["elevation"], unit))
    if not tiles:
        tiles, tile_resolution = advice["tiles"], tile_resolution or advice["tile_resolution"]
    if tiles not in (1, 2, 4, 8, 16):
        raise FeatureError("Invalid tile count")
    side = tiles*(grid.resolution(data["frame"]["side"]-1, tiles, tile_resolution)-1)+1
    root = ctx.path(out, what="out") if out else folder(ctx, ident)/"exports"
    root.mkdir(parents=True, exist_ok=True)
    needed = side**2*5 + 3e7
    if shutil.disk_usage(root).free < needed + 5e8:
        raise FeatureError(f"The package can take {needed/1e9:.1f} GB and the disk has less than that free.")
    task = ctx.task
    task.plan("tiles", *(["land"] if land else []), "package")
    final = root/f"{ident}-{tiles}x{tiles}{'.zip' if packed else ''}"
    if not packed and final.exists():
        raise FeatureError(f"{final.as_posix()} already exists. Choose another folder, or delete it first.", 409)
    temp = root/(final.name+".part")
    if temp.is_dir():
        shutil.rmtree(temp)
    classes = {}
    with working(ident):
        field, photo = cropped(ctx, data)
        meta = metadata(data)
        manifest = {"axes": ["east", "up", "south"], "units": "m", "origin_xz": [0, 0], "frame_id": meta["frame_id"],
                    "pixel_m": data["width_m"]/(len(field)-1), "side_pixels": len(field), "min_m": data["result"]["min_m"],
                    "max_m": data["result"]["max_m"], "source_metadata": [json.dumps(meta, ensure_ascii=False)]}
        try:
            archive = (zipfile.ZipFile(temp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=2) if packed
                       else Folder(temp))
            task.step("tiles", tiles**2)

            def written():
                task.tick()
                task.check()

            grid.write_tiles(archive, manifest, field, photo, tiles, tile_resolution, written=written)
            if land:
                quiet = copy.copy(ctx)
                quiet.task = Quiet(task)
                task.step("land")
                size = (landcover.tile_side(data["width_m"]/tiles, tiles)-1)*tiles+1
                try:
                    found = attempt(task, lambda: landcover.classes(quiet, meta["zoom"], *meta["pixel_origin"], field, photo, unit, size))
                    landcover.write_tiles(archive, found, tiles)
                    classes = landcover.shares(found)
                    manifest["source_metadata"].append(landcover.CREDIT)
                    del found
                except geography.SOURCE_ERRORS as e:  # the terrain is whole without them
                    task.fail(str(e)[:200] or type(e).__name__)
            task.step("package")
            city = folder(ctx, ident)/"city.json"
            if city.is_file():
                archive.write(city, "unity/city.json")
            archive.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
            if packed:
                archive.close()
            temp.replace(final)
        except BaseException:
            if packed:
                archive.close()
                temp.unlink(missing_ok=True)
            else:
                shutil.rmtree(temp, ignore_errors=True)
            raise
        task.end()
    size = final.stat().st_size if packed else sum(p.stat().st_size for p in final.rglob("*") if p.is_file())
    return {"file": final.as_posix(), "bytes": size, "tiles": tiles, "tile_resolution": manifest["unity"]["resolution"],
            "side": side, "spacing_m": round(data["width_m"]/(side-1), 3),
            "unity_seconds": unity_seconds(tiles**2, manifest["unity"]["resolution"], data["result"]["roads"]), "city": city.is_file(), "land": classes, "suggestion": advice,
            "map_gaps": landcover.gaps(classes, (data["width_m"]/1000)**2, data["result"]["road_km"], data["request"]["content"] == "main_roads")
                        if classes and data["request"]["content"] != "none" else {}}
