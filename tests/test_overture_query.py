"""Overture through DuckDB: local GeoParquet files built here stand in for the public bucket (no network)."""
import io
import json
from urllib.error import HTTPError

import duckdb
import pytest
from PIL import Image

import ymirland.api  # noqa: F401  (registers features)
from ymirland import geography, overture, overture_query as query, vector_sources
from ymirland.city import derive
from ymirland.features import Context
from ymirland.home import Home

SOUTH, WEST, NORTH, EAST = -23.551, -46.671, -23.549, -46.669
BOX = (SOUTH, WEST, NORTH, EAST)
LAT, LON = -23.55, -46.67


def square(x, y, side=.0002, hole=False):
    ring = lambda x0, y0, s: f"({x0} {y0},{x0+s} {y0},{x0+s} {y0+s},{x0} {y0+s},{x0} {y0})"  # noqa: E731
    inner = "," + ring(x+side/4, y+side/4, side/2) if hole else ""
    return f"POLYGON({ring(x, y, side)}{inner})"


def bbox(wkt):
    import shapely
    w, s, e, n = shapely.from_wkt(wkt).bounds
    return {"xmin": w, "ymin": s, "xmax": e, "ymax": n}


def literal(value):
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        return "'" + value.replace("'", "''") + "'"
    if isinstance(value, list):
        return "[" + ",".join(literal(v) for v in value) + "]"
    return "{" + ",".join(f"'{k}':{literal(v)}" for k, v in value.items()) + "}"


def parquet(path, columns, rows):
    """One GeoParquet-like file: ``columns`` is {name: SQL type}, rows are dicts with a WKT ``geometry``."""
    con = duckdb.connect()
    con.execute("CREATE TABLE t(" + ", ".join(f'"{k}" {v}' for k, v in columns.items()) +
                ", geometry GEOMETRY, bbox STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE))")
    for row in rows:
        values = []
        for name, kind in columns.items():
            value = row.get(name)
            if kind.startswith("MAP") and value is not None:
                values.append("MAP {" + ",".join(f"{literal(k)}:{literal(v)}" for k, v in value.items()) + "}")
            else:
                values.append(f"CAST({literal(value)} AS {kind})")
        values += [f"{literal(row['geometry'])}::GEOMETRY", literal(bbox(row["geometry"]))]
        con.execute(f"INSERT INTO t VALUES ({', '.join(values)})")
    con.execute(f"COPY t TO '{path.as_posix()}' (FORMAT parquet)")
    con.close()


NAMES = 'STRUCT("primary" VARCHAR)'
SOURCES = "STRUCT(dataset VARCHAR, record_id VARCHAR)[]"
BUILDING = {"id": "VARCHAR", "names": NAMES, "height": "DOUBLE", "min_height": "DOUBLE", "num_floors": "INTEGER",
            "min_floor": "INTEGER", "is_underground": "BOOLEAN", "roof_shape": "VARCHAR", "roof_height": "DOUBLE",
            "roof_color": "VARCHAR", "roof_material": "VARCHAR", "facade_color": "VARCHAR",
            "facade_material": "VARCHAR", "sources": SOURCES, "class": "VARCHAR", "subtype": "VARCHAR"}
RULE = "STRUCT(\"value\" {}, \"between\" DOUBLE[])[]"
WHEN = ('"when" STRUCT(during VARCHAR, heading VARCHAR, "using" VARCHAR[], recognized VARCHAR[], "mode" VARCHAR[], '
        'vehicle STRUCT(dimension VARCHAR, comparison VARCHAR, "value" DOUBLE, unit VARCHAR)[])')
SEGMENT = {"id": "VARCHAR", "names": NAMES, "subtype": "VARCHAR", "class": "VARCHAR", "subclass": "VARCHAR",
           "subclass_rules": RULE.format("VARCHAR"), "road_surface": RULE.format("VARCHAR"),
           "road_flags": 'STRUCT("values" VARCHAR[], "between" DOUBLE[])[]', "width_rules": RULE.format("DOUBLE"),
           "level_rules": RULE.format("INTEGER"),
           "access_restrictions": f'STRUCT(access_type VARCHAR, {WHEN}, "between" DOUBLE[])[]',
           "speed_limits": 'STRUCT(max_speed STRUCT("value" INTEGER, unit VARCHAR), '
                           f'is_max_speed_variable BOOLEAN, {WHEN}, "between" DOUBLE[])[]',
           "routes": 'STRUCT(name VARCHAR, network VARCHAR, ref VARCHAR, symbol VARCHAR, wikidata VARCHAR, "between" DOUBLE[])[]'}
BASE = {"id": "VARCHAR", "names": NAMES, "subtype": "VARCHAR", "class": "VARCHAR",
        "source_tags": "MAP(VARCHAR, VARCHAR)"}


def release_files(tmp_path):
    """One file per type, as the STAC index would list them."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    google = [{"dataset": "Google Open Buildings", "record_id": "g1"}]
    data = {
        "building": (BUILDING, [
            {"id": "tower", "names": {"primary": "Torre"}, "height": 30.0, "num_floors": 10, "class": "apartments",
             "subtype": "residential", "sources": google, "geometry": square(LON, LAT, hole=True)},
            {"id": "cellar", "is_underground": True, "geometry": square(LON+.0004, LAT)},
            {"id": "far", "geometry": square(LON+1, LAT)}]),
        "building_part": (BUILDING, [
            {"id": "part", "height": 12.0, "min_floor": 1, "geometry": square(LON, LAT, .00004)}]),
        "segment": (SEGMENT, [
            {"id": "avenue", "names": {"primary": "Avenida"}, "subtype": "road", "class": "primary",
             "road_flags": [{"values": ["is_bridge"], "between": [.25, .5]}],
             "level_rules": [{"value": 1, "between": [.25, .5]}], "width_rules": [{"value": 9.0, "between": None}],
             "geometry": f"LINESTRING({LON-.0008} {LAT+.0004},{LON+.0008} {LAT+.0004})"},
            {"id": "metro", "subtype": "rail", "class": "subway",
             "geometry": f"LINESTRING({LON} {LAT-.0004},{LON+.0004} {LAT-.0004})"},
            {"id": "ferry", "subtype": "water", "geometry": f"LINESTRING({LON} {LAT},{LON+.0004} {LAT})"}]),
        "water": (BASE, [
            {"id": "pool", "subtype": "human_made", "class": "swimming_pool",
             "source_tags": {"leisure": "swimming_pool"}, "geometry": square(LON-.0006, LAT-.0006)},
            {"id": "lake", "subtype": "lake", "class": "lake", "geometry": square(LON+.0005, LAT+.0006)}]),
        "land": (BASE, [
            {"id": "ipe", "subtype": "tree", "class": "tree", "source_tags": {"natural": "tree", "genus": "Handroanthus"},
             "geometry": f"POINT({LON-.0002} {LAT-.0002})"}]),
        "land_use": (BASE, [
            {"id": "square", "names": {"primary": "Praça"}, "subtype": "park", "class": "park",
             "geometry": square(LON-.0008, LAT+.0006)}]),
    }
    out = {}
    for kind, (columns, rows) in data.items():
        out[kind] = [str(tmp_path / f"{kind}.parquet")]
        parquet(tmp_path / f"{kind}.parquet", columns, rows)
    return out


@pytest.fixture
def source(tmp_path, monkeypatch):
    files = release_files(tmp_path / "bucket")
    calls = {"release": 0, "files": 0}

    def latest(ctx):
        calls["release"] += 1
        return "2026-01-01.0"

    def listed(ctx, release, *box):
        calls["files"] += 1
        return files
    monkeypatch.setattr(overture, "latest_release", latest)
    monkeypatch.setattr(query, "files", listed)
    home = Home(tmp_path / "home")
    home.ensure()
    return Context(home), files, calls


def test_vectors_have_the_shape_and_tags_city_reads(source):
    ctx, _, _ = source
    data = query.vectors(ctx, *BOX)
    by_id = {e["id"]: e for e in data["elements"]}
    assert "overture:far" not in by_id and "overture:cellar" not in by_id and "overture:ferry" not in by_id
    tower = by_id["overture:tower"]
    assert tower["type"] == "relation" and [m["role"] for m in tower["members"]] == ["outer", "inner"]
    assert tower["tags"]["building"] == "apartments" and tower["tags"]["building:levels"] == "10"
    assert tower["tags"]["height"] == "30.0" and tower["tags"]["name"] == "Torre"
    assert tower["tags"]["source"] == "Overture: Google Open Buildings"
    part = by_id["overture:part"]["tags"]
    assert part["building:part"] == "yes" and part["building:min_level"] == "1" and "building" not in part
    pieces = [e for e in data["elements"] if e["id"].startswith("overture:avenue")]
    assert [e["tags"].get("bridge") for e in pieces] == [None, "yes", None]
    assert [e["tags"].get("layer") for e in pieces] == [None, "1", None]
    assert all(e["tags"]["highway"] == "primary" and e["tags"]["width"] == "9" for e in pieces)
    lengths = [abs(e["geometry"][-1]["lon"]-e["geometry"][0]["lon"]) for e in pieces]
    assert lengths == pytest.approx([.0004, .0004, .0008], abs=1e-6)
    assert by_id["overture:metro"]["tags"] == {"railway": "subway"}
    assert by_id["overture:pool"]["tags"] == {"leisure": "swimming_pool"}  # OSM tags, not a lake
    assert by_id["overture:lake"]["tags"] == {"natural": "water", "water": "lake"}
    assert by_id["overture:ipe"]["type"] == "node" and by_id["overture:ipe"]["tags"]["genus"] == "Handroanthus"
    assert by_id["overture:square"]["tags"] == {"leisure": "park", "name": "Praça"}
    assert data["counts"]["building"] == 2 and data["release"] == "2026-01-01.0" and data["cached"] is False


def test_derive_builds_the_city_from_overture(source):
    ctx, _, _ = source
    import numpy as np
    zoom = 17
    x, y = geography.tilexy(NORTH, WEST, zoom)
    meta = {"requested_bbox_4326": [SOUTH, WEST, NORTH, EAST], "zoom": zoom, "pixel_origin": [x*256, y*256],
            "credits": ["a", "b", "c"]}
    city = derive(query.vectors(ctx, *BOX), meta, np.zeros((200, 200), np.float32))
    assert city["skipped"] == 0
    assert {b["id"] for b in city["buildings"]} == {"overture:tower", "overture:part"}
    assert [r["bridge"] for r in city["roads"] if r["id"].startswith("overture:avenue")] == [False, True, False]
    assert [w.get("kind") for w in city["water"]] == ["lake"]
    assert [a["kind"] for a in city["landuse"]] == ["park"]
    assert [t["leaf"] for t in city["vegetation"]["instances"]] == ["broadleaved"]


def test_direction_and_speed_of_a_segment():
    row = {"subtype": "road", "class": "primary",
           "access_restrictions": [{"access_type": "denied", "when": {"heading": "backward"}, "between": [0, .5]},
                                   {"access_type": "denied", "when": {"heading": "forward", "mode": ["bicycle"]}}],
           "speed_limits": [{"max_speed": {"value": 30, "unit": "mph"}, "when": None},
                            {"max_speed": {"value": 10, "unit": "km/h"}, "when": {"during": "Mo-Fr 07:00-09:00"}}]}
    assert query.segment_tags(row, .25) == {"highway": "primary", "oneway": "yes", "maxspeed": "30 mph"}
    assert "oneway" not in query.segment_tags(row, .75)


def test_road_numbers_come_from_the_routes():
    row = {"subtype": "road", "class": "trunk", "name": "Rodovia",
           "routes": [{"ref": "BR-116", "network": "BR", "between": None}, {"ref": "BR-116", "network": "BR:SP"},
                      {"ref": "SP-070", "between": [0, .5]}, {"ref": None, "name": "Scenic route"}]}
    assert query.segment_tags(row, .25) == {"highway": "trunk", "name": "Rodovia", "ref": "BR-116;SP-070"}
    assert query.segment_tags(row, .75)["ref"] == "BR-116"
    row = {"subtype": "road", "class": "motorway", "routes": [{"ref": "1", "network": "US:I"}, {"ref": "61", "network": "US:HI"}]}
    assert query.segment_tags(row, .5)["ref"] == "I 1;HI 61"


def test_the_same_area_again_needs_no_network(source, monkeypatch):
    ctx, _, calls = source
    first = query.vectors(ctx, *BOX)

    def offline(*args, **kwargs):
        raise AssertionError("network used")
    monkeypatch.setattr(overture, "latest_release", offline)
    monkeypatch.setattr(query, "files", offline)
    monkeypatch.setattr(query, "_connect", offline)
    again = query.vectors(ctx, *BOX)
    assert again["cached"] is True and again["elements"] == first["elements"] and calls == {"release": 1, "files": 1}
    assert geography.cache_files(ctx)  # counted and cleared with the other downloads
    geography.prune_cache(ctx, 0)
    with pytest.raises(query.Unavailable, match="network used"):
        query.vectors(ctx, *BOX)


def test_a_failed_type_caches_nothing(source):
    ctx, files, calls = source
    good = files["water"]
    files["water"] = [str(ctx.path("missing.parquet"))]
    with pytest.raises(query.Unavailable):
        query.vectors(ctx, *BOX)
    assert not geography.cache_files(ctx)
    files["water"] = good
    assert query.vectors(ctx, *BOX)["cached"] is False and calls["files"] == 2


def test_files_come_from_the_release_index(tmp_path, monkeypatch):
    con = duckdb.connect()
    path = tmp_path / "collections.parquet"
    href = lambda name, host=query.DATA_HOST: {"aws": {"href": f"{host}us-west-2.amazonaws.com/{name}"}}  # noqa: E731
    inside = {"xmin": -47.0, "ymin": -24.0, "xmax": -46.0, "ymax": -23.0}
    rows = [("building", href("near"), inside), ("building", href("away"), inside | {"xmin": 10, "xmax": 11}),
            ("segment", href("road"), inside), ("place", href("shop"), inside),
            ("water", href("x", "https://elsewhere.example/"), inside)]
    con.execute("CREATE TABLE t(collection VARCHAR, assets STRUCT(aws STRUCT(href VARCHAR)), "
                "bbox STRUCT(xmin DOUBLE, ymin DOUBLE, xmax DOUBLE, ymax DOUBLE))")
    for collection, assets, box in rows:
        con.execute(f"INSERT INTO t VALUES ({literal(collection)}, {literal(assets)}, {literal(box)})")
    con.execute(f"COPY t TO '{path.as_posix()}' (FORMAT parquet)")
    con.close()
    asked = []

    def fetch(ctx, url, **kwargs):
        asked.append(url)
        return path.read_bytes()
    monkeypatch.setattr(geography, "fetch", fetch)
    home = Home(tmp_path / "home")
    home.ensure()
    found = query.files(Context(home), "2026-01-01.0", *BOX)
    assert [u.rsplit("/", 1)[1] for u in found["building"]] == ["near"]
    assert [u.rsplit("/", 1)[1] for u in found["segment"]] == ["road"]
    assert found["water"] == [] and "place" not in found  # other hosts and unused types are ignored
    query.files(Context(home), "2026-01-01.0", *BOX)
    assert asked == ["https://stac.overturemaps.org/2026-01-01.0/collections.parquet"]


def tiles(overpass):
    tile = io.BytesIO()
    Image.new("RGB", (256, 256), (128, 1, 0)).save(tile, format="PNG")
    asked = []

    def fetch(ctx, url, **kwargs):
        asked.append(url)
        if "overpass" in url or "/api/0.6/" in url:
            if overpass is None:
                raise OSError("Overpass blocked")
            return json.dumps(overpass).encode()
        return tile.getvalue()
    return fetch, asked


def test_extract_with_overture_never_asks_overpass(source, monkeypatch):
    ctx, _, _ = source
    fetch, asked = tiles(None)
    monkeypatch.setattr(geography, "fetch", fetch)
    for order in (["overture"], ["overture", "osm"]):
        result = geography.extract(ctx, *BOX, zoom=14, vectors=True, vector_sources=order, buildings="osm+overture")
        meta = result["metadata"]
        assert meta["vector_source"] == "overture" and "vectors_unavailable" not in meta
        assert meta["overture"]["release"] == "2026-01-01.0"
        assert any("Overture" in c for c in meta["credits"])
        assert any("Overture" in a["text"] for a in result["city"]["attribution"])
        assert result["city"]["buildings"] and result["city"]["roads"]
    assert not [u for u in asked if "overpass" in u or "openstreetmap.org" in u]


def test_overture_falls_back_to_overpass_without_mixing(source, monkeypatch):
    ctx, files, _ = source
    files["building"] = [str(ctx.path("missing.parquet"))]
    osm = {"elements": [{"type": "way", "id": 5, "tags": {"highway": "residential"},
                         "geometry": [{"lat": LAT, "lon": LON}, {"lat": LAT, "lon": LON+.0005}]}]}
    fetch, _ = tiles(osm)
    monkeypatch.setattr(geography, "fetch", fetch)
    meta = geography.extract(ctx, *BOX, zoom=14, vectors=True, vector_sources=["overture", "osm"])
    assert "overpass" in meta["metadata"]["vector_source"] and meta["metadata"]["sources"]["vectors"] == "osm"
    assert [f["source"] for f in meta["metadata"]["vector_failures"]] == ["overture"]
    assert "Overture query failed" in meta["metadata"]["vector_failures"][0]["error"]
    assert [r["id"] for r in meta["city"]["roads"]] == ["osm:way/5"]
    only = geography.extract(ctx, *BOX, zoom=14, vectors=True, vector_sources=["overture"])["metadata"]
    assert only["vectors_unavailable"] is True and only["vector_failures"]


def test_default_is_overpass_with_overture_in_reserve(source, monkeypatch):
    ctx, _, calls = source
    osm = {"elements": [{"type": "way", "id": 5, "tags": {"highway": "residential", "lanes": "4"},
                         "geometry": [{"lat": LAT, "lon": LON}, {"lat": LAT, "lon": LON+.0005}]}]}
    fetch, _ = tiles(osm)
    monkeypatch.setattr(geography, "fetch", fetch)
    plain = geography.extract(ctx, *BOX, zoom=14, vectors=True)
    assert plain["metadata"]["sources"]["vectors"] == "osm" and "vector_failures" not in plain["metadata"]
    assert plain["city"]["roads"][0]["width"] == 13 and not calls["files"]  # Overture was not asked

    fetch, asked = tiles(None)
    monkeypatch.setattr(geography, "fetch", fetch)
    meta = geography.extract(ctx, *BOX, zoom=14, vectors=True, buildings="osm+overture")["metadata"]
    assert meta["vector_source"] == "overture" and "vectors_unavailable" not in meta
    assert {f["source"] for f in meta["vector_failures"]} == {"osm"}
    assert [u for u in asked if "overpass" in u] and "buildings" not in meta["sources"]

    calls["files"] = 0
    geography.prune_cache(ctx, 0)
    alone = geography.extract(ctx, *BOX, zoom=14, vectors=True, vector_sources=["osm"])["metadata"]
    assert alone["vectors_unavailable"] is True and not calls["files"]  # no fallback: Overture stays unasked


def test_order_is_followed_and_only_a_source_with_a_reserve_is_hurried(monkeypatch):
    seen = []
    monkeypatch.setitem(vector_sources.SOURCES, "third", lambda area: seen.append(area) or [("x", None), ("y", None)])
    names = [a[0] for a in vector_sources.attempts(None, BOX, ["third", "overture", "third"])]
    assert names == ["third", "third", "overture"] and seen[0].reserve is True
    list(vector_sources.attempts(None, BOX, ["third"]))
    assert seen[1].reserve is False


@pytest.mark.parametrize("patient,waits", [(True, [3, 9, 27]), (False, [3])])
def test_a_busy_overpass_is_retried_less_with_a_reserve(source, monkeypatch, patient, waits):
    ctx, _, _ = source
    slept = []

    def busy(*args, **kwargs):
        raise HTTPError("u", 504, "busy", {}, None)
    monkeypatch.setattr(geography, "urlopen", busy)
    monkeypatch.setattr(ctx.task, "wait", slept.append)
    with pytest.raises(HTTPError):
        geography.fetch(ctx, geography.OVERPASS[0], patient=patient)
    assert slept == waits


def test_a_silent_overpass_gets_a_shared_time_limit_when_another_source_waits(monkeypatch):
    """Over about 600 m: 60 s for one server and 90 s for both with a source in reserve, 105 s each without one."""
    from ymirland import vector_sources
    clock, limits = [0.], []

    def silent(ctx, url, ttl=0, limit=0, timeout=25, patient=True):
        limits.append(timeout)
        clock[0] += timeout
        raise TimeoutError("timed out")
    monkeypatch.setattr(geography, "fetch", silent)
    monkeypatch.setattr(vector_sources.time, "monotonic", lambda: clock[0])

    def spend(names):
        limits.clear()
        for source, endpoint, load in vector_sources.attempts(None, (-23.55, -46.68, -23.532, -46.66), names):
            if endpoint in geography.OVERPASS:
                with pytest.raises(TimeoutError):
                    load()
        return list(limits)
    assert spend(["osm", "overture"]) == [60, 30]
    assert spend(["osm"]) == [105, 105]
