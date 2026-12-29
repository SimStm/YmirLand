"""Normalize Overpass geometry into a local, metre-based scene for engine adapters."""
import math
import re
import random

import numpy as np
import shapely as sh
from shapely.errors import GEOSException

from .geography import tilexy
from .mosaic import Reads


def length(value, default=0):
    match = re.fullmatch(r"""(\d+(?:[.,]\d+)?)\s*(m|ft|feet|')?""", str(value).strip().lower())
    if not match:
        return default
    result = float(match[1].replace(",", ".")) * (.3048 if match[2] in ("ft","feet","'") else 1)
    return round(result,3) if 0 < result <= 2000 else default


def parts(geom, kind):
    if geom.is_empty:
        return
    if geom.geom_type == kind:
        yield geom
    elif hasattr(geom, "geoms"):
        for child in geom.geoms:
            yield from parts(child, kind)


def ring_data(poly):
    return [{"hole":i>0,"xz":[round(c,3) for p in list(ring.coords)[:-1] for c in p]}
            for i,ring in enumerate([poly.exterior,*poly.interiors])]


FOOTPRINT_USES = ("yes", "residential", "house", "detached", "semidetached_house", "terrace", "bungalow")


def footprint_levels(area, use):
    """Floors guessed from the footprint for untagged generic buildings: under 150 m² one, under 400 two, under
    1,200 three, otherwise four. Houses stop at two. Imagery footprints (Overture) rarely carry heights."""
    levels = 1 if area < 150 else 2 if area < 400 else 3 if area < 1200 else 4
    return min(levels, 2) if use in ("house", "detached", "semidetached_house", "terrace", "bungalow") else levels


def building(tags, area=0):
    use = tags.get("building:use") or tags.get("building:part") or tags.get("building","yes")
    levels = int(length(tags.get("building:levels")))
    roof = length(tags.get("roof:height"))
    bottom = length(tags.get("min_height"),3*length(tags.get("building:min_level")))
    height = length(tags.get("height"))
    source = "height" if height else "levels" if levels else "estimate"
    if not height and not levels and area > 0 and use in FOOTPRINT_USES:
        height, source = 3*footprint_levels(area, use)+roof, "footprint"
    if not height:
        height = (3*levels if levels else {"house":6,"garage":3,"industrial":8,"apartments":12}.get(use,9))+roof
    return dict(use=use,levels=levels,min_height=bottom,height=max(height,bottom+1),height_source=source,
                roof_shape=tags.get("roof:shape","flat"),roof_source="tag" if tags.get("roof:shape") else "none",roof_height=roof,
                facade_color=tags.get("building:colour",""),material=tags.get("building:material",""),
                roof_color=tags.get("roof:colour",""),roof_material=tags.get("roof:material",""))


PITCHED = ("gabled", "hipped", "skillion")


def roof_frame(poly, shape):
    """Four corners (x, z) for a pitched roof module: the minimum rotated rectangle of a single-ring footprint that
    fills at least 85% of it, with sides of 3 m or more. None keeps the flat roof."""
    if shape not in PITCHED or poly.interiors:
        return None
    box = poly.minimum_rotated_rectangle
    if box.geom_type != "Polygon" or poly.area < .85*box.area:
        return None
    corners = list(box.exterior.coords)[:4]
    sides = [math.dist(corners[i], corners[(i+1) % 4]) for i in range(4)]
    if min(sides) < 3:
        return None
    return [round(c, 3) for xy in corners for c in xy]


HIP = .3375  # hip run of the kit's hipped roof module, as a share of its scaled length (inset 4.05 m of 12 m)


def valleys(pieces, shape):
    """Run each wing's roof into the main piece it joins, so the two roofs meet in valleys instead of a notch.

    A wing is a piece whose whole side lies on a longer side of a neighbour (the main piece) whose ridge runs along
    that side. All pieces share one rise. A gabled wing reaches the main ridge. A hipped wing (its hip grows with its
    length) either crosses the main piece, so its hip end sinks under the far slope, or, when short, stops where its
    ridge meets the main ridge. The wing must stay longer than it is wide, so its ridge keeps pointing at the main."""
    if shape not in ("gabled", "hipped"):
        return pieces
    out = [list(q) for q in pieces]
    for i, (l, b, r, t) in enumerate(pieces):
        for ml, mb, mr, mt in pieces:
            if (ml, mb, mr, mt) == (l, b, r, t) or mt-mb < mr-ml:  # the main ridge must run along the joint
                continue
            if not (b >= mb-.01 and t <= mt+.01 and (t-b) < (mt-mb)-.6):
                continue
            if abs(l-mr) < 1e-6:
                side = 1    # wing on the right of the main piece: grow it to the left
            elif abs(r-ml) < 1e-6:
                side = -1   # wing on the left: grow it to the right
            else:
                continue
            half, length, span = (mr-ml)/2, r-l, t-b
            if shape == "gabled":
                grow = half
            elif HIP*(length+2*half) >= half:
                grow = 2*half
            else:
                grow = (half+HIP*length)/(1-HIP)
            if length+grow <= span:
                continue
            if side == 1:
                out[i][0] = l-grow
            else:
                out[i][2] = r+grow
    return out


def roof_frames(poly, shape, limit=4):
    """Rectangles for an orthogonal footprint (L, T, U...) in its own rotated axes, merged into at most ``limit``
    pieces with sides of 3 m or more, each as four (x, z) corners. Empty when the shape is not orthogonal (edges more
    than 8 degrees off its axes), has a courtyard or the pieces miss more than 8% of its area."""
    if shape not in PITCHED or poly.interiors:
        return []
    # Axes of the longest wall: the minimum rectangle of the hull can turn diagonal for T and U shapes.
    c = list(poly.exterior.coords)
    a0, a1 = max(zip(c, c[1:]), key=lambda e: math.dist(*e))
    angle = math.atan2(a1[1]-a0[1], a1[0]-a0[0])
    centre = poly.centroid
    local = sh.affinity.rotate(poly, -angle, origin=centre, use_radians=True).simplify(.25)
    if local.geom_type != "Polygon":
        return []
    pts = list(local.exterior.coords)
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        dx, dz = abs(x1-x0), abs(z1-z0)
        if min(dx, dz) > math.tan(math.radians(8))*max(dx, dz):
            return []

    def cluster(values):
        out = []
        for v in sorted(values):
            if not out or v-out[-1][-1] > .6:
                out.append([v])
            else:
                out[-1].append(v)
        return [sum(g)/len(g) for g in out]

    xs = cluster(p[0] for p in pts)
    pieces = []
    for left, right in zip(xs, xs[1:]):
        strip = local.intersection(sh.box(left, -1e9, right, 1e9))
        for part in parts(strip, "Polygon"):
            if part.area < .5:  # float slivers along the cut
                continue
            _, bottom, _, top = part.bounds
            if pieces and abs(pieces[-1][2]-left) < 1e-6 and abs(pieces[-1][1]-bottom) < .6 and abs(pieces[-1][3]-top) < .6:
                pieces[-1][2] = right  # same span as the previous strip: widen it
            else:
                pieces.append([left, bottom, right, top])
    if not pieces or len(pieces) > limit or any(min(r-l, t-b) < 3 for l, b, r, t in pieces):
        return []
    union = sh.union_all([sh.box(*q) for q in pieces])
    if abs(union.area-local.area) > .08*local.area:
        return []
    pieces = valleys(pieces, shape)
    frames = []
    for q in pieces:
        world = sh.affinity.rotate(sh.box(*q), angle, origin=centre, use_radians=True)
        frames.append([round(v, 3) for xy in list(world.exterior.coords)[:4] for v in xy])
    return frames


def speed(value):
    """km/h of an OSM maxspeed value; 0 when absent, unlimited or only a zone name (BR:urban)."""
    match = re.fullmatch(r"(\d{1,3}(?:\.\d+)?)\s*(km/h|kmh|kph|mph|knots)?", str(value or "").strip())
    return round(float(match[1])*{"mph":1.609344,"knots":1.852}.get(match[2],1),1) if match else 0


def count(value):
    text = str(value or "").strip()
    return int(text) if re.fullmatch(r"\d{1,2}", text) else 0


def traffic(tags):
    """Direction, lanes and speed of a road. Unknown numbers are 0, never a guess."""
    roundabout = tags.get("junction") in ("roundabout","circular")
    oneway = {"yes":1,"true":1,"1":1,"-1":-1,"reverse":-1}.get(tags.get("oneway"),0)
    if "oneway" not in tags and (roundabout or tags["highway"]=="motorway"):
        oneway = 1  # implied by OSM
    lanes = count(tags.get("lanes"))
    forward, backward = count(tags.get("lanes:forward")), count(tags.get("lanes:backward"))
    if oneway:
        forward, backward = (lanes,0) if oneway==1 else (0,lanes)
    elif forward and not backward:
        backward = max(0,lanes-forward)
    elif backward and not forward:
        forward = max(0,lanes-backward)
    elif not forward and lanes%2==0:
        forward = backward = lanes//2
    return {"name":tags.get("name",""),"ref":tags.get("ref",""),"oneway":oneway,"roundabout":roundabout,
            "lanes":lanes or forward+backward,"lanes_forward":forward,"lanes_backward":backward,
            "maxspeed_kmh":next((v for k in ("maxspeed","maxspeed:forward","maxspeed:backward") if (v := speed(tags.get(k)))),0)}


ROAD_POINTS = ("traffic_signals","crossing","stop","give_way","mini_roundabout","turning_circle")
# Ways with a highway tag that nobody can drive or walk along as a street: outlines of stations and rest areas, platforms,
# passages inside buildings, and roads not built yet or gone.
NOT_ROADS = frozenset(("bus_stop","platform","services","rest_area","corridor","elevator","construction","proposed","planned",
                       "abandoned","disused","razed","demolished","no"))


def road(tags):
    kind = tags["highway"]
    width = length(tags.get("width"))
    lanes = int(length(tags.get("lanes")))
    fallback = {"motorway":12,"trunk":11,"primary":9,"secondary":8,"tertiary":7,"residential":6,"service":4,"track":3,
                "cycleway":2,"footway":2,"bridleway":2,"steps":2,"path":1.5,"via_ferrata":1}
    layer = str(tags.get("layer","0"))
    return {"class":kind,"width":width or (lanes*3.25 if lanes else fallback.get(kind,5)),
            "width_source":"width" if width else "lanes" if lanes else "class",
            "surface":tags.get("surface",""),"layer":int(layer) if re.fullmatch(r"-?\d{1,3}",layer) else 0,
            "bridge":tags.get("bridge","no")!="no","tunnel":tags.get("tunnel","no")!="no",
            **traffic(tags)}


def fit_widths(buildings, footprints, roads):
    """Narrow roads whose width is only a guess (from the class or the lanes) where buildings stand closer than that.
    Never below 65 % of the guess: beyond it, the map itself puts the line too near the wall."""
    standing = [shape for item, shape in zip(buildings, footprints) if item["min_height"] < 4]
    tree = sh.STRtree(standing)
    for item in roads:
        if item["width_source"] == "width" or item["bridge"] or item["tunnel"]:
            continue
        line, guess = sh.LineString(list(zip(item["xyz"][::3], item["xyz"][2::3]))), item["width"]
        room = guess
        for i in tree.query(line, predicate="dwithin", distance=guess/2+.5):
            near = sh.distance(line, standing[i])
            at = sh.line_locate_point(line, sh.Point(sh.shortest_line(line, standing[i]).coords[0]))
            # Through the building, or ending at its door: its side says nothing about the width.
            if near > 0 and .01 < at < line.length-.01:
                room = min(room, 2*(near-.5))
        if room < guess:
            item.update(width=max(guess*.65, math.floor(room*2)/2), width_source="buildings")


def roof_photos(buildings, photo, width, depth):
    """Median colour of each untagged roof in an aerial ``photo`` (RGB image over the whole frame) as ``roof_photo``.
    Only sunlit pixels without foliage count: a tower's shadow or a tree over the roof says nothing about its colour.
    Skipped where fewer than 12 pixels, or a quarter of the roof, are left: a tiny shed, a photo too coarse for it."""
    from PIL import Image, ImageDraw
    sx, sy = photo.width/width, photo.height/depth
    pixels = np.asarray(photo.convert("RGB"))
    total = pixels.sum(axis=2, dtype=np.int32)
    lit = total/3 > min(70, .5*np.percentile(total, 75)/3)   # shade is about a third as bright as sunlight
    usable = lit & (3*pixels[..., 1].astype(np.int32)-total < .06*total)
    for item in buildings:
        if not item["render"] or item["roof_color"]:
            continue
        rings = [([(x*sx, z*sy) for x, z in zip(r["xz"][::2], r["xz"][1::2])], r["hole"]) for r in item["rings"]]
        outer = [p for ring, hole in rings if not hole for p in ring]
        left, top = (max(0, math.floor(min(p[k] for p in outer))) for k in (0, 1))
        right = min(photo.width, math.ceil(max(p[0] for p in outer)))
        bottom = min(photo.height, math.ceil(max(p[1] for p in outer)))
        if right-left < 3 or bottom-top < 3:
            continue
        mask = Image.new("L", (right-left, bottom-top))
        draw = ImageDraw.Draw(mask)
        for ring, hole in rings:  # the outline stays out: walls, gutters and shadows
            draw.polygon([(x-left, y-top) for x, y in ring], fill=0 if hole else 1, outline=0)
        roof = np.asarray(mask) > 0
        inside = pixels[top:bottom, left:right][roof & usable[top:bottom, left:right]]
        if len(inside) >= max(12, roof.sum()/4):
            item["roof_photo"] = "#%02x%02x%02x" % tuple(int(v) for v in np.median(inside, axis=0))


def entrances(buildings, roads):
    """Pick a street-facing exterior edge. Index i joins vertex i to its predecessor."""
    segments, sources = [], []
    for road in roads:
        if road["bridge"] or road["tunnel"] or road["class"] in ("motorway","motorway_link","construction"):
            continue
        xyz = road["xyz"]
        points = list(zip(xyz[::3],xyz[2::3]))
        for a,b in zip(points,points[1:]):
            if a!=b:
                segments.append((*a,*b))
                sources.append(road["id"])
    edges, owners = [], []   # edges that may face a street: centre, direction, length, index i
    for n,b in enumerate(buildings):
        if not b["render"]:
            continue
        coords = b["rings"][0]["xz"]
        points = list(zip(coords[::2],coords[1::2]))
        longest = None
        for i,(x,z) in enumerate(points):
            px,pz = points[i-1]
            dx,dz = x-px,z-pz
            length = math.hypot(dx,dz)
            if length<.5:
                continue
            if longest is None or length>longest[0]:
                longest = length,i
            if length>=1.5:
                edges.append(((x+px)/2,(z+pz)/2,dx,dz,length,i))
                owners.append(n)
        if longest:
            b["entrance_edge"],b["entrance_road"] = longest[1],""
    if not segments or not edges:
        return
    segments, edges, owners = np.array(segments,float), np.array(edges,float), np.array(owners)
    order = {name:k for k,name in enumerate(sorted(set(sources)))}
    rank = np.array([order[name] for name in sources])
    index = sh.STRtree(sh.linestrings(segments.reshape(-1,2,2)))
    best = {}
    for start in range(0,len(edges),10000):
        e, k = index.query(sh.points(edges[start:start+10000,:2]),predicate="dwithin",distance=100)
        e = e+start
        cx,cz,dx,dz,length,i = edges[e].T
        ax,az,bx,bz = segments[k].T
        sx,sz = bx-ax,bz-az
        t = np.clip(((cx-ax)*sx+(cz-az)*sz)/(sx*sx+sz*sz),0,1)
        tx,tz = ax+t*sx-cx,az+t*sz-cz
        distance = np.hypot(tx,tz)
        # Exterior rings are CCW in east/south coordinates. The right normal points out.
        outward = (tx*dz-tz*dx)/length
        keep = np.flatnonzero((outward>0)&(outward>=distance*.5))
        score = distance[keep]**2/outward[keep]
        owner = owners[e[keep]]
        picked = np.lexsort((rank[k[keep]],i[keep],score,owner))
        _,first = np.unique(owner[picked],return_index=True)
        for q in picked[first]:
            found = float(score[q]),int(i[keep[q]]),int(rank[k[keep[q]]]),sources[k[keep[q]]]
            n = int(owner[q])
            if n not in best or found<best[n]:
                best[n] = found
    for n,(_,i,_,source) in best.items():
        buildings[n]["entrance_edge"],buildings[n]["entrance_road"] = i,source


CONIFERS = {"abies", "araucaria", "cedrus", "chamaecyparis", "cryptomeria", "cupressus", "juniperus", "larix",
            "metasequoia", "picea", "pinus", "podocarpus", "pseudotsuga", "sequoia", "sequoiadendron", "taxodium",
            "taxus", "thuja", "tsuga"}
PALMS = {"archontophoenix", "arecaceae", "butia", "chamaerops", "cocos", "dypsis", "euterpe", "phoenix", "roystonea",
         "sabal", "syagrus", "trachycarpus", "washingtonia"}
LEAVES = ("broadleaved", "needleleaved", "palm", "unknown")


def leaf_class(tags, default="unknown"):
    """broadleaved, needleleaved, palm or unknown: from the genus (or the first word of the species) first, since it is
    more specific than leaf_type, then leaf_type. ``default`` covers trees with neither."""
    for key in ("genus", "species", "taxon"):
        word = str(tags.get(key, "")).strip().split(" ")[0].lower()
        if word in CONIFERS:
            return "needleleaved"
        if word in PALMS:
            return "palm"
        if word:
            return "broadleaved" if tags.get("leaf_type") != "needleleaved" else "needleleaved"
    kind = tags.get("leaf_type")
    if kind in ("broadleaved", "needleleaved"):
        return kind
    return default


def forest_leaf(area, ident):
    """The leaf class of a generated tree from its wood: mixed woods alternate by a stable hash of the tree id."""
    kind = area.get("leaf_type", "")
    if kind == "mixed":
        return ("broadleaved", "needleleaved")[random.Random(ident).random() < .5]
    return kind if kind in ("broadleaved", "needleleaved") else "unknown"


def row_trees(line, spacing=8.0):
    """Points every ``spacing`` metres along a tree row, ends included, centred."""
    count = max(1, int(line.length // spacing) + 1)
    offset = (line.length - (count-1)*spacing)/2 if count > 1 else line.length/2
    return [line.interpolate(offset + k*spacing) for k in range(count)]


def populate(areas, footprints, roads, water, trees, elevation, spacing):
    def polygon(item):
        rings = [list(zip(r["xz"][::2], r["xz"][1::2])) for r in item["rings"]]
        return sh.make_valid(sh.Polygon(rings[0], rings[1:]))

    woods = [(polygon(a).buffer(-2), a) for a in areas if a["kind"] in ("forest", "wood")]
    woods = [(p, a) for p, a in woods if not p.is_empty]
    forests = [p for p, _ in woods]
    if not forests:
        return [], False
    canopy = sh.STRtree(forests)
    occupied = [p.buffer(3) for p in footprints]
    occupied.extend(sh.Point(t["x"], t["z"]).buffer(spacing*.55) for t in trees)
    for item in roads + water:
        if "rings" in item:
            occupied.append(polygon(item).buffer(3))
        else:
            xyz = item["xyz"]
            line = sh.LineString(list(zip(xyz[::3], xyz[2::3])))
            occupied.append(line.buffer(item.get("width", 4)/2 + 3))
    blocked = sh.STRtree(occupied)
    # One jittered lattice across all woods. Sample only cells touching their
    # bounds, in shuffled order so the prefab budget does not favor the north.
    cells = set()
    limited = False
    for region in forests:
        left, top, right, bottom = (math.floor(v/spacing) for v in region.bounds)
        count = (right-left+1)*(bottom-top+1)
        rng = random.Random(42)
        for k in rng.sample(range(count), min(count, 100000)):
            j, i = divmod(k, right-left+1)
            cells.add((left+i, top+j))
            if len(cells) >= 100000:
                limited = True
                break
        if limited:
            break
    candidates = sorted(cells)
    random.Random(42).shuffle(candidates)
    result = []
    for i, j in candidates:
        ident = f"forest:{i}:{j}"
        rng = random.Random(ident)
        x, z = [round((v+rng.uniform(.28,.72))*spacing,3) for v in (i,j)]
        point = sh.Point(x,z)
        inside = canopy.query(point, predicate="within")
        if not inside.size or blocked.query(point, predicate="intersects").size:
            continue
        if len(result) == 500:
            return result, True
        leaf = forest_leaf(woods[int(min(inside))][1], ident)
        tall = (10, 18) if leaf == "needleleaved" else (6, 12)
        result.append(dict(id=ident, x=x, z=z, y=elevation(x,z),
                           height=round(rng.uniform(*tall),2), species="unknown", leaf=leaf))
    return result, limited


def place(element):
    """The square of about 5 km where an element starts, in rows: elements in this order are close to each other."""
    try:
        points = element.get("geometry") or next((m["geometry"] for m in element.get("members",()) if m.get("geometry")),None)
        at = points[0] if points else element
        return math.floor(float(at["lat"])*20),math.floor(float(at["lon"])*20)
    except (KeyError,TypeError,ValueError,AttributeError,OverflowError):
        return 0,0


def derive(data, meta, field, forest_spacing=0, photo=None, photo_trees=False, tick=lambda: None, min_width=0):
    """``min_width``: roads narrower than this many metres stay out."""
    south,_,north,_ = meta["requested_bbox_4326"]
    zoom = meta["zoom"]
    unit = 156543.03392*math.cos(math.radians((north+south)/2))/2**zoom
    ox,oy = meta["pixel_origin"]
    rows,cols = field.shape
    on = meta.get("local")
    if on:
        from .local import Local
        drawn,unit = Local(on["lat"],on["lon"],on["k"]).point,on["side_m"]/cols
    width,depth = cols*unit,rows*unit
    bounds = sh.box(0,0,width,depth)
    datum = float(field.min())

    def project(point):
        lat,lon = float(point["lat"]),float(point["lon"])
        if not (-85.051129<=lat<=85.051129 and -180<=lon<=180):
            raise ValueError("Invalid point")
        if on:
            x,y = drawn(lat,lon)
            return x-on["west"],on["north"]-y
        x,y = tilexy(lat,lon,zoom)
        return ((x*256-ox)*unit,(y*256-oy)*unit)

    def elevation(x,z):
        # Pixel centers lie half a pixel inside the cropped texture.
        u,v = min(cols-1,max(0,x/unit-.5)),min(rows-1,max(0,z/unit-.5))
        i,j = min(cols-2,int(u)),min(rows-2,int(v))
        a,b = u-i,v-j
        h = sum(float(field[j+dy,i+dx])*wx*wy for dx,wx in enumerate((1-a,a))
                for dy,wy in enumerate((1-b,b)))
        return round(h-datum,3)

    def polygon(element):
        if element["type"]=="way":
            points = [project(p) for p in element["geometry"]]
            if len(points)<4 or points[0]!=points[-1]:
                raise ValueError("Open polygon")
            return sh.make_valid(sh.Polygon(points))
        edges = {"outer":[],"inner":[]}
        for member in element["members"]:
            role = member.get("role") or "outer"
            if member["type"]=="way" and role in edges:
                edges[role].append(sh.LineString([project(p) for p in member["geometry"]]))
        if not edges["outer"]:
            raise ValueError("Missing outer")
        def assemble(lines):
            areas,cuts,dangles,invalid = sh.polygonize_full(lines)
            if any(not g.is_empty for g in (cuts,dangles,invalid)):
                raise ValueError("Incomplete relation")
            return sh.union_all(list(areas.geoms))
        outer = assemble(edges["outer"])
        return outer.difference(assemble(edges["inner"])) if edges["inner"] else outer

    buildings,roads,water,trees,areas,road_points = [],[],[],[],[],[]
    footprints,outline_ids = [],[]
    seen_members = set()
    skipped = 0
    # A large region keeps its heights on disk: neighbours one after the other, so that a block is opened once.
    near = place if isinstance(field,Reads) else lambda e: ()
    # Process relations first so their tagged member ways do not duplicate geometry.
    for e in sorted((e for e in data["elements"] if isinstance(e,dict)),
                    key=lambda e:(e.get("type")!="relation",near(e),str(e.get("id")))):
        tick()
        try:
            tags = e.get("tags",{})
            kind = e["type"]
            ident = e["id"] if str(e["id"]).startswith("overture:") else f'osm:{kind}/{int(e["id"])}'
            if kind=="node":
                if tags.get("highway") in ROAD_POINTS:
                    x,z = project(e)
                    if 0<=x<=width and 0<=z<=depth:
                        heading = tags.get("traffic_signals:direction") or tags.get("direction","")
                        road_points.append(dict(id=ident,kind=tags["highway"],x=round(x,3),z=round(z,3),y=elevation(x,z),
                                                signals="traffic_signals" in (tags["highway"],tags.get("crossing")),
                                                direction=heading if heading in ("forward","backward") else ""))
                if tags.get("natural")=="tree":
                    x,z = project(e)
                    if 0<=x<=width and 0<=z<=depth:
                        trees.append(dict(id=ident,x=round(x,3),z=round(z,3),y=elevation(x,z),
                                          species=tags.get("species") or tags.get("genus","unknown"),
                                          height=length(tags.get("height"),7),leaf=leaf_class(tags)))
                continue
            if kind=="way" and tags.get("natural")=="tree_row":
                line = sh.LineString([project(p) for p in e["geometry"]]).intersection(bounds)
                for idx,segment in enumerate(parts(line,"LineString")):
                    for k,point in enumerate(row_trees(segment)):
                        x,z = point.x,point.y
                        trees.append(dict(id=f"{ident}:{idx}:{k}",x=round(x,3),z=round(z,3),y=elevation(x,z),
                                          species=tags.get("species") or tags.get("genus","unknown"),
                                          height=length(tags.get("height"),7),leaf=leaf_class(tags,"broadleaved")))
                continue
            paved = "highway" in tags and tags["highway"] not in NOT_ROADS
            if paved and min_width and road(tags)["width"]<min_width:
                continue
            if kind=="way" and (paved or "waterway" in tags) and tags.get("area")!="yes":
                line = sh.LineString([project(p) for p in e["geometry"]])
                for idx,segment in enumerate(parts(line.intersection(bounds),"LineString")):
                    xyz = [c for x,z in segment.coords for c in (round(x,3),elevation(x,z),round(z,3))]
                    if paved:
                        roads.append(dict(id=ident,segment=idx,xyz=xyz,**road(tags)))
                    else:
                        water.append(dict(id=ident,segment=idx,xyz=xyz,kind=tags["waterway"]))
            is_part = tags.get("building:part","no")!="no"
            if is_part or tags.get("building","no")!="no":
                layer = "part" if is_part else "building"
            elif tags.get("natural")=="water" or "water" in tags or tags.get("waterway")=="riverbank":
                layer = "water"
            elif "landuse" in tags or tags.get("natural") in ("wood","scrub","grassland") or tags.get("leisure")=="park":
                layer = "land"
            else:
                continue
            if kind=="way" and (e["id"],layer) in seen_members:
                continue
            clipped = polygon(e).intersection(bounds)
            for idx,poly in enumerate(parts(clipped,"Polygon")):
                if poly.area<.01:
                    continue
                entry = dict(id=ident if not idx else f"{ident}#{idx}",rings=ring_data(poly))
                if layer=="water":
                    water.append(dict(entry,kind=tags.get("water","water")))
                elif layer=="land":
                    areas.append(dict(entry,kind=tags.get("landuse") or tags.get("natural") or "park",
                                      **({"leaf_type":tags["leaf_type"]} if tags.get("leaf_type") else {})))
                else:
                    # Pre-triangulate the exact clipped footprint, including courtyards.
                    # Consumers can build the roof without a third-party triangulator.
                    poly = sh.orient_polygons(poly)
                    entry["rings"] = ring_data(poly)
                    entry["roof_xz"] = [round(c,3) for triangle in sh.constrained_delaunay_triangles(poly).geoms
                                        for xy in list(triangle.exterior.coords)[:3] for c in xy]
                    heights = [elevation(x,z) for x,z in poly.exterior.coords]
                    item = dict(entry,**building(tags,poly.area),part=is_part,parent="",render=True,base_y=min(heights))
                    # Small untagged roofs keep a frame too: an importer may choose to draw them pitched.
                    shape = "gabled" if item["roof_source"]=="none" and poly.area<=250 else item["roof_shape"]
                    frame = roof_frame(poly, shape)
                    inside = lambda f: bounds.buffer(.001).covers(sh.Polygon(list(zip(f[::2], f[1::2]))))
                    if frame and inside(frame):
                        item["roof_frame"] = frame
                    elif not frame:
                        pieces = roof_frames(poly, shape)
                        if len(pieces) > 1 and all(inside(f) for f in pieces):
                            item["roof_frames"] = [dict(xz=f) for f in pieces]
                    buildings.append(item)
                    footprints.append(poly)
                    if not is_part:
                        outline_ids.append(len(footprints)-1)
            if kind=="relation":
                seen_members.update((m.get("ref"),layer) for m in e["members"] if m["type"]=="way" and m.get("role")!="inner")
        except (KeyError,TypeError,ValueError,AttributeError,OverflowError,GEOSException):
            skipped+=1

    outlines = sh.STRtree([footprints[i] for i in outline_ids])
    for item,shape in zip(buildings,footprints):
        if item["part"]:
            matches = [outline_ids[k] for k in outlines.query(shape,predicate="covered_by")]
            if matches:
                parent = buildings[min(matches,key=lambda i:(footprints[i].area,i))]
                item["parent"] = parent["id"]
                parent["render"] = False

    fit_widths(buildings,footprints,roads)
    entrances(buildings,roads)
    if photo is not None:
        roof_photos(buildings,photo,width,depth)
    vegetation = dict(instances=trees)
    if photo_trees and photo is not None:
        from .canopy import plant
        plants, limited = plant(photo, width, depth, footprints, roads, water, trees, elevation)
        trees.extend(plants)
        vegetation.update(photo=len(plants), photo_limited=limited)
    if forest_spacing:
        spacing = max(8, forest_spacing)
        plants, limited = populate(areas, footprints, roads, water, trees, elevation, spacing)
        trees.extend(plants)
        vegetation.update(spacing_m=spacing, generated=len(plants), limited=limited)
    vegetation["leaves"] = {k: n for k in LEAVES if (n := sum(t["leaf"] == k for t in trees))}
    return dict(format="ymirland.city",version=1,
                frame=dict(frame_id=meta.get("frame_id",""),axes=["east","up","south"],units="m",origin="northwest",
                           requested_bbox_4326=meta["requested_bbox_4326"],pixel_origin=meta["pixel_origin"],
                           zoom=zoom,crs=meta.get("crs","EPSG:3857"),width_m=round(width,4),depth_m=round(depth,4),datum_m=datum),
                attribution=[dict(text="© OpenStreetMap contributors",license="ODbL-1.0",
                                  url="https://www.openstreetmap.org/copyright"),
                             *(dict(text=c) for c in meta["credits"]  # relief, photo (roof colours, trees)
                               if c and not c.startswith(("http","© OpenStreetMap")))],
                buildings=buildings,roads=roads,road_points=road_points,water=water,landuse=areas,
                vegetation=vegetation,skipped=skipped)
