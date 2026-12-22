"""Trees seen in a high-resolution aerial photo, for the many streets and gardens whose trees nobody mapped.

``find`` looks for round patches that are green, darker than a lit lawn and uneven like foliage, from the widest crown
to the narrowest. It is an estimate: tall shrubs count as trees, bare or red crowns are missed, and the height comes
from the crown width. Only numpy, Pillow and Shapely.
"""
import math

import numpy as np
import shapely as sh

STEP = .5            # metres per cell of the working image
COARSEST = 1.0       # a photo with larger pixels does not show single crowns
CROWNS = (6, 4.5, 3.2, 2.2)   # crown radii tried, metres
LIMIT = 4000         # each one becomes an object in the engine
PASSABLE = ("footway", "path", "steps", "pedestrian", "track", "cycleway", "bridleway")


def box_mean(values, k):
    """Mean over a square of ``2k+1`` cells, edges repeated."""
    size = 2*k+1
    total = np.pad(values.astype(np.float64), ((k+1, k), (k+1, k)), mode="edge").cumsum(0).cumsum(1)
    return ((total[size:, size:]-total[:-size, size:]-total[size:, :-size]+total[:-size, :-size])/size**2).astype(np.float32)


def find(photo, width, depth, footprints, roads):
    """``[(x, z, radius)]`` in metres, widest first. ``photo`` is an RGB image of the whole ``width`` x ``depth`` frame;
    ``footprints`` are polygons where nothing grows; ``roads`` are ``(line, half width)`` of paved streets, whose
    asphalt says what grey looks like in this photo."""
    from PIL import Image, ImageDraw
    if max(width/photo.width, depth/photo.height) > COARSEST:
        return []
    cols, rows = round(width/STEP), round(depth/STEP)
    small = photo.convert("RGB").resize((cols, rows), Image.BOX if photo.width > cols else Image.BILINEAR)
    pixels = np.asarray(small).astype(np.float32)
    total = pixels.sum(2)+1
    green, light = (2*pixels[..., 1]-pixels[..., 0]-pixels[..., 2])/total, total/3

    mask = Image.new("L", (cols, rows))
    draw = ImageDraw.Draw(mask)
    for shape in footprints:
        for part in sh.get_parts(shape):
            if part.geom_type == "Polygon":
                draw.polygon([(x/STEP, z/STEP) for x, z in part.exterior.coords], fill=1, outline=1)
                for hole in part.interiors:
                    draw.polygon([(x/STEP, z/STEP) for x, z in hole.coords], fill=0, outline=1)
    built = np.asarray(mask) > 0

    grey = []
    for line, _ in roads:
        for d in np.arange(0, line.length, 5):
            p = line.interpolate(d)
            col, row = int(p.x/STEP), int(p.y/STEP)
            if 0 <= col < cols and 0 <= row < rows:
                grey.append(green[row, col])
    if len(grey) >= 50:   # haze and camera balance shift every colour alike
        green = green-float(np.median(grey))

    average = box_mean(light, 3)
    uneven = np.sqrt(np.maximum(box_mean(light*light, 3)-average**2, 0))
    leafy = (green > .035) & (light < 120) & (uneven > 4) & ~built
    taken = np.zeros_like(built)
    result = []
    for radius in CROWNS:
        share = box_mean(leafy & ~taken, max(1, round(radius*.8/STEP)))
        ys, xs = np.nonzero(share > .74)
        reach = int(radius/STEP)
        yy, xx = np.mgrid[-reach:reach+1, -reach:reach+1]
        disc = yy*yy+xx*xx <= reach*reach
        for i in np.argsort(-share[ys, xs], kind="stable"):
            y, x = int(ys[i]), int(xs[i])
            if taken[y, x] or y < reach or x < reach or y >= rows-reach or x >= cols-reach:
                continue
            around = taken[y-reach:y+reach+1, x-reach:x+reach+1]
            if (around & disc).sum() > .2*disc.sum():
                continue
            around |= disc
            result.append(((x+.5)*STEP, (y+.5)*STEP, radius))
    return result


def plant(photo, width, depth, footprints, roads, water, trees, elevation):
    """Tree instances for ``vegetation`` and whether ``LIMIT`` cut them. A crown over a street gets its trunk at the
    kerb; one that has no free ground there, lies in water or on a mapped tree is dropped."""
    streets = []
    for item in roads:
        if item["bridge"] or item["tunnel"] or item["class"] in PASSABLE:
            continue
        xyz = item["xyz"]
        streets.append((sh.LineString(list(zip(xyz[::3], xyz[2::3]))), item["width"]/2))
    found = find(photo, width, depth, footprints, streets)
    wet = [sh.make_valid(sh.Polygon(list(zip(r["xz"][::2], r["xz"][1::2])))) for w in water if "rings" in w
           for r in w["rings"] if not r["hole"]]
    lanes, houses, ponds = (sh.STRtree(v) for v in ([line for line, _ in streets], footprints, wet))
    widest = max((half for _, half in streets), default=0)+1
    mapped = sh.STRtree([sh.Point(t["x"], t["z"]) for t in trees])

    def street(point):
        """The street whose pavement holds the point, or None."""
        for i in sorted(lanes.query(point, predicate="dwithin", distance=widest)):
            line, half = streets[int(i)]
            if line.distance(point) < half+.7:
                return line, half
        return None

    result = []
    for x, z, radius in found:
        point = sh.Point(x, z)
        if mapped.query(point, predicate="dwithin", distance=radius+2).size:   # maps are a few metres off
            continue
        if hit := street(point):
            line, half = hit
            near = line.interpolate(line.project(point))
            away = math.hypot(x-near.x, z-near.y)
            if away < .3 or half+1-away > radius:   # the middle of the street: not a crown of its verge
                continue
            grow = (half+1)/away
            point = sh.Point(near.x+(x-near.x)*grow, near.y+(z-near.y)*grow)
            if street(point):
                continue
        if not (0 <= point.x <= width and 0 <= point.y <= depth):
            continue
        if houses.query(point, predicate="dwithin", distance=.5).size or ponds.query(point, predicate="intersects").size:
            continue
        if len(result) == LIMIT:
            return result, True
        px, pz = round(point.x, 3), round(point.y, 3)
        result.append(dict(id=f"photo:{int(x/STEP)}:{int(z/STEP)}", x=px, z=pz, y=elevation(px, pz),
                           height=round(2+2*radius, 2), crown_m=2*radius, species="unknown", leaf="unknown"))
    return result, False
