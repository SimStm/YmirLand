"""Overture PMTiles reader, MVT decoder and OSM merge, on a small archive built here (no network)."""
from types import SimpleNamespace
import gzip
import json
import math
import struct

import ymirland.api  # noqa: F401  (registers features)
from ymirland import overture
from ymirland.geography import overture_into
from ymirland.tasks import Task


def varint(v):
    out = bytearray()
    while True:
        b = v & 0x7F
        v >>= 7
        out.append(b | (0x80 if v else 0))
        if not v:
            return bytes(out)


def field(number, wire, payload):
    key = varint(number << 3 | wire)
    if wire == 0:
        return key + varint(payload)
    return key + varint(len(payload)) + payload


def zigzag(v):
    return (v << 1) ^ (v >> 31)


def ring_commands(ring):
    cmds, x, y = [], 0, 0
    for i, (px, py) in enumerate(ring):
        if i == 0:
            cmds.append(1 | 1 << 3)
        elif i == 1:
            cmds.append(2 | (len(ring)-1) << 3)
        cmds += [zigzag(px-x), zigzag(py-y)]
        x, y = px, py
    cmds.append(7 | 1 << 3)
    return cmds


def mvt(features, layer="building", extent=4096):
    keys, values, body = [], [], b""
    for props, rings in features:
        tags = []
        for k, v in props.items():
            if k not in keys:
                keys.append(k)
            if v not in values:
                values.append(v)
            tags += [keys.index(k), values.index(v)]
        geometry = [c for ring in rings for c in ring_commands(ring)]
        feature = (field(3, 0, 3) + field(2, 2, b"".join(varint(t) for t in tags)) +
                   field(4, 2, b"".join(varint(c) for c in geometry)))
        body += field(2, 2, feature)

    def value(v):
        if isinstance(v, bool):
            return field(7, 0, int(v))
        if isinstance(v, str):
            return field(1, 2, v.encode())
        if isinstance(v, float):
            return b"\x19" + struct.pack("<d", v)
        return field(4, 0, v)
    layer_bytes = (field(15, 0, 2) + field(1, 2, layer.encode()) + body +
                   b"".join(field(3, 2, k.encode()) for k in keys) + b"".join(field(4, 2, value(v)) for v in values) +
                   field(5, 0, extent))
    return field(3, 2, layer_bytes)


def archive(tiles, max_zoom):
    """PMTiles v3 bytes: gzip directories and tiles, one root directory."""
    data, entries = b"", []
    for tid in sorted(tiles):
        blob = gzip.compress(tiles[tid])
        entries.append((tid, len(data), len(blob)))
        data += blob
    n = len(entries)
    ids, last = [], 0
    for tid, _, _ in entries:
        ids.append(tid-last)
        last = tid
    raw = varint(n) + b"".join(varint(v) for v in ids) + b"".join(varint(1) for _ in entries) + \
        b"".join(varint(e[2]) for e in entries) + b"".join(varint(e[1]+1) for e in entries)
    root = gzip.compress(raw)
    head = bytearray(127)
    head[:7], head[7] = b"PMTiles", 3
    data_offset = 127 + len(root)
    struct.pack_into("<11Q", head, 8, 127, len(root), 0, 0, 0, 0, data_offset, len(data), n, n, n)
    head[97:102] = bytes([2, 2, 1, 0, max_zoom])
    file = bytes(head) + root + data
    return lambda offset, length: file[offset:offset+length]


def tile_xy(lat, lon, z):
    n = 1 << z
    fx = (lon+180)/360*n
    fy = (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
    return int(fx), int(fy), fx % 1, fy % 1


def test_tile_ids_follow_the_pmtiles_hilbert_order():
    assert overture.tile_id(0, 0, 0) == 0
    assert [overture.tile_id(1, x, y) for x, y in ((0, 0), (0, 1), (1, 1), (1, 0))] == [1, 2, 3, 4]
    assert overture.tile_id(2, 0, 0) == 5
    ids = {overture.tile_id(3, x, y) for x in range(8) for y in range(8)}
    assert ids == set(range(21, 85))


def fixture(tmp_path):
    z, lat, lon = 14, 52.52, 13.405
    x, y, fx, fy = tile_xy(lat, lon, z)
    px, py = int(fx*4096), int(fy*4096)
    square = lambda dx, dy, s=60: [(px+dx, py+dy), (px+dx+s, py+dy), (px+dx+s, py+dy+s), (px+dx, py+dy+s)]
    osm_source = json.dumps([{"dataset": "OpenStreetMap", "record_id": "w42@3"}])
    google = json.dumps([{"dataset": "Google Open Buildings", "record_id": "g1"}])
    tile = mvt([
        ({"id": "gers-osm", "height": 21.5, "num_floors": 6, "sources": osm_source, "@geometry_source": "OpenStreetMap",
          "subtype": "residential", "class": "apartments", "is_underground": False}, [square(0, 0)]),
        ({"id": "gers-new", "height": 9.0, "sources": google, "@geometry_source": "Google Open Buildings",
          "is_underground": False}, [square(200, 0)]),
        ({"id": "gers-dup", "sources": google, "@geometry_source": "Google Open Buildings",
          "is_underground": False}, [square(5, 5, 50)]),
        ({"id": "gers-cellar", "sources": google, "is_underground": True}, [square(400, 0)]),
    ])
    read = archive({overture.tile_id(z, x, y): tile}, z)
    lon0, lat0 = overture.lonlat(z, x, y, px, py, 4096)
    lon1, lat1 = overture.lonlat(z, x, y, px+60, py+60, 4096)
    osm = {"elements": [{"type": "way", "id": 42, "tags": {"building": "yes"},
                         "geometry": [{"lon": a, "lat": b} for a, b in
                                      ((lon0, lat0), (lon1, lat0), (lon1, lat1), (lon0, lat1), (lon0, lat0))]}]}

    class Ctx:
        def path(self, p):
            return tmp_path/p
    return Ctx(), read, osm, (lat-.002, lon-.002, lat+.002, lon+.002)


def test_reader_decodes_buildings_with_gers_ids_and_tags(tmp_path):
    ctx, read, _, box = fixture(tmp_path)
    found = overture.buildings(ctx, *box, read=read)
    ids = {e["id"]: e for e in found["elements"]}
    assert set(ids) == {"overture:gers-osm", "overture:gers-new", "overture:gers-dup"}  # underground left out
    osm = ids["overture:gers-osm"]
    assert osm["tags"] == {"building": "apartments", "height": "21.5", "building:levels": "6"}
    assert osm["overture"]["osm"] == [("way", 42)]
    assert ids["overture:gers-new"]["overture"]["datasets"] == ["Google Open Buildings"]
    ring = osm["geometry"]
    assert ring[0] == ring[-1] and len(ring) == 5
    side = (max(g["lon"] for g in ring)-min(g["lon"] for g in ring))*111320*math.cos(math.radians(52.52))
    assert abs(side - 60/4096*40075016.7/(1 << 14)*math.cos(math.radians(52.52))) < .5   # 60 tile units in metres


def test_merge_fills_osm_twins_adds_missing_and_never_doubles(tmp_path):
    ctx, read, osm, box = fixture(tmp_path)
    counts = overture.merge(osm, overture.buildings(ctx, *box, read=read))
    assert counts == {"added": 1, "enriched": 1, "skipped": 1}
    twin = osm["elements"][0]
    assert twin["tags"] == {"building": "yes", "height": "21.5", "building:levels": "6"}   # OSM tags kept
    added = [e for e in osm["elements"] if str(e["id"]).startswith("overture:")]
    assert [e["id"] for e in added] == ["overture:gers-new"]
    assert added[0]["tags"]["source"] == "Overture: Google Open Buildings" and "overture" not in added[0]


def test_overture_failure_never_breaks_the_extract(tmp_path):
    ctx, _, osm, box = fixture(tmp_path)

    def broken(offset, length):
        raise OSError("offline")
    assert overture_into(ctx, osm, *box, read=broken)["unavailable"] is True
    assert len(osm["elements"]) == 1
    too_big = overture_into(ctx, osm, box[0]-1, box[1]-1, box[2]+1, box[3]+1, read=fixture(tmp_path)[1])
    assert too_big["unavailable"] and "too large" in too_big["reason"]


def test_extract_merges_overture_buildings_into_city_json(tmp_path, monkeypatch):
    import io
    from PIL import Image
    from ymirland import geography
    from ymirland.features import Context
    from ymirland.home import Home
    _, read, osm, box = fixture(tmp_path)
    tile = io.BytesIO()
    Image.new("RGB", (256, 256), (128, 1, 0)).save(tile, format="PNG")

    def fetch(ctx, url, **kwargs):
        return json.dumps(osm).encode() if "overpass" in url else tile.getvalue()
    monkeypatch.setattr(geography, "fetch", fetch)
    home = Home(tmp_path/"home")
    home.ensure()
    result = geography.extract(Context(home), *box, zoom=12, vectors=True, buildings="osm+overture", overture_read=read)
    meta = result["metadata"]
    assert meta["overture"]["added"] == 1 and meta["overture"]["enriched"] == 1
    assert meta["sources"]["buildings"] == "osm+overture"
    assert any("Overture" in c for c in meta["credits"])
    ids = {b["id"]: b for b in result["city"]["buildings"]}
    assert "overture:gers-new" in ids and "osm:way/42" in ids
    assert abs(ids["osm:way/42"]["height"]-21.5) < 1e-6
    plain = geography.extract(Context(home), *box, zoom=12, vectors=True)
    assert "overture" not in plain["metadata"] and len(plain["city"]["buildings"]) == 1


def test_colours_and_materials_reach_city_json():
    tags = overture.building_tags({"class": "house", "facade_color": "#D9A441", "facade_material": "plaster",
                                   "roof_color": "#2E7D32", "roof_material": "metal"})
    assert tags["building:colour"] == "#D9A441" and tags["roof:material"] == "metal"
    from ymirland.city import building
    b = building(tags)
    assert (b["facade_color"], b["material"], b["roof_color"], b["roof_material"]) == ("#D9A441", "plaster", "#2E7D32", "metal")
    twin = {"elements": [{"type": "way", "id": 7, "tags": {"building": "yes", "roof:colour": "red"},
                          "geometry": [{"lon": 0, "lat": 0}, {"lon": 1, "lat": 0}, {"lon": 1, "lat": 1}, {"lon": 0, "lat": 0}]}]}
    item = {"type": "way", "id": "overture:x", "tags": tags, "geometry": [],
            "overture": {"id": "x", "osm": [("way", 7)], "datasets": ["OpenStreetMap"], "geometry_source": "OpenStreetMap"}}
    assert overture.merge(twin, {"elements": [item]})["enriched"] == 1
    assert twin["elements"][0]["tags"]["roof:colour"] == "red"   # OSM wins
    assert twin["elements"][0]["tags"]["building:material"] == "plaster"


def test_square_requests_stay_square_in_pixels(monkeypatch):
    import io
    from PIL import Image
    from ymirland import geography
    tile = io.BytesIO()
    Image.new("RGB", (256, 256), (128, 1, 0)).save(tile, format="PNG")
    monkeypatch.setattr(geography, "fetch", lambda ctx, url, **kw: tile.getvalue())
    # São Paulo box squared by the editor: 228 x 229 pixels before the fix.
    r = geography.extract(SimpleNamespace(task=Task()), -23.550000891936392, -46.68, -23.53199910794153, -46.660364, zoom=14)
    assert r["metadata"]["width"] == r["metadata"]["height"]
