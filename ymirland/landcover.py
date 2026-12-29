"""What covers the ground: water, sand, soil, rock, snow, grass, shrubs, trees, crops, buildings and wetland.

The classes come from ESA WorldCover 2021 (the whole world, 10 m, no key), read as ranges of its Cloud Optimized
GeoTIFFs. It has one class for everything bare; the slope, the sea beside it and the colour of the photo tell rock, sand
and soil apart. The photo never decides more than that: by colour alone a shadow is water and a roof is rock.
"""
from __future__ import annotations

import math
import struct
import zlib

import numpy as np

from . import region_cache
from .copernicus import _ifds, read_range
from .features import FeatureError

BUCKET = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map"
CREDIT = ("© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover "
          "consortium. CC BY 4.0 https://esa-worldcover.org")
KEEP = 365*86400
HEADER = 400_000  # the directories of a file: 1296 blocks and six smaller copies
CELL = 3  # degrees along a side of one file
MEASURED = 10  # metres
MOST = 8193  # samples along a side of one map
LOOK = 768  # the same, only to measure how much is land
RADIUS = 6378.137  # km: the sphere of the web map, so areas agree with the sides on the page

# Id, name, Portuguese name, colour in the pictures of the map, id in WorldCover.
CLASSES = (
    (1, "water", "Água", "#2f6fb5", (80,)),
    (2, "sand", "Areia", "#e8d79a", ()),
    (3, "soil", "Solo", "#9a7350", (60,)),
    (4, "rock", "Rocha", "#7d7f86", ()),
    (5, "snow", "Neve", "#f4f7fb", (70,)),
    (6, "grass", "Grama", "#8fc058", (30, 100)),
    (7, "shrub", "Arbusto", "#b9a23c", (20,)),
    (8, "tree", "Árvore", "#2c6e35", (10, 95)),
    (9, "crop", "Plantação", "#e59be0", (40,)),
    (10, "built", "Construído", "#d0463b", (50,)),
    (11, "wetland", "Área alagada", "#3aa6a0", (90,)),
)
ID = {name: ident for ident, name, *_ in CLASSES}
COLOURS = np.zeros((256, 3), np.uint8)
TRANSLATE = np.zeros(256, np.uint8)
for _ident, _, _, _colour, _codes in CLASSES:
    COLOURS[_ident] = list(bytes.fromhex(_colour[1:]))
    TRANSLATE[list(_codes)] = _ident


def file_url(south, west):
    ns, ew = "N" if south >= 0 else "S", "E" if west >= 0 else "W"
    return f"{BUCKET}/ESA_WorldCover_10m_2021_v200_{ns}{abs(south):02d}{ew}{abs(west):03d}_Map.tif"


class File:
    """One file of 3 by 3 degrees: its levels, finest first."""

    def __init__(self, head):
        ifds = _ifds(head)
        self.degrees = ifds[0][33550][0]*ifds[0][256][0]
        self.levels = []
        for tags in ifds:
            if (tags.get(259, (1,))[0] != 8 or tags.get(317, (1,))[0] != 1 or tags.get(258, (0,))[0] != 8
                    or tags.get(277, (1,))[0] != 1 or 322 not in tags):
                raise ValueError("Unexpected WorldCover layout")
            self.levels.append({"width": tags[256][0], "height": tags[257][0], "block": (tags[322][0], tags[323][0]),
                                "offsets": tags[324], "sizes": tags[325]})

    def level(self, spacing):
        """The coarsest level still as fine as ``spacing`` degrees."""
        return max((k for k in self.levels if self.degrees/k["height"] <= spacing*1.05), default=self.levels[0],
                   key=lambda k: self.degrees/k["height"])


def cover(ctx, lats, lons, read=None):
    """WorldCover codes at the product of the latitudes and longitudes (0 where it has none: open sea)."""
    from .geography import parallel
    read = read or read_range
    lats, lons = np.asarray(lats, np.float64), np.asarray(lons, np.float64)
    spacing = abs(lats[0]-lats[-1])/max(lats.size-1, 1) or 1e-4
    out = np.zeros((lats.size, lons.size), np.uint8)
    south = (np.floor(lats/CELL)*CELL).astype(int)
    west = (np.floor(lons/CELL)*CELL).astype(int)
    cells = [(int(a), int(o)) for a in np.unique(south) for o in np.unique(west)]
    if len(cells) > 600:
        raise FeatureError("Area too large for the land classes.")

    def fetch(url, offset, length, missing=False):
        def load():
            data = read(url, offset, length)
            if data is None:
                if missing:
                    return b""  # remembered: only sea in this file
                raise ValueError("The WorldCover file disappeared")
            if len(data) != length and not missing:
                raise ValueError("Incomplete WorldCover download")
            return data
        return region_cache.cached(ctx, f"worldcover:{url}#{offset}+{length}", load, KEEP)

    def one(cell):
        url = file_url(*cell)
        head = fetch(url, 0, HEADER, True)
        if not head:
            return
        try:
            file = File(head)
        except (ValueError, KeyError, struct.error):
            region_cache.entry(ctx, f"worldcover:{url}#0+{HEADER}").unlink(missing_ok=True)
            raise ValueError("Damaged WorldCover file") from None
        level = file.level(spacing)
        width, height = level["block"]
        across = math.ceil(level["width"]/width)
        r, c = np.flatnonzero(south == cell[0]), np.flatnonzero(west == cell[1])
        rows = ((cell[0]+CELL-lats[r])/CELL*level["height"]).astype(int).clip(0, level["height"]-1)
        cols = ((lons[c]-cell[1])/CELL*level["width"]).astype(int).clip(0, level["width"]-1)

        def block(at):
            by, bx = at
            offset, size = level["offsets"][by*across+bx], level["sizes"][by*across+bx]
            if not size:  # a block left out of the file has no data
                return
            try:
                pixels = np.frombuffer(zlib.decompress(fetch(url, offset, size)), np.uint8).reshape(height, width)
            except (ValueError, zlib.error):
                region_cache.entry(ctx, f"worldcover:{url}#{offset}+{size}").unlink(missing_ok=True)
                raise ValueError("Damaged WorldCover block") from None
            mine, its = rows//height == by, cols//width == bx
            out[np.ix_(r[mine], c[its])] = pixels[np.ix_(rows[mine] % height, cols[its] % width)]
        parallel(block, [(int(a), int(b)) for a in np.unique(rows//height) for b in np.unique(cols//width)])
    if len(cells) > 1:  # the heads together: a country has dozens of files, most of them only sea
        def head(cell):
            ctx.task.check()
            fetch(file_url(*cell), 0, HEADER, True)
        parallel(head, cells)
    for cell in cells:
        one(cell)
        ctx.task.check()
    return out


def land_area(ctx, south, west, north, east, read=None):
    """How much of a box is land, without importing it: the coarse copies of WorldCover are enough. Lakes and rivers
    count as water, as the sea does."""
    if not (-90 <= south < north <= 90 and -180 <= west < east <= 180):
        raise FeatureError("Invalid bounds. Split areas crossing the antimeridian.")
    if south < -60 or north > 84:
        raise FeatureError("The land classes go from 60° south to 84° north.")
    high = math.radians(north-south)*RADIUS
    wide = math.radians(east-west)*RADIUS*math.cos(math.radians((south+north)/2))
    rows, cols = (max(16, min(LOOK, math.ceil(k*1000/MEASURED))) for k in (high, wide))
    lats = north-(np.arange(rows)+.5)*(north-south)/rows
    lons = west+(np.arange(cols)+.5)*(east-west)/cols
    codes = cover(ctx, lats, lons, read)
    weight = np.cos(np.radians(lats))  # a row near the pole is a thinner strip of ground
    part = float(((codes != 0) & (codes != 80)).mean(axis=1) @ weight/weight.sum())
    area = RADIUS**2*math.radians(east-west)*(math.sin(math.radians(north))-math.sin(math.radians(south)))
    return {"area_km2": round(area, 3), "land_km2": round(area*part, 3), "land_percent": round(100*part, 1), "credit": CREDIT}


def around(mask, reach):
    """How many cells of ``mask`` are true within a square of ``reach`` cells."""
    n, m = mask.shape
    total = np.zeros((n+1, m+1), np.int32)
    total[1:, 1:] = mask.cumsum(0, dtype=np.int32).cumsum(1, dtype=np.int32)
    y0, y1 = np.clip(np.arange(n)-reach, 0, n), np.clip(np.arange(n)+reach+1, 0, n)
    x0, x1 = np.clip(np.arange(m)-reach, 0, m), np.clip(np.arange(m)+reach+1, 0, m)
    return total[y1][:, x1]-total[y0][:, x1]-total[y1][:, x0]+total[y0][:, x0]


def refine(codes, heights, spacing, photo=None):
    """Classes of this module from the codes of WorldCover. ``heights`` and ``photo`` (RGB, uint8) are on the same grid."""
    land = TRANSLATE[codes]
    land[(codes == 0) & (heights < 2)] = ID["water"]
    dy, dx = np.gradient(heights.astype(np.float32), spacing)
    slope = np.degrees(np.arctan(np.hypot(dx, dy)))
    bare = (codes == 60) | (codes == 0) & (land == 0)
    land[bare] = ID["soil"]
    if photo is not None:
        colour = photo.astype(np.float32)/255
        light = colour.mean(axis=2)
        warm = (colour[..., 0]-colour[..., 2])/np.maximum(light, .1)
        land[bare & (warm < .12)] = ID["rock"]
        land[bare & (light > .5) & (warm >= .12) & (slope < 25)] = ID["sand"]
    # Bare ground among buildings is a yard or a car park.
    reach = max(1, round(40/spacing))
    land[bare & (slope < 15) & (around(land == ID["built"], reach) > (2*reach+1)**2*.3)] = ID["built"]
    shore = around(land == ID["water"], max(1, round(120/spacing))) > 0
    land[bare & shore & (slope < 10) & (heights < 15)] = ID["sand"]
    land[bare & (slope > 32)] = ID["rock"]
    # Grass and trees do hold on a steep place, but not on a wall.
    land[np.isin(land, [ID["grass"], ID["shrub"], ID["crop"]]) & (slope > 45)] = ID["rock"]
    land[(land == ID["tree"]) & (slope > 55)] = ID["rock"]
    return land


def mercator(zoom, x, y, side, size):
    """Latitudes and longitudes of ``size`` samples along each side of a square of map pixels."""
    whole = 256*2**zoom
    at = np.linspace(0, side-1, size)+.5
    lats = np.degrees(np.arctan(np.sinh(np.pi*(1-2*(y+at)/whole))))
    return lats, (x+at)/whole*360-180


def sample(grid, size):
    """The nearest values of a square grid, ``size`` a side, corners on corners. A strip at a time: it may be on disk."""
    at = np.linspace(0, len(grid)-1, size).round().astype(int)
    if hasattr(grid, "pick"):
        return grid.pick(at, at)
    return np.stack([np.asarray(grid[k])[at] for k in at])


def drawn_cover(ctx, on, size, read=None):
    """``cover`` on the square of a region that has a map of its own (``local.py``): read along the parallels, then the
    nearest code of every sample."""
    from .local import Local
    drawn = Local(on["lat"], on["lon"], on["k"])
    at = (np.arange(size)+.5)*(on["side_m"]/size)
    edge = np.concatenate([at, at, np.full(size, 0.), np.full(size, on["side_m"])])
    down = np.concatenate([np.full(size, 0.), np.full(size, on["side_m"]), at, at])
    lat, lon = drawn.inverse(on["west"]+edge, on["north"]-down)
    top, bottom, left, right = lat.max(), lat.min(), lon.min(), lon.max()
    pad = on["side_m"]/size/111320
    lats = np.arange(top+pad, bottom-2*pad, -pad)
    step = pad/max(.1, math.cos(math.radians(on["lat"])))
    lons = np.arange(left-step, right+2*step, step)
    codes = cover(ctx, lats, (lons+180) % 360-180, read)
    out = np.empty((size, size), np.uint8)
    for start in range(0, size, 256):
        lat, lon = drawn.inverse(on["west"]+at, (on["north"]-at[start:start+256])[:, None])
        out[start:start+256] = codes[((lats[0]-lat)/pad).round().astype(int).clip(0, len(lats)-1),
                                     ((lon-lons[0])/step).round().astype(int).clip(0, len(lons)-1)]
    return out


def classes(ctx, zoom, x, y, field, photo, spacing, size, read=None, on=None):
    """The map of a square of map pixels: ``size`` samples a side over ``field`` (metres, ``spacing`` apart).
    ``on``: the map of its own that a very tall region is drawn on."""
    if not 2 <= size <= MOST:
        raise FeatureError(f"The land classes have from 2 to {MOST} samples a side.")
    codes = drawn_cover(ctx, on, size, read) if on else cover(ctx, *mercator(zoom, x, y, len(field), size), read)
    return refine(codes, sample(field, size), spacing*(len(field)-1)/(size-1), None if photo is None else sample(photo, size))


def side_for(metres, most):
    """Samples of a map ``metres`` wide: about as fine as the source."""
    return max(2, min(most, MOST, math.ceil(metres/MEASURED)+1))


def cleaned(land, reach):
    """Each cell takes the most common class around it: specks go, borders get smooth."""
    if not reach:
        return land
    best, out = np.zeros(land.shape, np.int32), land.copy()
    for ident in np.unique(land):
        count = around(land == ident, reach)
        more = count > best
        out[more], best[more] = ident, count[more]
    return out


def node(settings, picture_, mask, amount):
    """The nodes over a picture of the map: ``landYL`` corrects it, ``landMaskYL`` picks one class as a mask."""
    land = cleaned(from_picture(np.rint(np.clip(picture_, 0, 1)*255)), round(amount/20) if "to" in settings else 0)
    if "to" not in settings:
        chosen = (land == ID[settings["class"]]).astype(np.float32)
        reach = round(amount/100*len(land)*.02)
        return np.clip(around(chosen > 0, reach)/(2*reach+1)**2, 0, 1).astype(np.float32) if reach else chosen
    if settings["to"] != "keep":
        change = np.ones(land.shape, bool) if settings["from"] == "any" else land == ID[settings["from"]]
        land[change if mask is None else change & (mask >= .5)] = ID[settings["to"]]
    return (picture(land)/np.float32(255)).astype(np.float32)


def shares(land):
    """Percent of the area of each class that is there, most common first."""
    count = np.bincount(land.ravel(), minlength=256)
    found = {name: round(100*int(count[ident])/land.size, 2) for ident, name, *_ in CLASSES if count[ident]}
    return dict(sorted(found.items(), key=lambda pair: -pair[1]))


def gaps(percent, area_km2, road_km=None, main_only=False, trees=None):
    """What the map source seems to miss, measured against the ground: ``few_roads`` (km of road for each built km2) and
    ``few_trees`` (mapped trees for each km2 of forest). Places with good maps have 32 to 100 km with every street and
    8 to 13 km with the main roads."""
    found = {}
    built, forest = (percent.get(k, 0)*area_km2/100 for k in ("built", "tree"))
    if road_km is not None and built >= .3 and road_km/built < (2.5 if main_only else 8):
        found["few_roads"] = {"road_km": round(road_km, 1), "built_km2": round(built, 2)}
    if trees is not None and forest >= .1 and trees/forest < 200:
        found["few_trees"] = {"trees": trees, "forest_km2": round(forest, 2)}
    return found


def picture(land):
    return COLOURS[land]


def from_picture(pixels):
    """The class whose colour is closest, of every pixel. The way back from a picture of the map."""
    known = np.array([COLOURS[c[0]] for c in CLASSES], np.float32)
    flat = np.asarray(pixels, np.float32).reshape(-1, 3)
    out = np.empty(len(flat), np.uint8)
    idents = np.array([c[0] for c in CLASSES], np.uint8)
    for start in range(0, len(flat), 1 << 18):
        part = flat[start:start+(1 << 18)]
        out[start:start+len(part)] = idents[((part[:, None]-known[None])**2).sum(axis=2).argmin(axis=1)]
    return out.reshape(np.asarray(pixels).shape[:2])


def legend(resolution, source="ESA WorldCover 2021 v200", credit=CREDIT):
    return {"version": 1, "resolution": resolution, "rowOrder": "north-to-south", "source": source, "credit": credit,
            "classes": [{"id": i, "name": name, "namePt": pt, "color": colour} for i, name, pt, colour, _ in CLASSES]}


def tile_side(tile_m, count):
    """Samples of the class map along one tile: about 10 m apart, and shared with the next tile at the border."""
    wanted = tile_m/MEASURED
    return max(q for q in (32, 64, 128, 256, 512, 1024) if q == 32 or q <= wanted*1.42 and q*count < MOST)+1


def write_tiles(archive, land, count):
    """``unity/tiles/<col>_<row>.land.png``: one byte a sample, the id of its class. And ``unity/land.json``."""
    import io
    import json

    from PIL import Image
    quads = (len(land)-1)//count
    for row in range(count):
        for col in range(count):
            piece = land[row*quads:(row+1)*quads+1, col*quads:(col+1)*quads+1]
            stream = io.BytesIO()
            Image.fromarray(piece).save(stream, format="PNG")
            archive.writestr(f"unity/tiles/{col}_{row}.land.png", stream.getvalue())
    stream = io.BytesIO()
    Image.fromarray(picture(sample(land, min(len(land), 2049)))).save(stream, format="PNG")
    archive.writestr("unity/land.png", stream.getvalue())
    archive.writestr("unity/land.json", json.dumps(legend(quads+1) | {"percent": shares(land)}, indent=2, ensure_ascii=False))
