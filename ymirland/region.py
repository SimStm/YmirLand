"""Large real areas, brought in pieces and kept on disk at their measured resolution.

``geography.extract`` answers one area of up to 16 map tiles in memory, for a graph. A region is for what does not fit
there: tens of kilometres, or a 16k grid. It lives in ``<home>/regions/<id>/``:

- ``region.json``: the request, the frame, the state of every piece, the credits;
- ``heights/`` and ``photo/``: one file per piece, made of small compressed blocks (``mosaic.py``), so neither the import
  nor the export holds the region in memory. Regions of before have the same as two plain files, ``heights.f32`` and
  ``photo.rgb``, and go on with them;
- ``roads/<cell>.json.gz``: the vectors of each cell, joined by id at the end;
- ``city.json``: the roads, and the buildings when asked for, in local metres.

The files hold map tiles, in Web Mercator. That map has one right scale, at one latitude, so a region so tall that it
would stray by more than ``STRAIGHTEN`` percent is read through a map of its own (``local.py``), with no second copy.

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

from . import geography, landcover, local, mosaic
from .features import FeatureError
from .home import read_json, write_json

VERSION = 2
READABLE = (1, 2)  # 1: heights and photo as plain files
PIECE = 4  # map tiles along a side of one piece: 16 tiles, the most one source call answers
LARGEST = 65792  # samples along a side: a 65,537 grid and the pixels its frame is rounded to
STRAIGHTEN = 1  # percent of scale error of Web Mercator from which a region gets a map of its own
STAGES = ("elevation", "imagery", "vectors", "join", "city")
TRIES, MOST_TRIES = 3, 20  # times a piece is asked for
AT_ONCE, MOST_AT_ONCE = 5, 50  # pieces asked for together: nearly all the time is waiting for the network
CELLS_AT_ONCE = 12  # at most, of the cells of vectors: each holds a database in memory
SOCKETS = 60  # downloads of tiles at the same time, at most: with many pieces together each gets fewer
READS = 96  # the same, of the database
MANY_PIECES = 64  # from here on the open sea is brought coarse, and the state is written every second only
DEEP, COARSER = -5, 3  # metres of the highest point of an open sea, and the zoom levels it is brought coarser by
MAIN = ("motorway", "trunk", "primary", "secondary", "tertiary")
STREETS = (*MAIN, "unclassified", "residential", "living_street", "service", "busway", "road", "unknown")
# What is brought over the relief: degrees of a cell, Overture types and road classes.
CONTENT = {"none": (0, (), ()), "highways": (1, ("segment",), MAIN[:2]), "arterials": (1, ("segment",), MAIN[:3]),
           "main_roads": (.5, ("segment",), MAIN),
           "streets": (.25, ("segment",), tuple(k for k in STREETS if k != "service")), "roads": (.25, ("segment",), STREETS),
           "everything": (.1, None, ())}
MOST_CELLS = 64  # more requests than this only after the person said yes
# Metres between the samples each source really measured, best case. Finer grids only smooth.
MEASURED = {"terrarium": 30, "maptiler": 30, "opentopography": 30, "copernicus": 30, "usgs3dep": 10, "ahn": .5, "ign": 1,
            "nrw": 1, "bavaria": 1}
BYTES = {"elevation": 2.2e6, "imagery": .35e6, "vectors": 3e6}  # typical download of a piece, or of a cell
PACKED = {"heights": .8, "photo": .35}  # bytes on disk for each sample and each pixel, rounded up
SECONDS = {"elevation": 4.0, "imagery": 2.5}
USEFUL = {"elevation": 16, "imagery": 16, "vectors": 4}  # together, beyond which the time hardly falls (relief of Japan: 1.2 pieces a second with 5, 3.5 to 4.4 with 20, 4.1 with 50)
CELL_SECONDS = {"highways": 28, "arterials": 30, "main_roads": 12, "streets": 15, "roads": 15, "everything": 25}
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
         content="main_roads", min_road_width=0, at_once=AT_ONCE):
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
    unit = metres_per_pixel(south, north, zoom)
    error, drawn = stretch(south, north), None
    if error > STRAIGHTEN:
        try:
            on, left, top, side_m, better = local.fit(south, west, north, east)
            side = max(2, round(side_m/unit))
            frame = local.frame(on, left, top, side_m, side, zoom, PIECE)
        except ValueError as e:
            raise FeatureError(str(e)) from None
        unit, error = side_m/side, better
        drawn = {"lat": on.lat, "lon": on.lon, "k": on.k, "west": left, "north": top, "side_m": side_m}
    else:
        frame = frame_of(south, west, north, east, zoom)
    side, photo_side = frame["side"], frame["side"]*2**imagery_detail
    if side < 32:
        raise FeatureError("Area too small for this spacing.")
    if side > LARGEST or photo_side > LARGEST:
        # a source has one spacing per zoom, each the double of the next: name the first one that fits
        fits = metres_per_pixel(south, north, zoom - math.ceil(math.log2(photo_side/LARGEST)))
        raise FeatureError(f"{max(side, photo_side)} samples a side are too many (maximum {LARGEST}). "
                           f"Use a spacing of {math.ceil(fits)} m or more, a smaller area, or less image detail.")
    pieces = math.ceil(frame["width"]/PIECE)*math.ceil(frame["height"]/PIECE)
    boxes = cells(south, west, north, east, content)
    raw = (frame["width"]*frame["height"]*65536)*(PACKED["heights"]+PACKED["photo"]*4**imagery_detail)
    count = {"elevation": pieces, "imagery": pieces, "vectors": len(boxes)}
    download = sum(BYTES[k]*v*(4**imagery_detail if k == "imagery" else 1) for k, v in count.items())
    each = {**{k: v/min(at_once, USEFUL[k]) for k, v in SECONDS.items()},
            "vectors": CELL_SECONDS.get(content, 0)/min(at_once, USEFUL["vectors"])}
    took = {k: each[k]*v*(2**imagery_detail if k == "imagery" else 1) for k, v in count.items()}
    seconds = sum(took.values()) + side**2*6e-8
    free = shutil.disk_usage(ctx.home.path if ctx.home.path.exists() else ctx.home.path.anchor or ".").free
    return {"frame": frame, "zoom": zoom, "side": side, "spacing_m": round(unit, 3), "width_m": round(side*unit, 2),
            "pieces": pieces, "cells": len(boxes), "ask": len(boxes) > MOST_CELLS, "cells_seconds": round(took["vectors"]),
            "local": drawn, "download_bytes": int(download), "disk_bytes": int(raw),
            "free_bytes": free, "fits": free > raw*1.2 + 1e9, "seconds": round(seconds),
            "scale_error_percent": error, "suggestion": suggest(side*unit, unit, MEASURED.get(elevation, unit))}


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
    if not isinstance(data, dict) or data.get("version") not in READABLE:
        raise FeatureError(f"No region {ident!r}. List them with list_regions.", 404)
    return data


def arrays(ctx, data, mode="r"):
    """Heights (metres) and photo (RGB) of the whole tile frame, on disk."""
    frame, detail, at = data["frame"], data["request"]["imagery_detail"], folder(ctx, data["id"])
    if data["version"] > 1:
        size = frame["width"], frame["height"], PIECE
        return mosaic.Mosaic(at/"heights", *size), mosaic.Mosaic(at/"photo", *size, 256*2**detail, True)
    shape = (frame["height"]*256, frame["width"]*256)
    heights = np.memmap(at/"heights.f32", np.float32, mode, shape=shape)
    photo = np.memmap(at/"photo.rgb", np.uint8, mode, shape=(shape[0]*2**detail, shape[1]*2**detail, 3))
    return heights, photo


def put(target, x, y, values, unit=256, files=None):
    """One piece of what ``arrays`` gave."""
    if isinstance(target, mosaic.Mosaic):
        target.put(x, y, values, files)
    else:
        target[y*unit:y*unit+len(values), x*unit:x*unit+values.shape[1]] = values


def cropped(ctx, data):
    """The square the person chose, out of the tile frame. Views, still on disk."""
    heights, photo = arrays(ctx, data)
    f, k = data["frame"], 2**data["request"]["imagery_detail"]
    if data.get("local"):
        on = data["local"]
        where = (own_map(data), on["west"], on["north"], on["side_m"], f["side"], f)
        return local.Straight(heights, *where), local.Straight(photo, *where, k)
    if isinstance(heights, mosaic.Mosaic):
        return mosaic.Window(heights, f["y"], f["x"], f["side"]), mosaic.Window(photo, f["y"]*k, f["x"]*k, f["side"]*k)
    return (np.asarray(heights)[f["y"]:f["y"]+f["side"], f["x"]:f["x"]+f["side"]],
            np.asarray(photo)[f["y"]*k:(f["y"]+f["side"])*k, f["x"]*k:(f["x"]+f["side"])*k])


def own_map(data):
    """The map this region is drawn on, or None: Web Mercator."""
    on = data.get("local")
    return local.Local(on["lat"], on["lon"], on["k"]) if on else None


def extremes(field, tick=lambda: None):
    if isinstance(field, mosaic.Reads):
        return field.extremes(tick)
    low, high = math.inf, -math.inf
    for start in range(0, len(field), 512):
        strip = field[start:start+512]
        low, high = min(low, float(strip.min())), max(high, float(strip.max()))
        tick()
    return low, high


def summary(data):
    states = {k: {"done": sum(v == "done" for v in data[k].values()), "total": len(data[k]),
                  "failed": {n: data["errors"].get(f"{k}:{n}", "") for n, v in data[k].items() if v == "failed"}}
              for k in ("elevation", "imagery", "vectors")}
    from .build_cost import unity_memory
    result = data.get("result", {})
    return {"id": data["id"], "name": data["name"], "complete": data["complete"], "updated": data["updated"],
            "request": data["request"], "width_m": data["width_m"], "spacing_m": data["spacing_m"],
            "side": data["frame"]["side"], "progress": states, **result,
            **({"unity_memory": unity_memory(result["roads"])} if result.get("roads") else {})}


def listing(ctx):
    root = ctx.home.path/"regions"
    found = []
    for path in sorted(root.glob("*/region.json")) if root.is_dir() else []:
        data = read_json(path)
        if isinstance(data, dict) and data.get("version") in READABLE:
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
    # A region of before, drawn in Web Mercator, stays as it is beside the one with its own map.
    digest = hashlib.sha256(json.dumps(request | ({"map": "local"} if planned["local"] else {}), sort_keys=True).encode()
                            ).hexdigest()[:10]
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
            "local": planned["local"], "deep": [], "filled": [], "errors": {}, "credits": [], "created": time.time(), "updated": time.time()}
    at = folder(ctx, data["id"])
    at.mkdir(parents=True, exist_ok=True)
    write_json(at/"region.json", data)
    return data


def attempt(task, work, tries=TRIES):
    """``work()``, again after a pause when the network failed. The pauses grow, up to half a minute."""
    for left in range(tries-1, -1, -1):
        try:
            return work()
        except geography.TooMuch:
            raise
        except (OSError, geography.http.client.HTTPException, ValueError, KeyError):
            if not left:
                raise
            task.wait(min(30, 2*(tries-left)))


def imported(ctx, south, west, north, east, name="Region", spacing=20, elevation="terrarium", imagery="eox",
             imagery_detail=0, content="main_roads", min_road_width=0, vector_sources=("overture", "osm"), confirmed=False,
             at_once=AT_ONCE, tries=TRIES):
    """Bring the region, or what is missing of it. A piece that fails does not stop the others."""
    request = {"south": south, "west": west, "north": north, "east": east, "spacing": spacing, "elevation": elevation,
               "imagery": imagery, "imagery_detail": imagery_detail, "content": content}
    if min_road_width:
        request["min_road_width"] = min_road_width
    planned = plan(ctx, **request, at_once=at_once)
    if planned["ask"] and not confirmed:
        raise FeatureError(f"The roads of this area take up to {planned['cells']} requests to a public server, about "
                           f"{max(1, round(planned['cells_seconds']/60))} minutes. It may slow down or refuse so many. Ask again "
                           "with confirmed to go on, or choose fewer roads or a smaller area.", 409)
    task = ctx.task
    task.plan(*STAGES)
    data = start(ctx, name, request, planned)
    at = folder(ctx, data["id"])
    quiet = copy.copy(ctx)
    quiet.task = Quiet(task)

    many = len(data["elevation"]) > MANY_PIECES
    written = [0.0]

    def save(kind=None, key=None, state=None, error="", credits=()):
        if kind:
            data[kind][key] = state
            data["errors"].pop(f"{kind}:{key}", None)
            if error:
                data["errors"][f"{kind}:{key}"] = error[:300]
        data["credits"] = [*dict.fromkeys([*data["credits"], *(c for c in credits if c)])]
        data["updated"] = time.time()
        if kind and many and data["updated"]-written[0] < 1:
            return  # thousands of pieces: after a crash the ones of the last second come again
        written[0] = data["updated"]
        write_json(at/"region.json", data)

    def run(kind, bring):
        """Every piece of ``kind`` that is not done."""
        todo = [k for k, state in data[kind].items() if state != "done"]
        if not todo:
            task.skip(kind)
            return
        task.step(kind, len(data[kind]), len(data[kind])-len(todo))
        lost = ""
        together = min(at_once, CELLS_AT_ONCE if kind == "vectors" else MOST_AT_ONCE)

        def share():
            geography.SHARE.workers, geography.SHARE.reads = max(1, SOCKETS//together), min(24, READS//together)

        def one(key):
            task.check()
            try:
                return key, attempt(task, lambda: bring(key), tries), ""
            except geography.TooMuch:
                raise
            except geography.SOURCE_ERRORS as e:
                return key, (), str(getattr(e, "reason", "") or e or type(e).__name__)[:200]

        with ThreadPoolExecutor(together, initializer=share) as pool:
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
                for piece in waiting:  # the ones on their way still end: what arrived is kept
                    if piece.cancelled() or piece.exception():
                        continue
                    key, credits, error = piece.result()
                    if not error and data[kind][key] != "done":
                        save(kind, key, "done", "", credits)
                save()
                raise
        save()
        failed = sum(state == "failed" for state in data[kind].values())
        if failed:
            task.fail(f"{failed} of {len(data[kind])}: {lost}")

    with working(data["id"]):
        heights, photo = arrays(ctx, data, "r+")
        frame, detail = data["frame"], imagery_detail

        def tiles(key):
            x, y = map(int, key.split("_"))
            return x, y, min(PIECE, frame["width"]-x), min(PIECE, frame["height"]-y)

        def place(x, y, w, h):
            return frame["zoom"], (frame["left"]+x) % 2**frame["zoom"], frame["top"]+y, w, h  # past the 180th meridian the tiles go on

        def open_sea(where):
            """The heights of a piece with no land, from tiles that cover 64 times more each. None where there is land."""
            if not many or frame["zoom"]-COARSER < 5:
                return None
            field = geography.terrain_tiles(quiet, *where, limit=where[0]-COARSER)
            return field if field.max() < DEEP else None

        def relief(key):
            x, y, w, h = tiles(key)
            where = place(x, y, w, h)
            field = open_sea(where)
            filled = field is not None
            with GUARD:
                data["deep"] = [*(k for k in data.get("deep", []) if k != key), *([key] if filled else [])]
            try:
                if filled:
                    credits = [geography.ELEVATION["terrarium"]]
                    if elevation != "terrarium":  # only Terrarium has a sea floor
                        field = np.maximum(field, 0)
                else:
                    field, credits = geography._elevation(quiet, elevation, *where)
            except geography.TooMuch:
                raise
            except FeatureError:  # the source does not reach here: open sea, or past a border
                if elevation == "terrarium":
                    raise
                field, credits = geography._elevation(quiet, "terrarium", *where)
                field, filled = np.maximum(field, 0), True
            put(heights, x, y, field)
            with GUARD:
                data["joined"] = data["complete"] = False
                data["filled"] = [*(k for k in data["filled"] if k != key), *([key] if filled else [])]
            return credits

        def picture(key):
            x, y, w, h = tiles(key)
            where, files = (*place(x, y, w, h), detail), {}
            try:
                if key in deep and imagery == "eox":
                    pixels, credits = geography.eox_wide(quiet, *where, COARSER)
                else:
                    pixels, credits = geography._imagery(quiet, imagery, *where, files=files)
            except geography.TooMuch:
                raise
            except FeatureError:
                if imagery == "eox":
                    raise
                files.clear()
                pixels, credits = geography._imagery(quiet, "eox", *where, True, files)
            put(photo, x, y, np.asarray(pixels), 256*2**detail, files)
            return credits

        (at/"roads").mkdir(exist_ok=True)

        def vectors(key):
            if at_sea(data, key):
                (at/"roads"/(key.replace(",", "_")+".json.gz")).unlink(missing_ok=True)
                return []
            answer = vector_cell(quiet, tuple(map(float, key.split(","))), content, vector_sources, len(data["vectors"]))
            text = json.dumps(answer["elements"], separators=(",", ":"), ensure_ascii=False).encode()
            (at/"roads"/(key.replace(",", "_")+".json.gz")).write_bytes(gzip.compress(text, 5))
            data["complete"] = False
            return [answer.get("credit", "")]

        try:
            run("elevation", relief)
            deep = set(data.get("deep", []))
            run("imagery", picture)
            run("vectors", vectors)
        finally:
            if data["version"] == 1:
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
            if data["version"] == 1:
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


def at_sea(data, key):
    """Whether a cell of vectors lies whole over pieces of open sea."""
    if not data.get("deep"):
        return False
    south, west, north, east = map(float, key.split(","))
    frame, deep = data["frame"], set(data["deep"])
    x, y = local.pixels(np.array([north, south]), np.array([west, east]), frame["zoom"])
    x0, x1 = ((x/256-frame["left"])/PIECE).tolist()
    y0, y1 = ((y/256-frame["top"])/PIECE).tolist()
    keys = [f"{i*PIECE}_{j*PIECE}" for j in range(math.floor(y0), math.ceil(y1)) for i in range(math.floor(x0), math.ceil(x1))]
    return all(k in deep or k not in data["elevation"] for k in keys)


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
                except (OSError, ValueError, KeyError, FeatureError) as e:
                    failures.append(f"osm: {str(e)[:120]}")
        except (OSError, ValueError, KeyError, FeatureError) as e:
            failures.append(f"{source}: {str(e)[:160]}")
    raise ValueError(" ".join(failures) or "No source of vectors")


def join(heights, data, task, reach=128):
    """A piece another source had to fill does not start with a step: the difference at each border fades inside it.
    Only the pieces beside it that were not filled count, and those never change here: the order does not matter."""
    filled = set(data["filled"])
    frame = data["frame"]
    fade = np.linspace(1, 0, reach, dtype=np.float32)

    def one(key):
        x, y = map(int, key.split("_"))
        w, h = min(PIECE, frame["width"]-x)*256, min(PIECE, frame["height"]-y)*256
        piece = np.array(heights[y*256:y*256+h, x*256:x*256+w])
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
        put(heights, x, y, piece)

    with ThreadPoolExecutor(mosaic.WORKERS) as pool:
        waiting = [pool.submit(one, key) for key in sorted(filled)]
        try:
            for piece in as_completed(waiting):
                piece.result()
                task.tick()
        except BaseException:
            for later in waiting:
                later.cancel()
            raise


def metadata(data):
    frame, request = data["frame"], data["request"]
    origin = [frame["left"]*256+frame["x"], frame["top"]*256+frame["y"]]
    pinned = [frame["zoom"], *origin, frame["side"], frame["side"]]
    if data.get("local"):
        pinned.append(data["local"])
    return {**({"local": data["local"], "crs": own_map(data).text()} if data.get("local") else {"crs": "EPSG:3857"}),
            "requested_bbox_4326": [request[k] for k in ("south", "west", "north", "east")],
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
    roads = data["request"]["content"] != "none"
    found = elements(ctx, data) if roads else []
    if roads:
        task.step("city", len(found)+math.ceil(len(field)/512))
        low, high = extremes(field, task.tick)
    else:
        task.skip("city")
        low, high = extremes(field)
    result = {"min_m": round(low, 3), "max_m": round(high, 3), "roads": 0, "road_km": 0, "buildings": 0}
    path = folder(ctx, data["id"])/"city.json"
    if not roads:
        path.unlink(missing_ok=True)
    else:
        from .city import derive
        city = derive({"elements": found}, metadata(data), field, tick=task.tick, min_width=data["request"].get("min_road_width", 0))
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
    from .build_cost import unity_memory, unity_seconds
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
    pixels = grid.colour_side((data["frame"]["side"]*2**data["request"]["imagery_detail"]-1)//tiles+1
                              if data["request"]["imagery_detail"] else (side-1)//tiles+1)*tiles
    needed = side**2*PACKED["heights"] + pixels**2*.5 + 3e7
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

            grid.write_tiles(archive, manifest, field, photo, tiles, tile_resolution, written=written, sea=DEEP, photo=True)
            if land:
                quiet = copy.copy(ctx)
                quiet.task = Quiet(task)
                task.step("land")
                size = (landcover.tile_side(data["width_m"]/tiles, tiles)-1)*tiles+1
                try:
                    found = attempt(task, lambda: landcover.classes(quiet, meta["zoom"], *meta["pixel_origin"], field, photo, unit, size, on=data.get("local")))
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
            "unity_seconds": unity_seconds(tiles**2, manifest["unity"]["resolution"], data["result"]["roads"]),
            "unity_memory": unity_memory(data["result"]["roads"]) if data["result"]["roads"] else None, "city": city.is_file(), "land": classes, "suggestion": advice,
            "map_gaps": landcover.gaps(classes, (data["width_m"]/1000)**2, data["result"]["road_km"], data["request"]["content"] == "main_roads")
                        if classes and data["request"]["content"] in ("main_roads", "streets", "roads", "everything")
                        and not data["request"].get("min_road_width") else {}}
