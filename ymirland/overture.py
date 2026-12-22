"""Overture Maps buildings from the public PMTiles archive: a bounded range reader and a Mapbox Vector Tile decoder.

The reader uses the standard library; merging uses shapely like city.py. Overture publishes one PMTiles v3 file per
theme (no key). The buildings theme is ODbL 1.0 (OpenStreetMap, Google Open Buildings, Microsoft ML Buildings and
others; each building lists its datasets). Only the byte ranges an area needs are read: the header, the root directory,
at most a few leaf directories and the tiles at the archive's deepest zoom.
"""
import gzip
import hashlib
import json
import math
import struct
import time
import urllib.request
from urllib.error import HTTPError

STAC = "https://stac.overturemaps.org/catalog.json"
TILES = "https://tiles.overturemaps.org/{release}/{theme}.pmtiles"
CREDIT = "© Overture Maps Foundation, buildings theme ODbL 1.0 https://docs.overturemaps.org/attribution/"
MAX_TILES = 16
LIMIT = 6_000_000


class Archive:
    """One PMTiles v3 file read by HTTP ranges. ``read(offset, length)`` returns bytes; tests pass a fake."""

    def __init__(self, read):
        self.read = read
        head = read(0, 127)
        if len(head) < 127 or head[:7] != b"PMTiles" or head[7] != 3:
            raise ValueError("Not a PMTiles v3 archive")
        (self.root_offset, self.root_length, _, _, self.leaf_offset, _, self.data_offset, _, _, _, _) = \
            struct.unpack_from("<11Q", head, 8)
        self.internal, self.compression, self.kind, self.min_zoom, self.max_zoom = head[97:102]
        self.bounds = [v/1e7 for v in struct.unpack_from("<4i", head, 102)]
        self._dirs = {}

    def _unpack(self, data, compression):
        if compression == 2:
            return gzip.decompress(data)
        if compression in (0, 1):
            return data
        raise ValueError(f"Unsupported PMTiles compression {compression}")

    def _directory(self, offset, length):
        key = (offset, length)
        if key not in self._dirs:
            if length > LIMIT:
                raise ValueError("PMTiles directory too large")
            self._dirs[key] = directory(self._unpack(self.read(offset, length), self.internal))
        return self._dirs[key]

    def tile(self, z, x, y):
        """Decompressed tile bytes, or None when the archive has no such tile."""
        wanted = tile_id(z, x, y)
        offset, length = self.root_offset, self.root_length
        for _ in range(4):
            entries = self._directory(offset, length)
            entry = find(entries, wanted)
            if entry is None:
                return None
            _, start, size, run = entry
            if run:
                if size > LIMIT:
                    raise ValueError("Tile too large")
                return self._unpack(self.read(self.data_offset + start, size), self.compression)
            offset, length = self.leaf_offset + start, size
        return None


def varint(buf, pos):
    value = shift = 0
    while True:
        b = buf[pos]
        pos += 1
        value |= (b & 0x7F) << shift
        if b < 0x80:
            return value, pos
        shift += 7


def directory(buf):
    """Entries (tile_id, offset, length, run_length) of a decompressed PMTiles directory."""
    n, pos = varint(buf, 0)
    columns = []
    for _ in range(4):
        values = []
        for _ in range(n):
            v, pos = varint(buf, pos)
            values.append(v)
        columns.append(values)
    ids, runs, lengths, offsets = columns
    entries, last_id = [], 0
    for i in range(n):
        last_id += ids[i]
        offset = offsets[i]-1 if offsets[i] else entries[-1][1]+entries[-1][2]
        entries.append((last_id, offset, lengths[i], runs[i]))
    return entries


def find(entries, wanted):
    lo, hi = 0, len(entries)-1
    while lo <= hi:
        mid = (lo+hi) // 2
        if entries[mid][0] < wanted:
            lo = mid+1
        elif entries[mid][0] > wanted:
            hi = mid-1
        else:
            return entries[mid]
    if hi >= 0:
        entry = entries[hi]
        if entry[3] == 0 or wanted - entry[0] < entry[3]:  # a leaf directory, or inside a run of equal tiles
            return entry
    return None


def tile_id(z, x, y):
    """PMTiles tile id: tiles of all lower zooms, then the Hilbert index of (x, y)."""
    n = 1 << z
    d, s = 0, n >> 1
    while s:
        rx, ry = int(x & s > 0), int(y & s > 0)
        d += s*s*((3*rx) ^ ry)
        if ry == 0:
            if rx == 1:
                x, y = n-1-x, n-1-y
            x, y = y, x
        s >>= 1
    return (n*n-1)//3 + d


def _fields(buf):
    pos = 0
    while pos < len(buf):
        key, pos = varint(buf, pos)
        field, wire = key >> 3, key & 7
        if wire == 0:
            value, pos = varint(buf, pos)
        elif wire == 2:
            size, pos = varint(buf, pos)
            value, pos = buf[pos:pos+size], pos+size
        elif wire == 1:
            value, pos = buf[pos:pos+8], pos+8
        elif wire == 5:
            value, pos = buf[pos:pos+4], pos+4
        else:
            raise ValueError("Unsupported protobuf wire type")
        yield field, wire, value


def _packed(buf):
    out, pos = [], 0
    while pos < len(buf):
        v, pos = varint(buf, pos)
        out.append(v)
    return out


def _value(buf):
    for field, _, v in _fields(buf):
        if field == 1:
            return bytes(v).decode("utf8", "replace")
        if field == 2:
            return struct.unpack("<f", v)[0]
        if field == 3:
            return struct.unpack("<d", v)[0]
        if field in (4, 5):
            return v if field == 5 or v < 1 << 63 else v - (1 << 64)
        if field == 6:
            return (v >> 1) ^ -(v & 1)
        if field == 7:
            return bool(v)
    return None


def _rings(commands):
    rings, ring, x, y, i = [], [], 0, 0, 0
    while i < len(commands):
        cmd, count = commands[i] & 7, commands[i] >> 3
        i += 1
        if cmd == 7:
            if ring:
                rings.append(ring)
            ring = []
            continue
        for _ in range(count):
            dx, dy = commands[i], commands[i+1]
            i += 2
            x += (dx >> 1) ^ -(dx & 1)
            y += (dy >> 1) ^ -(dy & 1)
            if cmd == 1 and ring:
                rings.append(ring)
                ring = []
            ring.append((x, y))
    if ring:
        rings.append(ring)
    return rings


def decode(data):
    """{layer: [{"id", "type", "properties", "rings", "extent"}]} from one Mapbox Vector Tile."""
    layers = {}
    for field, _, raw in _fields(data):
        if field != 3:
            continue
        name, extent, keys, values, features = "", 4096, [], [], []
        for f, _, v in _fields(raw):
            if f == 1:
                name = bytes(v).decode()
            elif f == 5:
                extent = v
            elif f == 3:
                keys.append(bytes(v).decode())
            elif f == 4:
                values.append(_value(v))
            elif f == 2:
                features.append(v)
        out = []
        for raw_feature in features:
            feature = {"id": 0, "type": 0, "tags": [], "geometry": []}
            for f, _, v in _fields(raw_feature):
                if f == 1:
                    feature["id"] = v
                elif f == 2:
                    feature["tags"] = _packed(v)
                elif f == 3:
                    feature["type"] = v
                elif f == 4:
                    feature["geometry"] = _packed(v)
            tags = feature["tags"]
            out.append({"id": feature["id"], "type": feature["type"], "extent": extent,
                        "properties": {keys[tags[k]]: values[tags[k+1]] for k in range(0, len(tags)-1, 2)},
                        "rings": _rings(feature["geometry"])})
        layers[name] = out
    return layers


def polygons(rings):
    """Group MVT rings into polygons: an exterior ring (positive area in tile y-down space) and its holes."""
    out = []
    for ring in rings:
        area = sum(x0*y1-x1*y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:]+ring[:1]))
        if area > 0:
            out.append([ring])
        elif area < 0 and out:
            out[-1].append(ring)
    return out


def tiles_for(south, west, north, east, z):
    def xy(lat, lon):
        n = 1 << z
        x = int((lon+180)/360*n)
        y = int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)
        return min(max(x, 0), n-1), min(max(y, 0), n-1)
    x0, y0 = xy(north, west)
    x1, y1 = xy(south, east)
    return [(x, y) for x in range(x0, x1+1) for y in range(y0, y1+1)]


def lonlat(z, x, y, px, py, extent):
    n = 1 << z
    lon = (x+px/extent)/n*360-180
    lat = math.degrees(math.atan(math.sinh(math.pi*(1-2*(y+py/extent)/n))))
    return lon, lat


def ranged(ctx, url, ttl=30*86400):
    """A ``read(offset, length)`` for an HTTP file, cached per range in the app cache (no key, no cookies)."""
    from .geography import AGENT

    def read(offset, length):
        key = hashlib.sha256(f"{url}#{offset}+{length}".encode()).hexdigest()
        path = ctx.path("cache/geography/" + key)  # counted and cleared with the other downloads
        if path.exists() and time.time()-path.stat().st_mtime < ttl:
            return path.read_bytes()
        request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Range": f"bytes={offset}-{offset+length-1}"})
        with urllib.request.urlopen(request, timeout=25) as response:
            if response.status != 206 and offset:
                raise ValueError("The server ignored the byte range")
            data = response.read(length+1)[:length]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return data
    return read


def latest_release(ctx):
    from .geography import fetch
    catalog = json.loads(fetch(ctx, STAC, ttl=86400))
    return catalog["latest"]


def building_tags(p):
    """OSM-style tags for one Overture building, so city.py treats it like an Overpass way."""
    tags = {"building": p.get("subtype") or p.get("class") or "yes"}
    if p.get("class") and p.get("class") != tags["building"]:
        tags["building"] = p["class"]
    for source, target in (("height", "height"), ("min_height", "min_height"), ("num_floors", "building:levels"),
                           ("roof_shape", "roof:shape"), ("roof_height", "roof:height"), ("@name", "name"),
                           ("name", "name"), ("facade_color", "building:colour"),
                           ("facade_material", "building:material"), ("roof_color", "roof:colour"),
                           ("roof_material", "roof:material")):
        if p.get(source) not in (None, ""):
            tags.setdefault(target, str(p[source]))
    return tags


def _sources(p):
    try:
        items = json.loads(p.get("sources") or "[]")
    except ValueError:
        items = []
    osm = []
    for item in items if isinstance(items, list) else []:
        record = str(item.get("record_id") or "") if isinstance(item, dict) else ""
        if item.get("dataset") == "OpenStreetMap" and record[:1] in "wr" and record[1:].split("@")[0].isdigit():
            osm.append(("way" if record[0] == "w" else "relation", int(record[1:].split("@")[0])))
    return osm, sorted({str(i.get("dataset")) for i in items if isinstance(i, dict) and i.get("dataset")})


def buildings(ctx, south, west, north, east, read=None, release=None):
    """Overture buildings in the box as Overpass-like elements ({"type": "way", "id", "tags", "geometry", "overture"}).

    Ids are "overture:<GERS id>". Pieces of one building cut by tile edges are joined. Underground buildings and
    building parts are left out. Raises ValueError when the box needs more than MAX_TILES tiles at the archive's
    deepest zoom."""
    import shapely as sh
    if read is None:
        release = release or latest_release(ctx)
        read = ranged(ctx, TILES.format(release=release, theme="buildings"))
    archive = Archive(read)
    z = archive.max_zoom
    tiles = tiles_for(south, west, north, east, z)
    if len(tiles) > MAX_TILES:
        raise ValueError("Area too large for Overture tiles. Select a smaller area.")
    shapes, props = {}, {}
    for x, y in tiles:
        data = archive.tile(z, x, y)
        if not data:
            continue
        for feature in decode(data).get("building", []):
            p = feature["properties"]
            if feature["type"] != 3 or p.get("is_underground"):
                continue
            ident = str(p.get("id") or feature["id"])
            for poly in polygons(feature["rings"]):
                rings = [[lonlat(z, x, y, px, py, feature["extent"]) for px, py in ring] for ring in poly]
                if len(rings[0]) < 3:
                    continue
                shapes.setdefault(ident, []).append(sh.Polygon(rings[0], rings[1:]).buffer(0))
            props[ident] = p
    box = sh.box(west, south, east, north)
    elements = []
    for ident, parts in shapes.items():
        # Tiles overlap by a small buffer, so pieces of a building cut by a tile edge overlap and join cleanly.
        whole = sh.union_all(parts).buffer(1e-9).buffer(-1e-9).simplify(1e-7)
        p = props[ident]
        osm, datasets = _sources(p)
        pieces = [g for g in getattr(whole, "geoms", [whole]) if g.geom_type == "Polygon" and not g.is_empty]
        for k, poly in enumerate(sorted(pieces, key=lambda g: -g.area)):
            if not poly.intersects(box):
                continue
            ring = list(poly.exterior.coords)
            elements.append({"type": "way", "id": "overture:" + (f"{ident}:{k}" if k else ident),
                             "tags": building_tags(p), "geometry": [{"lon": a, "lat": b} for a, b in ring],
                             "overture": {"id": ident, "osm": osm, "datasets": datasets,
                                          "geometry_source": p.get("@geometry_source", "")}})
    return {"elements": elements, "release": release, "zoom": z, "tiles": len(tiles)}


ENRICH = ("height", "min_height", "building:levels", "roof:shape", "roof:height", "building:colour",
          "building:material", "roof:colour", "roof:material")


def merge(data, overture, overlap=.3):
    """Add Overture buildings to Overpass-style ``data`` in place and return counts.

    Buildings that Overture took from OSM ways or relations already in ``data`` only fill tags those lack (height,
    levels, roof). The others (for example footprints from imagery) are added unless more than ``overlap`` of their
    area lies under an OSM building, so the result never doubles a building."""
    import shapely as sh
    index, footprints = {}, []
    for e in data.get("elements", []):
        if not isinstance(e, dict) or "building" not in e.get("tags", {}):
            continue
        index[(e.get("type"), e.get("id"))] = e
        coords = [(g["lon"], g["lat"]) for g in e.get("geometry") or [] if g]
        if len(coords) >= 3:
            footprints.append(sh.Polygon(coords).buffer(0))
    tree = sh.STRtree(footprints) if footprints else None
    added = enriched = skipped = 0
    for item in overture["elements"]:
        meta = item["overture"]
        twins = [index[k] for k in meta["osm"] if k in index]
        if twins:
            for twin in twins:
                tags = twin.setdefault("tags", {})
                filled = [k for k in ENRICH if k in item["tags"] and k not in tags]
                for k in filled:
                    tags[k] = item["tags"][k]
                enriched += bool(filled)
            continue
        if meta["osm"] or meta["geometry_source"] == "OpenStreetMap":
            skipped += 1  # an OSM building outside this response (or tagged differently): leave it to OSM
            continue
        shape = sh.Polygon([(g["lon"], g["lat"]) for g in item["geometry"]]).buffer(0)
        if shape.is_empty or shape.area == 0:
            continue
        if tree is not None:
            covered = sum(shape.intersection(footprints[i]).area for i in tree.query(shape))
            if covered > overlap*shape.area:
                skipped += 1
                continue
        data["elements"].append({k: v for k, v in item.items() if k != "overture"} |
                                {"tags": item["tags"] | {"source": "Overture: " + ", ".join(meta["datasets"] or ["unknown"])}})
        added += 1
    return {"added": added, "enriched": enriched, "skipped": skipped}
