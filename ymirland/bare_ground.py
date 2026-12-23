"""Takes buildings out of heights that were measured from above.

SRTM and its relatives saw the roofs, so a block of towers is a hill in them. Real hills must stay, so a bump goes only
when a disc of ``RADIUS`` metres does not fit into it and there are tall buildings around, and only in heights known to
hold buildings: national models of the bare ground are never touched. The numbers were chosen against official spot
heights (knowledge/changes/2026-12-23/bare-ground)."""
import math
from io import BytesIO
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image, ImageDraw

RADIUS = 120  # metres of the disc: wider than a city block, narrower than most hills
REACH = 150  # metres around tall buildings where a bump is suspect (sigma of the blur)
TALL = 18  # metres: lower buildings hardly show in 30 m samples
SHARE = .01  # share of ground under tall buildings, after the blur, from which the whole bump goes
SMOOTH = 15  # metres of blur over the change, so it leaves no edges
CELL = 10  # metres of the grid where the work is done; the measurements are about 30 m apart
SURFACE = ("srtm", "eudem", "gmted", "arcticdem")  # Terrarium's sources that hold buildings


def _header(request, timeout):
    """Opener for ``geography.fetch``: the answer is the tile's list of surveys, not its picture."""
    with urlopen(Request(request.full_url, method="HEAD", headers=dict(request.header_items())), timeout=timeout) as answer:
        return BytesIO((answer.headers.get("x-amz-meta-x-imagery-sources") or "").encode())


def holds_buildings(ctx, elevation, zoom, left, top, width, height):
    """True only when every tile of the block is known to come from a survey that saw the roofs."""
    from . import geography
    if elevation == "copernicus":
        return True
    if elevation != "terrarium":
        return False
    shift = max(zoom - geography.ELEVATION_ZOOM["terrarium"], 0)
    tiles = sorted({(x >> shift, y >> shift) for x in range(left, left+width) for y in range(top, top+height)})

    def surveys(tile):
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{zoom-shift}/{tile[0]}/{tile[1]}.png#sources"
        return geography.fetch(ctx, url, open_url=_header).decode("utf8", "replace")

    # The first survey of the list is the finest one, drawn over the others.
    return all(names.startswith(SURFACE) for names in geography.parallel(surveys, tiles))


def tall_buildings(data, meta, shape):
    """Share of each pixel of a ``shape`` grid over the area under buildings of TALL metres or more."""
    from .city import building
    from .geography import tilexy
    rows, cols = shape
    side = 4  # samples per pixel along each axis
    picture = Image.new("L", (cols*side, rows*side))
    draw = ImageDraw.Draw(picture)
    ox, oy = meta["pixel_origin"]
    scale = meta["width"]/cols, meta["height"]/rows
    for element in data["elements"]:
        try:
            tags = element.get("tags") or {}
            if "no" == tags.get("building", "no") and "no" == tags.get("building:part", "no"):
                continue
            if building(tags)["height"] < TALL:
                continue
            rings = [element["geometry"]] if element["type"] == "way" else [
                m["geometry"] for m in element["members"] if m["type"] == "way" and m.get("role") != "inner"]
            for ring in rings:
                points = [tilexy(float(p["lat"]), float(p["lon"]), meta["zoom"]) for p in ring]
                if len(points) > 2:
                    draw.polygon([((x*256-ox)/scale[0]*side, (y*256-oy)/scale[1]*side) for x, y in points], fill=255)
        except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
            continue  # city.derive counts malformed features
    return np.asarray(picture, np.float32).reshape(rows, side, cols, side).mean((1, 3)) / 255


def _disc(heights, radius, pick):
    """Lowest or highest height within ``radius`` cells."""
    reach = int(radius)
    rows, cols = heights.shape
    out = heights
    for row in range(-reach, reach+1):
        half = int(math.sqrt(radius*radius - row*row))
        near = np.pad(heights, ((reach, reach), (half, half)), mode="edge")[reach+row:reach+row+rows]
        # Doubling windows: the pick over 2^k columns comes from two picks over 2^(k-1).
        size = 1
        while size*2 <= 2*half + 1:
            near = pick(near[:, :-size], near[:, size:])
            size *= 2
        out = pick(out, pick(near[:, :cols], near[:, -cols:]))
    return out


def _blur(values, radius):
    reach = int(3*radius) + 1
    weights = np.exp(-np.arange(-reach, reach+1)**2 / (2*radius*radius))
    weights /= weights.sum()
    for _ in range(2):
        padded = np.pad(values, ((reach, reach), (0, 0)), mode="edge")
        total = np.zeros(values.shape, np.float64)
        for k, weight in enumerate(weights):
            total += weight*padded[k:k+len(values)]
        values = total.T
    return values


def _resize(values, shape):
    return np.asarray(Image.fromarray(values.astype(np.float32)).resize(shape[::-1], Image.Resampling.BILINEAR))


def lowering(heights, tall, cell):
    """Metres to take off each cell of ``heights``, never negative. ``tall``: from ``tall_buildings``."""
    near = np.clip(_blur(tall, REACH/cell) / SHARE, 0, 1)
    if near.max() < .05:
        return np.zeros_like(heights)
    ground = _disc(_disc(heights, RADIUS/cell, np.minimum), RADIUS/cell, np.maximum)
    return _blur((heights-ground)*near, SMOOTH/cell).clip(0)


def clean(field, data, meta, unit):
    """``(field without buildings, report)``; the report is None when nothing changed. ``unit``: metres per pixel."""
    if unit > RADIUS/3:  # too coarse to tell a block from a hill
        return field, None
    shape = tuple(max(round(n*unit/max(CELL, unit)), 2) for n in field.shape)
    cell = field.shape[1]*unit/shape[1]
    down = lowering(_resize(field, shape).astype(np.float64), tall_buildings(data, meta, shape), cell)
    if down.max() < .5:
        return field, None
    report = {"lowered_max_m": round(float(down.max()), 1), "lowered_share": round(float((down > 1).mean()), 3)}
    return (field - _resize(down, field.shape)).astype(field.dtype), report
