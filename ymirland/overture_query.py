"""Overture Maps as a complete vector source: DuckDB queries on the public GeoParquet, shaped like Overpass elements.

``vectors`` returns the buildings, building parts, transportation segments, water, land and land use of one box as
``{"elements": [...]}`` in the shape ``city.derive`` reads (ways and relations with ``geometry``, tree nodes and OSM
tags), so nothing downstream changes. No key.

The release comes from the STAC catalog (old releases are removed, so none is fixed here). Its index
(``collections.parquet``) gives the box of every GeoParquet file, so a query opens one or two files per type instead
of listing and reading the footers of hundreds (measured on one city block of São Paulo: 7 s and 8 MB for buildings
with the index, 87 s and 534 MB with a glob). DuckDB reads only the row groups whose ``bbox`` meets the area, over
HTTPS ranges, with its ``httpfs`` extension, which it downloads once into ``<home>/cache/duckdb``.

Each result is cached by release, type and box in the app's download cache: the same area again needs no network.
The building-only PMTiles reader in ``overture.py`` stays for ``buildings=osm+overture``.
"""
import gzip
import json
import math
import threading
import time

from . import overture, region_cache
from .geography import SHARE

INDEX = "https://stac.overturemaps.org/{release}/collections.parquet"
DATA_HOST = "https://overturemaps-us-west-2.s3."
CREDIT = ("Overture Maps Foundation, © OpenStreetMap contributors and others, buildings, transportation and base "
          "themes, ODbL 1.0 https://docs.overturemaps.org/attribution/")
KEEP = 30*86400  # seconds an area keeps its release before the catalog is asked again (releases are monthly)
SCHEMA = 3  # bump when the cached columns change
ROW_LIMIT = 200_000  # rows of one type; a 0.1 degree box of a dense city stays below it
DEADLINE = 180  # seconds for one query before it is interrupted
PATIENCE = 600  # the same for the roads of a whole degree: starting again would download it all once more
INSTALL = threading.Lock()
READS = 24  # threads of a query over the network: they wait for it nearly all the time (one degree of Japan: 27 s, 76 s with 4)

_BUILDING = ("names.\"primary\" AS name, height, min_height, num_floors, min_floor, is_underground, roof_shape, "
             "roof_height, roof_color, roof_material, facade_color, facade_material, sources")
_BASE = "names.\"primary\" AS name, subtype, class, source_tags"
COLUMNS = {
    "building": f"id, {_BUILDING}, class, subtype",
    "building_part": f"id, {_BUILDING}",
    "segment": ("id, names.\"primary\" AS name, subtype, class, subclass, subclass_rules, road_surface, road_flags, "
                "width_rules, level_rules, access_restrictions, speed_limits, routes"),
    "water": f"id, {_BASE}",
    "land": f"id, {_BASE}",
    "land_use": f"id, {_BASE}",
}


class Unavailable(ValueError):
    """Overture could not be read; nothing partial is cached."""


def _connect(ctx, remote):
    try:
        import duckdb
    except ImportError as e:
        raise Unavailable("DuckDB is not installed (pip install -r requirements.txt).") from e
    folder = ctx.path("cache/duckdb")  # the extension and DuckDB's temporary files stay inside the app folder
    folder.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(config={"extension_directory": str(folder / "extensions"),
                                 "temp_directory": str(folder / "temp"), "memory_limit": "1GB", "threads": 4})
    if remote:
        try:
            with INSTALL:  # several areas read together would write the same file
                try:
                    con.execute("LOAD httpfs")
                except duckdb.Error:
                    con.execute("INSTALL httpfs")  # once, from extensions.duckdb.org, checked by DuckDB's signature
                    con.execute("LOAD httpfs")
            con.execute("SET http_timeout=30")
            con.execute(f"SET threads={getattr(SHARE, 'reads', READS)}")
        except duckdb.Error as e:
            con.close()
            raise Unavailable(f"DuckDB could not get its httpfs extension: {str(e)[:200]}") from None
    return con


def _query(con, sql, params, seconds=None):
    """``sql`` on its own cursor, interrupted after ``seconds`` (DEADLINE); rows as dicts."""
    import duckdb
    cursor = con.cursor()
    timer = threading.Timer(seconds or DEADLINE, cursor.interrupt)
    timer.daemon = True
    timer.start()
    try:
        result = cursor.execute(sql, params)
        names = [d[0] for d in result.description]
        return [dict(zip(names, row)) for row in result.fetchall()]
    except duckdb.Error as e:
        raise Unavailable(f"Overture query failed: {str(e)[:200]}") from None
    finally:
        timer.cancel()
        cursor.close()


def files(ctx, release, south, west, north, east):
    """{type: [GeoParquet URL]} of the files of ``release`` whose box meets the area, from the release's STAC index."""
    from .geography import fetch
    key = f"overture-index:{release}"
    path = region_cache.entry(ctx, key)
    if region_cache.read(ctx, key, KEEP) is None:
        region_cache.write(ctx, key, fetch(ctx, INDEX.format(release=release), ttl=86400))
    con = _connect(ctx, remote=False)
    try:
        rows = _query(con, "SELECT collection, assets.aws.href AS href FROM read_parquet(?) WHERE bbox.xmin<=? AND "
                           "bbox.xmax>=? AND bbox.ymin<=? AND bbox.ymax>=? ORDER BY href",
                      [str(path), east, west, north, south])
    except Unavailable:
        path.unlink(missing_ok=True)  # an unreadable index must not stay cached
        raise
    finally:
        con.close()
    found = {kind: [] for kind in COLUMNS}
    for row in rows:
        href = str(row["href"] or "")
        if row["collection"] in found and href.startswith(DATA_HOST):
            found[row["collection"]].append(href)
    return found


def read_type(ctx, con, kind, urls, south, west, north, east, classes=()):
    """Rows of one Overture type that meet the box, geometry as WKB hex. ``classes``: only these road classes."""
    if not urls:
        return []
    rows = _query(con, f"SELECT {COLUMNS[kind]}, hex(ST_AsWKB(geometry)) AS wkb FROM read_parquet(?) WHERE "
                       "bbox.xmin<=? AND bbox.xmax>=? AND bbox.ymin<=? AND bbox.ymax>=? "
                       + ("AND list_contains(?, class) " if classes else "") +
                       f"LIMIT {ROW_LIMIT+1}", [list(urls), east, west, north, south, *([list(classes)] if classes else [])],
                  PATIENCE if classes else DEADLINE)
    if len(rows) > ROW_LIMIT:
        raise Unavailable("Area too large for Overture. Select a smaller area.")
    return rows


def rows(ctx, south, west, north, east, kinds=None, classes=()):
    """``({type: [row]}, release, cached)`` for the box, from the cache when this area was read in the last 30 days.
    ``kinds``: only these types; ``classes``: only these classes of road."""
    from .geography import parallel
    box = ",".join(f"{v:.7f}" for v in (south, west, north, east))
    if kinds or classes:
        box += ":" + "+".join([*(kinds or ()), *classes])
    kinds = list(kinds or COLUMNS)
    key = lambda release, kind: f"overture:{SCHEMA}:{release}:{kind}:{box}"  # noqa: E731
    pointer = f"overture-area:{SCHEMA}:{box}"

    def load(release):
        out = {}
        for kind in kinds:
            data = region_cache.read(ctx, key(release, kind), KEEP)
            if data is None:
                return None
            out[kind] = json.loads(gzip.decompress(data))
        return out

    with region_cache.lock(ctx, pointer):
        previous = region_cache.read(ctx, pointer, KEEP)
        if previous is not None:
            try:
                release = previous.decode()
                found = load(release)
            except (OSError, ValueError):
                found = None
            if found is not None:
                return found, release, True
        release = overture.latest_release(ctx)
        found = load(release)
        if found is None:
            urls = files(ctx, release, south, west, north, east)
            con = _connect(ctx, remote=any(u.startswith("https:") for group in urls.values() for u in group))
            try:
                results = parallel(lambda kind: read_type(ctx, con, kind, urls[kind], south, west, north, east, classes), kinds)
            finally:
                con.close()
            found = dict(zip(kinds, results))
            # Only after every type arrived: a partial area is never cached.
            for kind, items in found.items():
                data = json.dumps(items, separators=(",", ":"), default=str).encode()
                region_cache.write(ctx, key(release, kind), gzip.compress(data, 5))
        region_cache.write(ctx, pointer, release.encode())
    return found, release, False


# Shaping into Overpass-like elements


def _points(coords):
    return [{"lat": round(y, 7), "lon": round(x, 7)} for x, y, *_ in coords]


def shaped(ident, geometry, tags):
    """One element for ``geometry``: a node, a way, or a multipolygon relation (holes and several outers)."""
    kind = geometry.geom_type
    if kind == "Point":
        return [{"type": "node", "id": ident, "lat": round(geometry.y, 7), "lon": round(geometry.x, 7), "tags": tags}]
    if kind == "LineString":
        return [{"type": "way", "id": ident, "tags": tags, "geometry": _points(geometry.coords)}]
    if kind == "Polygon" and not geometry.interiors:
        return [{"type": "way", "id": ident, "tags": tags, "geometry": _points(geometry.exterior.coords)}]
    if kind in ("Polygon", "MultiPolygon"):
        members = []
        for polygon in getattr(geometry, "geoms", [geometry]):
            members.append({"type": "way", "role": "outer", "geometry": _points(polygon.exterior.coords)})
            members += [{"type": "way", "role": "inner", "geometry": _points(r.coords)} for r in polygon.interiors]
        return [{"type": "relation", "id": ident, "tags": tags | {"type": "multipolygon"}, "members": members}]
    out = []
    for k, part in enumerate(getattr(geometry, "geoms", [])):
        out += shaped(f"{ident}:{k}", part, tags)
    return out


def building_tags(row, part=False):
    tags = overture.building_tags({k: v for k, v in row.items() if k != "sources"})
    if row.get("min_floor") is not None:
        tags["building:min_level"] = str(row["min_floor"])
    if part:
        tags["building:part"] = tags.pop("building")
    return tags


RAIL = {"standard_gauge": "rail", "unknown": "rail"}
SERVICE = {"driveway": "driveway", "parking_aisle": "parking_aisle", "alley": "alley"}
FOOTWAY = {"sidewalk": "sidewalk", "crosswalk": "crossing"}
LINKED = ("motorway", "trunk", "primary", "secondary", "tertiary")


def _applies(rules, at):
    """The entries of a linearly referenced list that cover the position ``at`` (0 to 1) of a segment."""
    out = []
    for rule in rules or []:
        between = rule.get("between") or [0, 1]
        start = 0 if between[0] is None else between[0]
        end = 1 if between[1] is None else between[1]
        if start <= at <= end:
            out.append(rule)
    return out


def _always(rule):
    """Whether a rule holds for every motor vehicle at any time: only a heading may narrow it."""
    when = rule.get("when") or {}
    modes = when.get("mode")
    return (not any(when.get(k) for k in ("during", "using", "recognized", "vehicle"))
            and (not modes or bool({"vehicle", "motor_vehicle", "car"} & set(modes))))


def _references(row, at):
    """Road numbers at a position, joined as OSM does. American routes keep only the digits there and the kind in the network:
    1 of US:I becomes I 1."""
    out = []
    for route in _applies(row.get("routes"), at):
        ref = (route.get("ref") or "").strip()
        network = (route.get("network") or "").split(":")
        if ref.isdigit() and network[0] == "US" and len(network) > 1:
            ref = f"{network[1]} {ref}"
        if ref and ref not in out:
            out.append(ref)
    return ";".join(out)


def segment_tags(row, at):
    """OSM tags of a transportation segment at the position ``at`` along it. None for what OSM would not map as a way
    (ferry lines)."""
    if row["subtype"] == "rail":
        return {"railway": RAIL.get(row["class"], row["class"] or "rail")}
    if row["subtype"] != "road":
        return None
    kind = row["class"] if row["class"] not in (None, "unknown") else "road"
    flags = {value for rule in _applies(row.get("road_flags"), at) for value in rule.get("values") or []}
    sub = [rule.get("value") for rule in _applies(row.get("subclass_rules"), at)]
    sub = sub[0] if sub else row.get("subclass")
    tags = {"highway": kind}
    if (sub == "link" or "is_link" in flags) and kind in LINKED:
        tags["highway"] = kind + "_link"
    if sub in SERVICE:
        tags["service"] = SERVICE[sub]
    if sub in FOOTWAY and kind == "footway":
        tags["footway"] = FOOTWAY[sub]
    if row.get("name"):
        tags["name"] = row["name"]
    if ref := _references(row, at):
        tags["ref"] = ref
    for rule in _applies(row.get("road_surface"), at):
        if rule.get("value") not in (None, "unknown"):
            tags["surface"] = rule["value"]
    for rule in _applies(row.get("width_rules"), at):
        if rule.get("value"):
            tags["width"] = f'{rule["value"]:g}'
    for rule in _applies(row.get("level_rules"), at):
        if rule.get("value"):
            tags["layer"] = str(rule["value"])
    closed = {(rule.get("when") or {}).get("heading") for rule in _applies(row.get("access_restrictions"), at)
              if rule.get("access_type") == "denied" and _always(rule)}
    if ("backward" in closed) != ("forward" in closed):
        tags["oneway"] = "yes" if "backward" in closed else "-1"
    for rule in _applies(row.get("speed_limits"), at):
        limit = rule.get("max_speed") or {}
        if limit.get("value") and _always(rule):
            heading = (rule.get("when") or {}).get("heading")
            tags["maxspeed" + (":" + heading if heading else "")] = (
                f'{limit["value"]}{" mph" if limit.get("unit") == "mph" else ""}')
    if "is_bridge" in flags:
        tags["bridge"] = "yes"
    if "is_tunnel" in flags:
        tags["tunnel"] = "yes"
    return tags


def segment_pieces(row, line):
    """``[(LineString, tags)]``: the segment cut where a flag, level, width, surface, subclass, direction or speed starts or ends."""
    import shapely as sh
    from shapely.ops import substring
    cuts = {0.0, 1.0}
    for name in ("road_flags", "level_rules", "width_rules", "road_surface", "subclass_rules",
                 "access_restrictions", "speed_limits", "routes"):
        for rule in row.get(name) or []:
            cuts.update(float(v) for v in rule.get("between") or [] if v is not None and 0 < v < 1)
    cuts = sorted(cuts)
    spans = []
    for start, end in zip(cuts, cuts[1:]):
        tags = segment_tags(row, (start+end)/2)
        if tags is None:
            return []
        if spans and spans[-1][2] == tags:
            spans[-1][1] = end
        else:
            spans.append([start, end, tags])
    if len(spans) == 1:
        return [(line, spans[0][2])]
    # "between" counts along the length in metres: cut in a locally metric frame.
    scale = max(math.cos(math.radians(line.coords[0][1])), .05)
    flat = sh.LineString([(x*scale, y) for x, y, *_ in line.coords])
    out = []
    for start, end, tags in spans:
        piece = substring(flat, start, end, normalized=True)
        if piece.geom_type == "LineString" and piece.length > 0:
            out.append((sh.LineString([(x/scale, y) for x, y in piece.coords]), tags))
    return out


LAND = {"forest": {"natural": "wood"}, "shrub": {"natural": "scrub"}, "grass": {"natural": "grassland"},
        "wetland": {"natural": "wetland"}, "sand": {"natural": "sand"}, "rock": {"natural": "bare_rock"}}
LAND_USE = {"park": {"leisure": "park"}, "golf": {"leisure": "golf_course"}, "horticulture": {"landuse": "orchard"},
            "agriculture": {"landuse": "farmland"}, "managed": {"landuse": "grass"}}


def base_tags(kind, row, geometry):
    """Tags of a base theme feature: the OSM tags Overture kept (``source_tags``), else its classification."""
    tags = {str(k): str(v) for k, v in (row.get("source_tags") or {}).items()}
    if not tags:
        subtype, value = row.get("subtype"), row.get("class")
        line = geometry.geom_type.endswith("LineString")
        if kind == "water":
            if line:
                tags = {"waterway": value if value in ("river", "stream", "canal", "drain", "ditch") else "stream"}
            else:
                tags = {"natural": "water", "water": value or subtype or "water"}
        elif kind == "land":
            if value == "tree":
                tags = {"natural": "tree"}
            elif value == "tree_row":
                tags = {"natural": "tree_row"}
            elif value == "forest":
                tags = {"landuse": "forest"}
            else:
                tags = dict(LAND.get(subtype, {"natural": value or subtype or "land"}))
        else:
            tags = dict(LAND_USE.get(subtype, {"landuse": value or subtype or "yes"}))
    if row.get("name"):
        tags.setdefault("name", row["name"])
    return tags


def elements(found):
    """Overpass-like elements (ids ``overture:<GERS id>``) from the rows of ``rows``. Underground buildings are left
    out, as are features without geometry."""
    import shapely as sh
    out = []
    for kind, items in found.items():
        for row in items:
            geometry = sh.from_wkb(bytes.fromhex(row["wkb"]))
            if geometry is None or geometry.is_empty:
                continue
            ident = "overture:" + row["id"]
            if kind in ("building", "building_part"):
                if not row.get("is_underground"):
                    tags = building_tags(row, part=kind == "building_part")
                    datasets = sorted({s["dataset"] for s in row.get("sources") or [] if s.get("dataset")})
                    if datasets:
                        tags["source"] = "Overture: " + ", ".join(datasets)
                    out += shaped(ident, geometry, tags)
            elif kind == "segment":
                if geometry.geom_type != "LineString":
                    continue
                pieces = segment_pieces(row, geometry)
                for k, (line, tags) in enumerate(pieces):
                    out += shaped(f"{ident}:{k}" if k else ident, line, tags)
            else:
                out += shaped(ident, geometry, base_tags(kind, row, geometry))
    return out


def vectors(ctx, south, west, north, east, kinds=None, classes=()):
    """The vectors of the box in the shape of an Overpass answer, with the release, per-type counts and timing."""
    started = time.time()
    try:
        found, release, cached = rows(ctx, south, west, north, east, kinds, classes)
        shapes = elements(found)
    except Unavailable:
        raise
    except Exception as e:  # DuckDB, GEOS, network or a changed schema: the caller falls back, the extract goes on
        raise Unavailable(f"Overture is unavailable: {str(e)[:200]}") from None
    return {"elements": shapes, "source": "overture", "release": release, "cached": cached,
            "counts": {kind: len(items) for kind, items in found.items()},
            "seconds": round(time.time()-started, 1), "credit": CREDIT}


def describe(data, result):
    """Record in an extract's metadata and city.json that its vectors came from Overture."""
    meta = result["metadata"]
    meta["overture"] = {k: data[k] for k in ("release", "counts", "cached", "seconds")}
    meta["credits"].append(CREDIT)
    result["city"]["attribution"].append(dict(text=CREDIT, license="ODbL-1.0",
                                              url="https://docs.overturemaps.org/attribution/"))
