"""Small, user-requested Web Mercator extracts. Fixed provider hosts, plus the ones the user adds (custom_sources.py)."""
import base64
import zipfile
import hashlib
import http.client
import json
import math
import ssl
import threading
import time
import zlib
from io import BytesIO
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image

from .features import FeatureError
from .terrain import encode, output

AGENT = "YmirLand/0.1 (https://forge.sims.dev.br/ymirland/)"
OVERPASS = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter"]
CREDIT = "Sentinel-2 cloudless by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016), CC BY 4.0 https://s2maps.eu"
LOCK = threading.Lock()  # guards KEY_LOCKS
KEY_LOCKS = {}  # one lock per cache entry: the same URL is never downloaded twice at once
POLITE = threading.Lock()  # Nominatim and Overpass: one request at a time, as their usage policies ask
WORKERS = 6  # parallel tile downloads
SHARE = threading.local()  # .workers: fewer of them in this thread, when many pieces come together
CACHE_LIMIT = 2 * 1024**3  # bytes of downloads kept in <home>/cache/geography; the oldest go first past it
PRUNE_EVERY = 64 * 1024**2  # bytes written between two size checks
_written = [0]


def _key_lock(key):
    with LOCK:
        return KEY_LOCKS.setdefault(key, threading.Lock())


def parallel(fn, items, task=None):
    """``[fn(item) for item in items]`` with up to WORKERS downloads at once, in order; the first error is raised.
    ``task``: counts the finished items there."""
    items = list(items)
    if task:
        work = fn

        def fn(item):
            task.check()
            out = work(item)
            task.tick()
            return out
    if len(items) < 2:
        return [fn(item) for item in items]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(min(WORKERS, getattr(SHARE, "workers", WORKERS), len(items))) as pool:
        return list(pool.map(fn, items))


class _NoLock:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


_NO_LOCK = _NoLock()


def cache_files(ctx):
    """The cached downloads, oldest first: ``[(path, bytes, mtime)]``."""
    folder = ctx.path("cache/geography")
    found = []
    for path in folder.glob("*") if folder.is_dir() else ():
        try:
            if path.is_file() and not path.name.endswith(".part"):
                stat = path.stat()
                found.append((path, stat.st_size, stat.st_mtime))
        except OSError:
            pass
    return sorted(found, key=lambda f: f[2])


def prune_cache(ctx, limit=None):
    """Delete the oldest downloads until the cache holds at most 90% of ``limit`` bytes (default CACHE_LIMIT).
    ``limit=0`` clears it."""
    limit = CACHE_LIMIT if limit is None else limit
    files = cache_files(ctx)
    total = sum(size for _, size, _ in files)
    target = limit * .9
    removed = freed = 0
    for path, size, _ in files:
        if total <= target and limit:
            break
        try:
            path.unlink()
        except OSError:
            continue
        total -= size
        removed += 1
        freed += size
    return {"files": len(files) - removed, "bytes": total, "removed": removed, "freed": freed, "limit": CACHE_LIMIT}


def fetch(ctx, url, body=None, ttl=604800, secret="", limit=8_000_000, timeout=25, patient=True,
          open_url=None):
    """GET or POST one provider URL through the app's cache. ``secret``: a key inside the URL, left out of the cache
    name and of any error message. ``patient=False``: a busy Overpass gets one retry (another source is waiting).
    ``open_url``: another opener, for addresses the user wrote (``custom_sources.guarded_open``)."""
    ctx.task.check()

    def checked(data):
        if "overpass" in url or "/api/0.6/" in url:
            payload = json.loads(data)
            if not isinstance(payload, dict) or "remark" in payload or not isinstance(payload.get("elements"), list):
                raise ValueError("Incomplete vector data")
        return data

    key = hashlib.sha256((url.replace(secret, "") if secret else url).encode() + (body or b"")).hexdigest()
    path = ctx.path("cache/geography/" + key)
    polite = "nominatim.openstreetmap.org" in url or "overpass" in url
    with _key_lock(key), (POLITE if polite else _NO_LOCK):
        try:
            fresh = time.time() - path.stat().st_mtime < ttl
        except OSError:  # not cached, or pruned just now
            fresh = False
        if fresh:
            try:
                return checked(path.read_bytes())
            except (ValueError, OSError):  # OSError: pruned just now
                pass
        path.parent.mkdir(exist_ok=True, parents=True)
        if "nominatim.openstreetmap.org" in url:
            ctx.task.wait(1.1)
        busy = "overpass" in url  # Overpass asks clients to back off when its queue is full
        for wait in ((3, 9, 27, None) if patient else (3, None)) if busy else (1, 3, None):
            try:
                with (open_url or urlopen)(Request(url, data=body, headers={"User-Agent": AGENT}), timeout=timeout) as response:
                    data = response.read(limit+1)
                break
            except HTTPError as e:
                if secret and e.code in (401, 403):
                    raise FeatureError(f"The provider refused the saved key (HTTP {e.code}). Test it in Preferences → API keys.", 400) from None
                if wait is None or e.code not in ((429, 502, 503, 504) if busy else (502, 503, 504)):
                    raise
                ctx.task.wait(wait)
            except (URLError, ConnectionError, ssl.SSLError) as e:  # a reset connection or TLS handshake is worth another try
                reason = getattr(e, "reason", e)
                if wait is None or not isinstance(reason, (ConnectionError, ssl.SSLError)):
                    raise
                ctx.task.wait(wait)
        if len(data) > limit:
            raise FeatureError("Response too large. Select a smaller area.")
        temporary = path.with_name(path.name + f".{threading.get_ident()}.part")
        temporary.write_bytes(checked(data))
        temporary.replace(path)  # readers of the cache never see half a file
    with LOCK:
        _written[0] += len(data)
        due = _written[0] >= PRUNE_EVERY
        if due:
            _written[0] = 0
    if due:
        prune_cache(ctx)
    return data


OSM_API = "https://api.openstreetmap.org/api/0.6/map.json"


def osm_api_elements(ctx, south, west, north, east):
    """Last-resort vectors from the OSM editing API, reshaped like Overpass ``out geom``.

    The API is meant for editors, so it is used only for small areas (at most 0.0025 square degrees) and cached a day.
    Ways and relation members get ``geometry`` from the returned nodes; members outside the box are dropped."""
    if (north-south)*(east-west) > 0.0025:
        raise FeatureError("Area too large for the OSM API fallback")
    data = json.loads(fetch(ctx, OSM_API + "?" + urlencode({"bbox": f"{west},{south},{east},{north}"}), ttl=86400))
    nodes = {e["id"]: e for e in data["elements"] if e.get("type") == "node"}
    ways = {}
    for e in data["elements"]:
        if e.get("type") == "way":
            points = [nodes[n] for n in e.get("nodes", []) if n in nodes]
            if len(points) >= 2:
                ways[e["id"]] = [{"lat": n["lat"], "lon": n["lon"]} for n in points]
    wanted = lambda e: any(k in VECTOR_KEYS for k in e.get("tags", {}))
    elements = []
    full = 0
    for e in data["elements"]:
        kind = e.get("type")
        if not wanted(e):
            continue
        if kind == "node":
            elements.append({k: e[k] for k in ("type", "id", "lat", "lon", "tags")})
        elif kind == "way" and e["id"] in ways:
            elements.append({"type": "way", "id": e["id"], "tags": e["tags"], "geometry": ways[e["id"]]})
        elif kind == "relation":
            if any(m.get("type") == "way" and m.get("ref") not in ways for m in e.get("members", [])) and full < 8:
                # Areas need closed rings: fetch the whole relation once (bounded count, cached).
                full += 1
                try:
                    whole = json.loads(fetch(ctx, f"https://api.openstreetmap.org/api/0.6/relation/{int(e['id'])}/full.json",
                                             ttl=86400))["elements"]
                    extra = {n["id"]: n for n in whole if n.get("type") == "node"}
                    for w in whole:
                        if w.get("type") == "way" and w["id"] not in ways:
                            pts = [extra[n] for n in w.get("nodes", []) if n in extra]
                            if len(pts) >= 2:
                                ways[w["id"]] = [{"lat": n["lat"], "lon": n["lon"]} for n in pts]
                except (OSError, ValueError, KeyError, FeatureError):
                    pass
            members = [{**m, "geometry": ways[m["ref"]]} for m in e.get("members", [])
                       if m.get("type") == "way" and m.get("ref") in ways]
            if members:
                elements.append({"type": "relation", "id": e["id"], "tags": e["tags"], "members": members})
    return {"elements": elements, "source": "osm-api-0.6"}


def search(ctx, query):
    url = "https://nominatim.openstreetmap.org/search?" + urlencode(
        {"q": query, "format": "jsonv2", "limit": 5})
    return {"places": json.loads(fetch(ctx, url)), "credit": "© OpenStreetMap contributors, ODbL"}


def tilexy(lat, lon, z):
    scale = 2**z
    return ((lon+180)/360*scale, (1-math.asinh(math.tan(math.radians(lat)))/math.pi)*scale/2)


def terrarium(rgb):
    r, g, b = np.asarray(rgb, dtype=np.float32).transpose(2, 0, 1)
    return r*256 + g + b/256 - 32768


def terrain_rgb(rgb):
    """Mapbox/MapTiler Terrain-RGB: metres = -10000 + (R*65536 + G*256 + B) * 0.1."""
    r, g, b = np.asarray(rgb, dtype=np.float64).transpose(2, 0, 1)
    return (-10000 + (r*65536 + g*256 + b)*0.1).astype(np.float32)


def shrink(heights, side=256):
    """A decoded height tile at ``side`` pixels (area average when larger)."""
    if heights.shape == (side, side):
        return heights
    return np.asarray(Image.fromarray(heights.astype(np.float32)).resize((side, side), Image.BOX), dtype=np.float32)


def absent_blocks(tags, shape):
    """The blocks a TIFF leaves out, offset and byte count 0, as ``(blocks, rows, columns)``: a map of blocks and their
    size. A server writes them where it has nothing. Pillow reads such a block from the start of the file, so the header
    would become heights. None without any."""
    offsets, counts = (tags.get(324), tags.get(325)) if tags.get(324) else (tags.get(273), tags.get(279))
    if not offsets or 0 not in offsets:
        return None
    height, width = shape
    across = int(tags.get(322) or width)
    down = int(tags.get(323) or tags.get(278) or height)
    grid = -(-height//down), -(-width//across)
    empty = np.array([offset == 0 and (not counts or counts[i] == 0) for i, offset in enumerate(offsets)][:grid[0]*grid[1]])
    return empty.reshape(grid), down, across


def spread(blocks, down, across, shape):
    """A map of blocks as a map of samples."""
    return np.repeat(np.repeat(blocks, down, axis=0), across, axis=1)[:shape[0], :shape[1]]


def at_sea(heights, absent, bad):
    """The samples of ``absent`` that are open water: most of the measured ground around each group of empty blocks lies
    at sea level. The rest was not measured, such as the far side of a border."""
    blocks, down, across = absent
    water = np.zeros_like(blocks)
    left = blocks.copy()
    level = np.abs(np.where(bad, np.inf, heights)) < 1
    while left.any():
        group = np.zeros_like(blocks)
        group[tuple(np.argwhere(left)[0])] = True
        while True:
            grown = group.copy()
            grown[1:] |= group[:-1]
            grown[:-1] |= group[1:]
            grown[:, 1:] |= group[:, :-1]
            grown[:, :-1] |= group[:, 1:]
            grown &= blocks
            if (grown == group).all():
                break
            group = grown
        left &= ~group
        inside = spread(group, down, across, heights.shape)
        rim = np.zeros_like(inside)
        rim[1:] |= inside[:-1]
        rim[:-1] |= inside[1:]
        rim[:, 1:] |= inside[:, :-1]
        rim[:, :-1] |= inside[:, 1:]
        rim &= ~bad
        water |= group & bool(rim.any() and level[rim].mean() > .5)
    return spread(water, down, across, heights.shape)


def near(mask, reach):
    """The samples within ``reach`` of ``mask``, itself included."""
    return box_blur(mask.astype(np.float32), reach) > 1e-6


def mixed_with_marker(heights, bad):
    """Shore samples that a server blended with its no-data marker (-99999 beside 1 m gives -9000, or -40 m): within two
    samples of a hole, below zero, and well under the measured ground next to them."""
    rim = near(bad, 2) & ~bad
    ground = ~bad & ~rim
    if not ground.any():
        return np.zeros_like(bad)
    weight = box_blur(ground.astype(np.float32), 3)
    around = np.where(weight > 1e-6, box_blur(np.where(ground, heights, 0), 3)/np.maximum(weight, 1e-6), 0)
    return rim & (heights < -1) & (around - heights > 5)


def geotiff_grid(data, fill=True):
    """Heights and the geographic box of a north-up GeoTIFF in EPSG:4326: ``(heights, west, north, dx, dy)``.

    Uses the tie point (33922) and pixel scale (33550) tags. No data (below -11000 m, above 9000 m or NaN, such as
    the +-3.4e38 markers lidar models leave under buildings, water and past borders) is filled from the valid ground
    around it (``fill_holes``). With ``fill=False`` it stays NaN, for a caller that mosaics several sources."""
    try:
        with Image.open(BytesIO(data)) as tif:
            tags = tif.tag_v2
            absent = absent_blocks(tags, (tif.height, tif.width))
            if absent and absent[0].all():
                raise FeatureError("The elevation source has no data for this area.")
            with np.errstate(invalid="ignore"):  # the header read as heights, taken out below
                heights = np.asarray(tif).astype(np.float32)
            tie, scale = tags.get(33922), tags.get(33550)
            nodata = tags.get(42113)
    except (OSError, ValueError, SyntaxError) as e:
        raise FeatureError(f"Could not read the elevation GeoTIFF ({e}).") from None
    if not tie or not scale or len(tie) < 6 or len(scale) < 2:
        raise FeatureError("The elevation GeoTIFF has no georeference.")
    if absent is not None:
        heights[spread(*absent, heights.shape)] = np.nan
    bad = ~((heights > -11000) & (heights < 9000))
    try:  # GDAL_NODATA, such as -9999
        bad |= heights == np.float32(str(nodata).strip("\x00 "))
    except (TypeError, ValueError):
        pass
    with np.errstate(invalid="ignore"):
        if (heights < -11000).any():
            bad |= mixed_with_marker(np.where(bad, 0, heights), bad)
    if bad.mean() > .98:
        raise FeatureError("The elevation source has no data for this area.")
    if absent is not None and fill:
        sea = at_sea(heights, absent, bad)
        heights[sea], bad[sea] = 0, False
    if not fill:
        heights[bad] = np.nan
    else:
        if bad.any():
            # From the rim of each hole alone: hills inland must not lift the sea off their coast.
            heights = np.where(bad, relax(fill_holes(heights, near(bad, 2) & ~bad), bad), heights)
        heights = destair(heights)
    west, north = float(tie[3]) - float(tie[0])*float(scale[0]), float(tie[4]) + float(tie[1])*float(scale[1])
    return heights, west, north, float(scale[0]), float(scale[1])


def resample_geographic(grid, lats, lons):
    """Bilinear samples of a geographic grid at the given row latitudes and column longitudes (pixel-is-area)."""
    heights, west, north, dx, dy = grid
    rows = np.clip((north - lats)/dy - .5, 0, heights.shape[0]-1)
    cols = np.clip((lons - west)/dx - .5, 0, heights.shape[1]-1)
    r0, c0 = np.floor(rows).astype(int), np.floor(cols).astype(int)
    r1, c1 = np.minimum(r0+1, heights.shape[0]-1), np.minimum(c0+1, heights.shape[1]-1)
    fr, fc = (rows-r0)[:, None], (cols-c0)[None, :]
    top = heights[r0][:, c0]*(1-fc) + heights[r0][:, c1]*fc
    bottom = heights[r1][:, c0]*(1-fc) + heights[r1][:, c1]*fc
    return (top*(1-fr) + bottom*fr).astype(np.float32)


def tile_lat(y, z):
    return math.degrees(math.atan(math.sinh(math.pi*(1-2*y/2**z))))


HALF_WORLD = 20037508.342789244  # metres from the centre of Web Mercator to its edge


def pixel_centres(zoom, left, top, width, height, side=256):
    """Latitudes of the rows and longitudes of the columns of a block of tiles with ``side`` pixels each."""
    scale = 2**zoom*side
    rows = np.arange(height*side) + top*side + .5
    return (np.degrees(np.arctan(np.sinh(np.pi*(1-2*rows/scale)))),
            (np.arange(width*side) + left*side + .5)/scale*360 - 180)


ELEVATION = {"terrarium": "Mapzen Terrain Tiles via AWS https://github.com/tilezen/joerd/blob/master/docs/attribution.md"}
IMAGERY_ZOOM = {"eox": 17, "sentinel2": 17, "maptiler": 20, "naip": 19, "pdok": 19, "ign_ortho": 19, "nrw_dop": 19, "bavaria_dop": 19,
                "geosampa": 19}
NAIP = "https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer/exportImage"
NAIP_CREDIT = "USDA National Agriculture Imagery Program (NAIP) through USGS The National Map, public domain https://www.usgs.gov/programs/national-geospatial-program/national-map"
ELEVATION_ZOOM = {"terrarium": 15, "maptiler": 14, "opentopography": 14, "copernicus": 14, "usgs3dep": 17, "ahn": 17, "ign": 17, "nrw": 17, "bavaria": 17}
AHN = "https://service.pdok.nl/rws/ahn/wcs/v1_0"
AHN_CREDIT = "Actueel Hoogtebestand Nederland (AHN) DTM 0.5 m through PDOK, CC0 https://www.ahn.nl"
IGN = "https://data.geopf.fr/wms-r"
IGN_CREDIT = "IGN RGE ALTI 1 m through the Géoplateforme, Licence Ouverte 2.0 https://geoservices.ign.fr/rgealti"
USGS_3DEP = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage"
USGS_CREDIT = "USGS 3D Elevation Program (3DEP), public domain https://www.usgs.gov/3d-elevation-program"
NRW = "https://www.wcs.nrw.de/geobasis/wcs_nw_dgm"
NRW_CREDIT = "Geobasis NRW, DGM1 (digital terrain model 1 m), dl-de/zero-2-0 https://www.opengeodata.nrw.de"
_EPSG4326 = "http://www.opengis.net/def/crs/EPSG/0/4326"
LIDAR = {  # source: (URL for west, south, east, north, columns, rows; credit; coverage)
    "usgs3dep": (lambda w, s, e, n, c, r: USGS_3DEP + "?" + urlencode(
        {"bbox": f"{w},{s},{e},{n}", "bboxSR": 4326, "imageSR": 4326, "size": f"{c},{r}", "format": "tiff",
         "pixelType": "F32", "interpolation": "RSP_BilinearInterpolation", "f": "image"}), USGS_CREDIT, "the United States"),
    "ahn": (lambda w, s, e, n, c, r: AHN + "?" + urlencode(
        [("service", "WCS"), ("request", "GetCoverage"), ("version", "2.0.1"), ("coverageId", "dtm_05m"),
         ("format", "image/tiff"), ("subsettingcrs", _EPSG4326), ("outputcrs", _EPSG4326),
         ("subset", f"Lat({s},{n})"), ("subset", f"Long({w},{e})"), ("scalesize", f"Long({c}),Lat({r})")]),
        AHN_CREDIT, "the Netherlands"),
    "nrw": (lambda w, s, e, n, c, r: NRW + "?" + urlencode(
        [("SERVICE", "WCS"), ("REQUEST", "GetCoverage"), ("VERSION", "2.0.1"), ("COVERAGEID", "nw_dgm"),
         ("FORMAT", "image/tiff"), ("SUBSETTINGCRS", _EPSG4326), ("OUTPUTCRS", _EPSG4326),
         ("SUBSET", f"Lat({s},{n})"), ("SUBSET", f"Long({w},{e})"), ("SCALESIZE", f"Long({c}),Lat({r})")]),
        NRW_CREDIT, "North Rhine-Westphalia"),
    "ign": (lambda w, s, e, n, c, r: IGN + "?" + urlencode(
        {"SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": "ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES",
         "STYLES": "", "CRS": "EPSG:4326", "BBOX": f"{s},{w},{n},{e}", "WIDTH": c, "HEIGHT": r,
         "FORMAT": "image/geotiff"}), IGN_CREDIT, "France"),
}
BAVARIA = "https://download1.bayernwolke.de/a/dgm/dgm1/{e}_{n}.tif"
BAVARIA_CREDIT = "Bayerische Vermessungsverwaltung, DGM1, CC BY 4.0 https://geodaten.bayern.de/opengeodata"


def utm(lat, lon, zone):
    """Easting and northing (m) on the GRS80/WGS84 ellipsoid, Krüger series (sub-millimetre within a zone)."""
    a, f, k0 = 6378137.0, 1/298.257222101, .9996
    n = f/(2-f)
    big = a/(1+n)*(1 + n**2/4 + n**4/64)
    alpha = (n/2 - 2*n**2/3 + 5*n**3/16, 13*n**2/48 - 3*n**3/5, 61*n**3/240)
    phi, lam = np.radians(lat), np.radians(lon) - np.radians(zone*6 - 183)
    e = 2*np.sqrt(n)/(1+n)
    t = np.sinh(np.arctanh(np.sin(phi)) - e*np.arctanh(e*np.sin(phi)))
    xi, eta = np.arctan2(t, np.cos(lam)), np.arctanh(np.sin(lam)/np.sqrt(1+t*t))
    east, north = eta.copy(), xi.copy()
    for j, al in enumerate(alpha, 1):
        east = east + al*np.cos(2*j*xi)*np.sinh(2*j*eta)
        north = north + al*np.sin(2*j*xi)*np.cosh(2*j*eta)
    return 500000 + k0*big*east, k0*big*north


LIDAR_NAMES = {"usgs3dep": "USGS 3DEP", "ahn": "AHN", "ign": "IGN RGE ALTI", "nrw": "DGM1 NRW"}



def _wms(base, layer):
    """GetMap in Web Mercator. ``mask=True`` asks for a transparent PNG: alpha 0 marks where the service has no photo."""
    return lambda w, s, e, n, size, mask=False: base + "?" + urlencode(
        {"SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": layer, "STYLES": "", "CRS": "EPSG:3857",
         "BBOX": f"{w},{s},{e},{n}", "WIDTH": size, "HEIGHT": size,
         **({"FORMAT": "image/png", "TRANSPARENT": "TRUE"} if mask else {"FORMAT": "image/jpeg"})})


ORTHO = {  # imagery: (URL for a Web Mercator box and side in pixels; credit; coverage)
    "naip": (lambda w, s, e, n, size: NAIP + "?" + urlencode(
        {"bbox": f"{w},{s},{e},{n}", "bboxSR": 3857, "imageSR": 3857, "size": f"{size},{size}", "format": "jpg",
         "f": "image"}), NAIP_CREDIT, "the United States"),
    "pdok": (_wms("https://service.pdok.nl/hwh/luchtfotorgb/wms/v1_0", "Actueel_orthoHR"),
             "Luchtfoto Beeldmateriaal Nederland through PDOK, CC BY 4.0 https://www.beeldmateriaal.nl", "the Netherlands"),
    "ign_ortho": (_wms(IGN, "HR.ORTHOIMAGERY.ORTHOPHOTOS"),
                  "IGN BD ORTHO through the Géoplateforme, Licence Ouverte 2.0 https://geoservices.ign.fr/bdortho", "France"),
    "nrw_dop": (_wms("https://www.wms.nrw.de/geobasis/wms_nw_dop", "nw_dop_rgb"),
                "Geobasis NRW, digital orthophotos (DOP), dl-de/zero-2-0 https://www.opengeodata.nrw.de",
                "North Rhine-Westphalia"),
    "bavaria_dop": (_wms("https://geoservices.bayern.de/od/wms/dop/v1/dop40", "by_dop40c"),
                    "Bayerische Vermessungsverwaltung, digital orthophotos (DOP40), CC BY 4.0 "
                    "https://geodaten.bayern.de/opengeodata", "Bavaria"),
    # Share-alike: whoever publishes something made from this photo keeps the licence and the credit.
    "geosampa": (_wms("https://raster.geosampa.prefeitura.sp.gov.br/geoserver/geoportal/wms", "ORTO_RGB_2020"),
                 "Prefeitura de São Paulo, GeoSampa, 2020 orthophoto, CC BY-SA 4.0 "
                 "https://geosampa.prefeitura.sp.gov.br", "the city of São Paulo"),
}
ORTHO_NAMES = {"naip": "NAIP", "pdok": "PDOK Luchtfoto", "ign_ortho": "IGN BD ORTHO", "nrw_dop": "NRW DOP",
               "bavaria_dop": "Bayern DOP", "geosampa": "GeoSampa"}
MASK_SIDE = 128


VECTOR_KEYS = ("highway", "building", "building:part", "waterway", "water", "landuse", "natural", "leisure",
               "railway", "bridge", "man_made", "barrier")


def overpass_budget(south, west, north, east):
    """(server seconds, byte limit): small areas keep 25 s and 8 MB; city districts (over ~600 m) get 90 s and 64 MB."""
    return (25, 8_000_000) if max(north-south, east-west) <= .006 else (90, 64_000_000)


def overpass_query(south, west, north, east):
    """Every feature the city importer needs, with full geometry. building:part carries per-part heights."""
    keys = "|".join(VECTOR_KEYS)
    seconds = overpass_budget(south, west, north, east)[0]
    return f'[out:json][timeout:{seconds}][bbox:{south},{west},{north},{east}];nwr[~"^({keys})$"~"."];out geom;'


def overture_into(ctx, data, south, west, north, east, read=None):
    """Merge Overture buildings into OSM ``data``. Never fails the extract: errors are reported in the result."""
    from . import overture
    try:
        found = overture.buildings(ctx, south, west, north, east, read=read)
    except (OSError, ValueError, KeyError) as e:
        return {"unavailable": True, "reason": str(e)[:200]}
    return {**overture.merge(data, found), "release": found["release"], "tiles": found["tiles"],
            "credit": overture.CREDIT}


def fill_holes(heights, valid):
    """Push-pull fill: holes take the weighted mean of valid samples at the first coarser level that has any.
    Lidar terrain models leave holes under buildings and water; this keeps the ground continuous across them."""
    if valid.all():
        return heights
    h, w = heights.shape
    if h < 2 and w < 2:
        return np.where(valid, heights, 0)
    ph, pw = h + h % 2, w + w % 2
    value = np.pad(np.where(valid, heights, 0), ((0, ph-h), (0, pw-w)))
    weight = np.pad(valid.astype(np.float32), ((0, ph-h), (0, pw-w)))
    total = value.reshape(ph//2, 2, pw//2, 2).sum(axis=(1, 3))
    count = weight.reshape(ph//2, 2, pw//2, 2).sum(axis=(1, 3))
    coarse = fill_holes(np.where(count > 0, total/np.maximum(count, 1), 0), count > 0)
    up = np.repeat(np.repeat(coarse, 2, axis=0), 2, axis=1)[:h, :w]
    return np.where(valid, heights, up).astype(heights.dtype)


MOST_ENLARGED = 16  # times: the coarsest model ``destair`` undoes


def plateaus(heights):
    """Samples on level ground wider than any enlarged sample could be: sea, lakes, and no-data painted flat."""
    level = np.zeros(heights.shape, np.float32)
    level[:-1, :-1] = (np.diff(heights, axis=0)[:, :-1] == 0) & (np.diff(heights, axis=1)[:-1] == 0)
    level[-1], level[:, -1] = level[-2], level[:, -2]
    radius = MOST_ENLARGED//2 + 1
    core = box_blur(level, radius) > 1 - 1e-6
    return box_blur(core.astype(np.float32), radius+1) > 1e-6


def destair(heights):
    """Undo repeated lines from a server's nearest-neighbour reprojection or enlargement: a row or column that mostly
    repeats the previous one renders as a terrace. Such lines are dropped, each kept line moves to the centre of its
    run, and the grid is rebuilt by linear interpolation between them. Grids without repeats are left alone.

    Level water repeats too, without being an enlargement: repeats count only on ground with relief."""
    if min(heights.shape) < 8:
        return heights
    relief = ~plateaus(heights)
    if relief.mean() < .001:
        return heights
    enlarged = []
    for axis in (0, 1):
        pairs = np.moveaxis(relief, axis, 0)
        pairs = pairs[1:] & pairs[:-1]
        same = np.mean(np.diff(np.moveaxis(heights, axis, 0), axis=0)[pairs] == 0) if pairs.any() else 0
        if .3 < same < .97:
            enlarged.append((axis, min(1/(1-same), MOST_ENLARGED)))
    for axis in (0, 1):
        lines, ground = np.moveaxis(heights, axis, 0), np.moveaxis(relief, axis, 0)
        pairs = ground[1:] & ground[:-1]
        repeated = ((lines[1:] == lines[:-1]) & pairs).sum(axis=1) > .6*np.maximum(pairs.sum(axis=1), 1)
        flat = np.ptp(lines, axis=0).max() == 0  # constant along this axis: nothing to undo
        if flat or repeated.mean() < .02:
            continue
        starts = np.flatnonzero(np.r_[True, ~repeated])
        ends = np.r_[starts[1:], len(lines)]
        centres = (starts + ends - 1) / 2
        values = lines[starts]
        positions = np.arange(len(lines))
        index = np.clip(np.searchsorted(centres, positions, side="right") - 1, 0, len(centres)-1)
        upper = np.minimum(index+1, len(centres)-1)
        span = np.maximum(centres[upper] - centres[index], 1e-6)
        t = np.clip((positions - centres[index]) / span, 0, 1)[:, None]
        heights = np.moveaxis(values[index]*(1-t) + values[upper]*t, 0, axis).astype(np.float32)
    # Partial repeats (a rotated source grid) and the creases between kept lines: a Gaussian as wide as the
    # enlargement, along each enlarged axis. The source holds no detail below that scale.
    for axis, factor in enlarged:
        sigma = .6*factor
        radius = int(3*sigma) + 1
        kernel = np.exp(-.5*(np.arange(-radius, radius+1)/sigma)**2).astype(np.float32)
        kernel /= kernel.sum()
        pad = [(0, 0), (0, 0)]
        pad[axis] = (radius, radius)
        padded = np.pad(heights, pad, mode="edge")
        out = np.zeros_like(heights, dtype=np.float32)
        n = heights.shape[axis]
        for i, weight in enumerate(kernel):
            out += weight*(padded[i:i+n] if axis == 0 else padded[:, i:i+n])
        heights = out
    return heights


def relax(heights, holes, steps=40):
    """Smooth filled holes toward a membrane over their rims, so a footprint leaves no blocky plateau."""
    if not holes.any():
        return heights
    rows, cols = np.nonzero(holes)
    top, left = max(rows.min()-1, 0), max(cols.min()-1, 0)
    window = heights[top:rows.max()+2, left:cols.max()+2].astype(np.float32)
    mask = holes[top:rows.max()+2, left:cols.max()+2]
    for _ in range(steps):
        padded = np.pad(window, 1, mode="edge")
        mean = (padded[:-2, 1:-1] + padded[2:, 1:-1] + padded[1:-1, :-2] + padded[1:-1, 2:]) / 4
        window = np.where(mask, mean, window)
    out = heights.copy()
    out[top:rows.max()+2, left:cols.max()+2] = window
    return out


def box_blur(values, radius):
    """Mean over a (2r+1)² square, edges clamped."""
    size = 2*radius + 1
    for axis in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[axis] = (radius+1, radius)
        total = np.cumsum(np.pad(values, pad, mode="edge"), axis=axis, dtype=np.float64)
        values = ((total[size:] - total[:-size]) if axis == 0 else (total[:, size:] - total[:, :-size])) / size
    return values.astype(np.float32)


def eox_url(z, x, y):
    return f"https://e.tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/GoogleMapsCompatible/{z}/{y}/{x}.jpg"


def tile_part(tile, shift, x, y, side):
    """The part of ``tile`` that its descendant (x, y), ``shift`` zooms deeper, covers, enlarged to ``side`` pixels."""
    w, h = tile.width/2**shift, tile.height/2**shift
    cx, cy = x % 2**shift, y % 2**shift
    return tile.resize((side, side), Image.BICUBIC, box=(cx*w, cy*h, (cx+1)*w, (cy+1)*h))


def eox_tile(ctx, zoom, x, y, side):
    """Sentinel-2 (EOX) for one Web Mercator tile at ``side`` pixels, from its children down to EOX's zoom 17, or from
    a part of its zoom 17 parent when ``zoom`` is deeper."""
    limit = IMAGERY_ZOOM["eox"]
    if zoom > limit:
        shift = zoom - limit
        with Image.open(BytesIO(fetch(ctx, eox_url(limit, x >> shift, y >> shift)))) as tile:
            return tile_part(tile.convert("RGB"), shift, x, y, side)
    step = max(0, min(limit - zoom, (side // 256).bit_length() - 1))
    part, count = side >> step, 1 << step
    out = Image.new("RGB", (side, side))
    for dx in range(count):
        for dy in range(count):
            cx, cy, z = (x << step) + dx, (y << step) + dy, zoom + step
            with Image.open(BytesIO(fetch(ctx, eox_url(z, cx, cy)))) as tile:
                out.paste(tile.convert("RGB").resize((part, part), Image.LANCZOS), (dx*part, dy*part))
    return out


def eox_wide(ctx, zoom, left, top, width, height, detail, coarser):
    """``(photo, credits)`` of a block of tiles from the ones ``coarser`` zoom levels above: the open sea has nothing to
    see, and a country has thousands of tiles of it."""
    side = 256*2**detail
    photo = Image.new("RGB", (width*side, height*side))
    z = min(zoom, IMAGERY_ZOOM["eox"]+coarser)-coarser
    shift = zoom-z
    parents = sorted({(x >> shift, y >> shift) for x in range(left, left+width) for y in range(top, top+height)})
    found = dict(zip(parents, parallel(lambda p: fetch(ctx, eox_url(z, *p)), parents)))
    for x in range(left, left+width):
        for y in range(top, top+height):
            with Image.open(BytesIO(found[x >> shift, y >> shift])) as tile:
                photo.paste(tile_part(tile.convert("RGB"), shift, x, y, side), ((x-left)*side, (y-top)*side))
    return photo, [CREDIT]


def cut_spikes(field, spacing):
    """Terrarium also has single samples up to 32,767 m high at a few shores. One or two samples in a row that stand far above all
    around them, steeper than any mountain, take the height beside them. ``spacing``: metres between samples."""
    if field.max() < 500:
        return field
    def window(h, best):  # three samples, one axis at a time
        h = best(best(h, np.pad(h, ((1, 0), (0, 0)), mode="edge")[:-1]), np.pad(h, ((0, 1), (0, 0)), mode="edge")[1:])
        return best(best(h, np.pad(h, ((0, 0), (1, 0)), mode="edge")[:, :-1]), np.pad(h, ((0, 0), (0, 1)), mode="edge")[:, 1:])
    level = window(window(field, np.minimum), np.maximum)
    false = field-level > max(500, 2*spacing)
    return np.where(false, level, field) if false.any() else field


def mend_tears(field, reach=5):
    """Terrarium has threads of samples thousands of metres deep where two surveys meet, mostly along a coast: the marker of
    "no data" of one of them, blended with the other. A pit narrower than ``2*reach`` samples and far below everything
    around it takes the height of its rim. Real ground below -100 m is wide: it stays."""
    if not (field < -100).any():
        return field
    def widest(h, best):  # over a square window, one axis at a time
        for axis in (0, 1):
            pad = [(reach, reach) if a == axis else (0, 0) for a in (0, 1)]
            line = np.pad(h, pad, mode="edge")
            h = line.take(range(field.shape[axis]), axis)
            for k in range(1, 2*reach+1):
                h = best(h, line.take(range(k, k+field.shape[axis]), axis))
        return h
    rim = widest(widest(field, np.maximum), np.minimum)
    torn = (field < -100) & (rim-field > np.maximum(100, np.abs(rim)/2))
    return np.where(torn, rim, field) if torn.any() else field


def clear_sea(ctx, field, zoom, left, top, width, height):
    """``(heights, credits)`` of a Terrarium block without the false land in its sea. Off a steep coast Terrarium
    changes to a sea floor of about 2 km a sample, and the land spreads into the water in square steps, over a hundred
    metres high at times. Copernicus has the sea at exactly 0: what Terrarium has above it there goes down to 0. Asked
    only where the block reaches the level of the sea."""
    if not (field.min() < 5 and field.max() > 5):
        return field, []
    from . import copernicus
    scale = 2**zoom*256
    rows = np.arange(height*256) + top*256 + .5
    lats = np.degrees(np.arctan(np.sinh(np.pi*(1-2*rows/scale))))
    lons = (np.arange(width*256) + left*256 + .5)/scale*360 - 180
    try:
        level, info = copernicus.heights(ctx, lats, lons)
    except (OSError, ValueError, FeatureError):
        return field, []  # the relief is still usable
    wrong = (np.abs(level) < .01) & (field > 0)
    return (np.where(wrong, 0, field), copernicus.credits(info)) if wrong.any() else (field, [])


def terrain_tiles(ctx, zoom, left, top, width, height, secret="", load=None, limit=None):
    """Terrarium (or MapTiler Terrain RGB with a key) heights for a block of Web Mercator tiles. Above Terrarium's
    zoom 15 the parent tiles are enlarged, for sources that fall back to it outside their coverage.
    ``load(z, x, y)`` with ``limit``: another service, 256 samples per tile or None where it has none (NaN here)."""
    limit = limit or ELEVATION_ZOOM["maptiler" if secret else "terrarium"]
    shift = max(zoom - limit, 0)
    z = zoom - shift
    out = np.zeros((height*256, width*256), np.float32)

    def parent(index):
        px, py = index
        if load:
            heights = load(z, px, py)
            if heights is None:
                return np.full((256 << shift,)*2, np.nan, np.float32)
            return (np.asarray(Image.fromarray(heights).resize((256 << shift,)*2, Image.Resampling.BICUBIC)) if shift
                    else heights)
        url = (f"https://api.maptiler.com/tiles/terrain-rgb-v2/{z}/{px}/{py}.webp?key={secret}" if secret else
               f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{px}/{py}.png")
        with Image.open(BytesIO((fetch(ctx, url, secret=secret) if secret else fetch(ctx, url)))) as tile:
            rgb = tile.convert("RGB")
        heights = shrink(terrain_rgb(rgb) if secret else terrarium(rgb))
        if shift:  # enlarge the whole parent once, so its children meet without seams
            heights = np.asarray(Image.fromarray(heights).resize((256 << shift,)*2, Image.Resampling.BICUBIC))
        return heights

    parents = sorted({(x >> shift, y >> shift) for x in range(left, left+width) for y in range(top, top+height)})
    ctx.task.step("elevation", len(parents))
    cache = dict(zip(parents, parallel(parent, parents, ctx.task)))
    for x in range(left, left+width):
        for y in range(top, top+height):
            px, py = x >> shift, y >> shift
            ox, oy = (x - (px << shift))*256, (y - (py << shift))*256
            out[(y-top)*256:(y-top+1)*256, (x-left)*256:(x-left+1)*256] = cache[px, py][oy:oy+256, ox:ox+256]
    if load:
        return out
    middle = math.atan(math.sinh(math.pi*(1-2*(top+height/2)/2**zoom)))
    return mend_tears(cut_spikes(out, 156543*math.cos(middle)/2**zoom))


# (south, west, north, east) boxes around each country or state: outside all of them a source has nothing; inside one it
# may still have nothing (the box of France holds parts of its neighbours).
UNITED_STATES = ((24, -125.5, 50, -66), (51, -180, 72, -129), (51, 172, 54, 180), (18, -161, 23, -154),
                 (17.5, -68, 19, -64), (13, 144, 21, 146.5), (-15, -171.5, -10.5, -168))
FRANCE = ((41, -5.5, 51.5, 10), (14, -63.5, 18.5, -60.5), (2, -55, 6, -51), (-21.6, 55, -20.7, 56),
          (-13.2, 44.9, -12.5, 45.4), (46.6, -56.6, 47.3, -56))
NETHERLANDS = ((50.7, 3, 53.8, 7.4),)
NORTH_RHINE = ((50.2, 5.7, 52.7, 9.6),)
BAVARIAN = ((47.1, 8.8, 50.7, 14),)
SAO_PAULO = ((-24.02, -46.83, -23.35, -46.36),)
COVERAGE = {"usgs3dep": UNITED_STATES, "naip": UNITED_STATES, "ahn": NETHERLANDS, "pdok": NETHERLANDS, "ign": FRANCE,
            "ign_ortho": FRANCE, "nrw": NORTH_RHINE, "nrw_dop": NORTH_RHINE, "bavaria": BAVARIAN, "bavaria_dop": BAVARIAN,
            "geosampa": SAO_PAULO}


def photo_text(photo, limit=5_900_000):
    """Base64 JPEG under the 6,000,000 characters a graph image may have. A sharp photo of a dense city passes it at the
    usual quality, so quality goes down first, and size only when that is not enough."""
    for quality in (92, 85, 78, 70):
        buffer = BytesIO()
        photo.save(buffer, "JPEG", quality=quality)
        if buffer.tell()*4/3 < limit:
            return base64.b64encode(buffer.getvalue()).decode("ascii")
    return photo_text(photo.resize((photo.width*3//4, photo.height*3//4), Image.LANCZOS), limit)


def area_sources(ctx, south, west, north, east):
    if not (-90 <= south < north <= 90 and -180 <= west < east <= 180):
        raise FeatureError("Invalid bounds. Split areas crossing the antimeridian.")
    from . import keys
    saved = {k["provider"]: k["source"] != "none" for k in keys.describe(ctx)}

    def listed(zooms):
        out = []
        for name, zoom in zooms.items():
            boxes = COVERAGE.get(name)
            out.append({"id": name, "worldwide": boxes is None, "max_zoom": zoom, "needs_key": name in saved,
                        "key_saved": saved.get(name, False),
                        "possible": boxes is None or any(s < north and n > south and w < east and e > west
                                                         for s, w, n, e in boxes)})
        return out

    from . import custom_sources
    own = {kind: [{"id": s["id"], "name": s["name"], "custom": True, "worldwide": False, "max_zoom": s["max_zoom"],
                   "needs_key": False, "key_saved": s["has_key"], "possible": True}
                  for s in custom_sources.describe(ctx, kind)] for kind in custom_sources.KINDS}
    return {"elevation": listed(ELEVATION_ZOOM)+own["elevation"], "imagery": listed(IMAGERY_ZOOM)+own["imagery"]}


def _elevation(ctx, elevation, zoom, left, top, width, height):
    """``(heights, credits)`` of one source over a block of tiles."""
    from . import custom_sources, keys
    task = ctx.task
    task.step("elevation")
    credits = []
    # Elevation: one float mosaic over the tile frame, 256 samples per tile at ``zoom``.
    mosaic = np.zeros((height*256, width*256), np.float32)
    if custom_sources.is_custom(elevation):
        source = custom_sources.get(ctx, elevation, "elevation")
        own = custom_sources.heights(ctx, source, zoom, left, top, width, height)
        missing = np.isnan(own)
        if missing.all():
            raise FeatureError(f"{source['name']} has no heights for this area.")
        credits.append(source["credit"])
        if missing.any():
            # Past its coverage: Terrarium, reached over the last 8 pixels inside so the seam is not a cliff.
            weight = np.clip(2*box_blur((~missing).astype(np.float32), 8) - 1, 0, 1)
            own = np.where(missing, 0, own)*weight + terrain_tiles(ctx, zoom, left, top, width, height)*(1-weight)
            credits.append(ELEVATION["terrarium"])
        mosaic[:] = own
    elif elevation in LIDAR:
        # National lidar models without a key: one float GeoTIFF over the tile frame in EPSG:4326, resampled to Web
        # Mercator. No data under buildings and water, or past the border, is filled from the ground around it.
        url, credit, region = LIDAR[elevation]
        tl, br = tile_lat(top, zoom), tile_lat(top+height, zoom)
        tw, te = left/2**zoom*360-180, (left+width)/2**zoom*360-180
        try:
            grid = geotiff_grid(fetch(ctx, url(tw, br, te, tl, width*256, height*256), limit=24_000_000, timeout=60))
        except HTTPError as e:
            if e.code != 400:  # WCS servers answer 400 for a box outside their coverage
                raise
            raise FeatureError(f"{LIDAR_NAMES[elevation]} covers {region} only, and this area has no data.") from None
        except FeatureError:
            raise FeatureError(f"{LIDAR_NAMES[elevation]} covers {region} only, and this area has no data.") from None
        scale = 2**zoom*256
        rows = np.arange(height*256) + top*256 + .5
        lats = np.degrees(np.arctan(np.sinh(np.pi*(1-2*rows/scale))))
        lons = (np.arange(width*256) + left*256 + .5)/scale*360 - 180
        mosaic[:] = resample_geographic(grid, lats, lons)
        credits.append(credit)
    elif elevation == "bavaria":
        # Bavarian DGM1: 1 km GeoTIFF tiles in UTM 32 (EPSG:25832), no key. Sampled at each Web Mercator pixel.
        scale = 2**zoom*256
        rows = np.arange(height*256) + top*256 + .5
        lats = np.degrees(np.arctan(np.sinh(np.pi*(1-2*rows/scale))))
        lons = (np.arange(width*256) + left*256 + .5)/scale*360 - 180
        ue, un = utm(lats[:, None], lons[None, :], 32)
        e0, e1 = int(ue.min()//1000), int(ue.max()//1000)
        n0, n1 = int(un.min()//1000), int(un.max()//1000)
        if (e1-e0+1)*(n1-n0+1) > 25:
            raise FeatureError("Area too large for the Bavarian DGM1 (25 km² of tiles). Raise the zoom or select less.")
        block = np.full(((n1-n0+1)*1000, (e1-e0+1)*1000), np.nan, np.float32)
        def load(index):
            try:
                return geotiff_grid(fetch(ctx, BAVARIA.format(e=index[0], n=index[1]), limit=24_000_000, timeout=60),
                                    fill=False)[0]
            except HTTPError as error:
                if error.code != 404:  # 404: no tile, outside Bavaria
                    raise
            except FeatureError:
                pass
            return None

        indices = [(te, tn) for te in range(e0, e1+1) for tn in range(n0, n1+1)]
        task.step("elevation", len(indices))
        for (te, tn), tile in zip(indices, parallel(load, indices, task)):
            if tile is None:
                continue
            if tile.shape != (1000, 1000):
                tile = np.asarray(Image.fromarray(tile).resize((1000, 1000), Image.Resampling.BILINEAR))
            r = (n1-tn)*1000
            block[r:r+1000, (te-e0)*1000:(te-e0+1)*1000] = tile
        missing = np.isnan(block)
        if missing.all():
            raise FeatureError("DGM1 Bavaria covers Bavaria only, and this area has no data.")
        x = np.clip(ue - e0*1000 - .5, 0, block.shape[1]-1.001)
        y = np.clip((n1+1)*1000 - un - .5, 0, block.shape[0]-1.001)
        x0, y0 = x.astype(int), y.astype(int)
        u, v = x - x0, y - y0

        def sample(grid):
            return (grid[y0, x0]*(1-u)*(1-v) + grid[y0, x0+1]*u*(1-v)
                    + grid[y0+1, x0]*(1-u)*v + grid[y0+1, x0+1]*u*v)

        outside = np.zeros(mosaic.shape, bool)
        if missing.any():
            block = relax(fill_holes(np.nan_to_num(block), ~missing), missing)
            outside = sample(missing.astype(np.float32)) > 0
        if outside.any():
            # Across the border (Austria, Czechia, other Länder) DGM1 has no tiles: Terrarium there, with the DGM1
            # weight feathered over 16 pixels inside Bavaria so the seam doesn't show as a cliff.
            weight = box_blur((~outside).astype(np.float32), 8) * ~outside
            coarse = terrain_tiles(ctx, zoom, left, top, width, height)
            mosaic[:] = sample(block)*weight + coarse*(1-weight)
            credits.append(ELEVATION["terrarium"])
        else:
            mosaic[:] = sample(block)
        credits.append(BAVARIA_CREDIT)
    elif elevation == "copernicus":
        # Copernicus DEM GLO-30 (GLO-90 where 30 m is not released) from the public AWS buckets, no key.
        from . import copernicus
        scale = 2**zoom*256
        rows = np.arange(height*256) + top*256 + .5
        lats = np.degrees(np.arctan(np.sinh(np.pi*(1-2*rows/scale))))
        lons = (np.arange(width*256) + left*256 + .5)/scale*360 - 180
        try:
            mosaic[:], info = copernicus.heights(ctx, lats, lons)
        except (OSError, ValueError) as e:
            raise FeatureError(f"Could not read the Copernicus DEM ({str(e)[:200]}).", 500) from None
        credits.extend(copernicus.credits(info))
    elif elevation == "opentopography":
        secret = keys.get(ctx, "opentopography")
        tl, br = tile_lat(top, zoom), tile_lat(top+height, zoom)
        tw, te = left/2**zoom*360-180, (left+width)/2**zoom*360-180
        pad = 2/3600
        if (tl-br+2*pad)*(te-tw+2*pad)*3600**2 > 3_000_000:
            raise FeatureError("Area too large for OpenTopography at 30 m. Raise the zoom or select less.")
        query = {"demtype": "COP30", "south": br-pad, "north": tl+pad, "west": tw-pad, "east": te+pad,
                 "outputFormat": "GTiff", "API_Key": secret}
        grid = geotiff_grid(fetch(ctx, "https://portal.opentopography.org/API/globaldem?" + urlencode(query),
                                  secret=secret, limit=16_000_000))
        scale = 2**zoom*256
        rows = np.arange(height*256) + top*256 + .5
        lats = np.degrees(np.arctan(np.sinh(np.pi*(1-2*rows/scale))))
        lons = (np.arange(width*256) + left*256 + .5)/scale*360 - 180
        mosaic[:] = resample_geographic(grid, lats, lons)
        credits.append(keys.PROVIDERS["opentopography"]["credit"])
    else:
        secret = keys.get(ctx, "maptiler") if elevation == "maptiler" else ""
        mosaic[:] = terrain_tiles(ctx, zoom, left, top, width, height, secret)
        credits.append(keys.PROVIDERS["maptiler"]["credit"] if secret else ELEVATION["terrarium"])
        if not secret:
            mosaic[:], more = clear_sea(ctx, mosaic, zoom, left, top, width, height)
            credits.extend(more)
    return mosaic, credits


def _imagery(ctx, imagery, zoom, left, top, width, height, imagery_detail, reserve=False, files=None):
    """``(photo, credits)`` of one source over a block of tiles, 256 * 2**imagery_detail pixels per tile.
    ``reserve``: it stands in for another source, so it gives less detail instead of refusing too many tiles.
    ``files``: a dict that gets the JPEG files the photo is made of, by (column, row), when it is nothing but them."""
    from . import custom_sources, keys
    task = ctx.task
    credits = []
    own = custom_sources.get(ctx, imagery, "imagery") if custom_sources.is_custom(imagery) else None
    wms, read = None, fetch
    if own and own["service"] == "wms":
        wms, read = custom_sources.ortho(ctx, own)
    elif not own:
        wms = ORTHO.get(imagery)
    task.step("imagery")
    # Imagery: 256 * 2**imagery_detail pixels per elevation tile, from tiles at the zoom that gives at least that.
    side = 256 * 2**imagery_detail
    if wms:
        # Public aerial photos (NAIP, PDOK, IGN, NRW, Bavaria, São Paulo), no key. One request per elevation tile, in Web Mercator.
        url, credit, region = wms
        photo = Image.new("RGB", (width*side, height*side))
        half, span = HALF_WORLD, 2*HALF_WORLD/2**zoom
        def tile_photo(index):
            x, y = index
            w, n = -half + x*span, half - y*span
            with Image.open(BytesIO(read(ctx, url(w, n-span, w+span, n, side), limit=24_000_000, timeout=60))) as tile:
                piece = tile.convert("RGB")
            if piece.size != (side, side):
                piece = piece.resize((side, side), Image.LANCZOS)
            pixels = np.asarray(piece)
            flat = pixels.std() < 2  # outside coverage: one flat colour (black or white)
            # Past a border the WMS paints pure white or black. Snow can be white too, so where such pixels are
            # common the service's own transparency mask decides; those pixels come from Sentinel-2 (EOX).
            level = pixels.sum(axis=2)
            cover, patched = None, False
            if flat:
                cover = np.zeros((side, side), np.float32)
            elif imagery != "naip" and np.mean((level == 0) | (level == 765)) > .005:
                try:
                    with Image.open(BytesIO(read(ctx, url(w, n-span, w+span, n, MASK_SIDE, mask=True)))) as m:
                        alpha = m.convert("RGBA").getchannel("A")
                    coarse = np.asarray(alpha.resize((side, side), Image.BILINEAR), np.float32)/255
                    # The mask is coarse: it finds the border band, and inside it each photo pixel that is not
                    # near-white or near-black stays, so the edge follows the photo without a white fringe.
                    blank = (level >= 735) | (level <= 30)
                    cover = np.where(coarse >= .999, 1, np.where((coarse > 0) & ~blank, 1, 0)).astype(np.float32)
                except (OSError, FeatureError):
                    cover = None
            if cover is not None and cover.min() < .99:
                fill = np.asarray(eox_tile(ctx, zoom, x, y, side), np.float32)
                pixels = (pixels*cover[..., None] + fill*(1-cover[..., None])).astype(np.uint8)
                piece, patched = Image.fromarray(pixels), True
            return piece, flat, patched

        indices = [(x, y) for x in range(left, left+width) for y in range(top, top+height)]
        empty = patched = 0
        task.step("imagery", len(indices))
        for (x, y), (piece, flat, fixed) in zip(indices, parallel(tile_photo, indices, task)):
            photo.paste(piece, ((x-left)*side, (y-top)*side))
            empty += flat
            patched += fixed
        if empty == width*height:
            raise FeatureError(f"{own["name"] if own else ORTHO_NAMES[imagery]} covers {region} only, and this area has no photos.")
        credits.insert(0, credit)
        if patched:
            credits.insert(1, CREDIT)
        return photo, credits
    if imagery == "sentinel2":
        from . import sentinel
        try:
            pixels, info = sentinel.photo(ctx, *pixel_centres(zoom, left, top, width, height, side))
        except (KeyError, zlib.error) as e:
            raise ValueError(f"Unexpected Sentinel-2 answer ({e!r})") from None
        return Image.fromarray(pixels), [sentinel.CREDIT.format(years=", ".join(info["years"]))]
    # Tiles: EOX, MapTiler with a key, or the user's own service.
    secret = keys.get(ctx, "maptiler") if imagery == "maptiler" else ""
    native = own.get("tile_px", 256) if own else 512 if secret else 256
    step = max(0, imagery_detail - (1 if native >= 512 else 0))
    limit = own["max_zoom"] if own else IMAGERY_ZOOM[imagery]
    step = max(0, min(step, limit-zoom))  # past the service's last zoom its tiles are enlarged
    shift = max(0, zoom-limit)
    while reserve and step and width*height*4**step > 64:
        step -= 1
    z = zoom + step - shift
    count = width*height*4**step
    if count > 64:
        raise TooMuch(f"{count} image tiles needed (maximum 64). Lower the image detail or the area.")
    photo = Image.new("RGB", (width*side, height*side))
    part = side >> step
    own_secret = custom_sources.secret_of(own) if own else ""

    def source_tile(x, y):
        if own:
            return custom_sources.tile(ctx, own, z, x, y, own_secret)
        url = (f"https://api.maptiler.com/tiles/satellite-v2/{z}/{x}/{y}.jpg?key={secret}" if secret else
               eox_url(z, x, y))
        data = fetch(ctx, url, secret=secret) if secret else fetch(ctx, url)
        with Image.open(BytesIO(data)) as tile:
            if files is not None and not shift and tile.format == "JPEG" and tile.size == (part, part):
                files[x-left*2**step, y-top*2**step] = data
            return tile.convert("RGB")

    def image_tile(index):
        """(the piece or None, where the service has it: a mask, or None for everywhere)"""
        x, y = index
        tile = source_tile(x >> shift, y >> shift)
        if tile is None:
            return None, None
        piece = tile.convert("RGB")
        piece = (tile_part(piece, shift, x, y, part) if shift else
                 piece if piece.size == (part, part) else piece.resize((part, part), Image.LANCZOS))
        alpha = tile.convert("RGBA").getchannel("A") if own else None
        if alpha is None or alpha.getextrema()[0] > 252:
            return piece, None
        alpha = tile_part(alpha, shift, x, y, part) if shift else alpha.resize((part, part), Image.BILINEAR)
        return (piece, alpha) if alpha.getextrema()[1] else (None, None)

    indices = [(x, y) for x in range(left*2**step, (left+width)*2**step)
               for y in range(top*2**step, (top+height)*2**step)]
    task.step("imagery", len(indices))
    found = parallel(image_tile, indices, task)
    if all(piece is None for piece, _ in found):
        raise FeatureError(f"{own['name']} has no image for this area.")
    gaps = [index for index, (piece, mask) in zip(indices, found) if piece is None or mask]
    # Sentinel-2 where the user's service has nothing, from one tile each: past zoom 14 it has no more detail.
    deeper = max(0, zoom+step-14)

    def base(index):
        x, y = index
        return tile_part(eox_tile(ctx, zoom+step-deeper, x >> deeper, y >> deeper, 256), deeper, x, y, part)
    bases = dict(zip(gaps, parallel(base, gaps)))
    for (x, y), (piece, mask) in zip(indices, found):
        at = ((x-left*2**step)*part, (y-top*2**step)*part)
        if (x, y) in bases:
            photo.paste(bases[x, y], at)
        if piece is not None:
            photo.paste(piece, at, mask)
    if own:
        return photo, [own["credit"], *([CREDIT] if gaps else [])]
    return photo, [keys.PROVIDERS["maptiler"]["credit"] if secret else CREDIT]


class TooMuch(FeatureError):
    """The request asks for too much of its main source: the user corrects it, no other source hides it."""


SOURCE_ERRORS = (OSError, ValueError, KeyError, http.client.HTTPException, FeatureError)


def first_answer(kind, names, load):
    """``(id, load(id), failures)`` of the first source in ``names`` that works. Sources never mix. With one source its
    own error is raised; with several, one error that names them all."""
    failures, names = [], list(dict.fromkeys(names))
    for name in names:
        try:
            return name, load(name), failures
        except SOURCE_ERRORS as e:
            said = str(getattr(e, "reason", "") or e or type(e).__name__)[:200]
            if len(names) == 1 or (isinstance(e, TooMuch) and name == names[0]):
                if isinstance(e, (URLError, TimeoutError, http.client.HTTPException)) and not isinstance(e, HTTPError):
                    raise FeatureError(f"{name} did not answer: {said}", 502) from None
                raise
            failures.append({"source": name, "error": said})
    raise FeatureError(f"No {kind} source answered. " + " ".join(f"{f['source']}: {f['error']}" for f in failures), 502)


def _limit(ctx, kind, name):
    """The deepest zoom of a source, or an error for an id that does not exist."""
    from . import custom_sources
    if custom_sources.is_custom(name):
        return custom_sources.get(ctx, name, kind)["max_zoom"]
    zooms = ELEVATION_ZOOM if kind == "elevation" else IMAGERY_ZOOM
    if name not in zooms:
        raise FeatureError(f"Unknown {kind} source {name!r}. Known: {', '.join(zooms)}, or custom:<id> from list_sources.")
    return zooms[name]


def relief_check(ctx, mosaic, zoom, left, top, width, height):
    """How the heights of a source compare with Terrarium over the same area, at a coarse zoom that needs at most four
    tiles. ``differs`` is for a person to read before trusting the relief: a blurred or broken answer looks fine alone."""
    shift = max(0, zoom - ELEVATION_ZOOM["terrarium"])
    while ((left+width-1 >> shift) - (left >> shift) + 1)*((top+height-1 >> shift) - (top >> shift) + 1) > 4:
        shift += 1
    if shift > 6:
        return None
    x0, y0 = left >> shift, top >> shift
    reference = terrain_tiles(ctx, zoom-shift, x0, y0, (left+width-1 >> shift)-x0+1, (top+height-1 >> shift)-y0+1)
    side = 2**shift
    own = mosaic.reshape(mosaic.shape[0]//side, side, mosaic.shape[1]//side, side).mean(axis=(1, 3))
    x, y = (left - (x0 << shift))*256 >> shift, (top - (y0 << shift))*256 >> shift
    reference = reference[y:y+own.shape[0], x:x+own.shape[1]]
    # The sea says nothing about the relief: Terrarium has its floor there, other sources its surface.
    ground = (reference > 2) | (np.abs(own) > 2)
    reference = np.where((reference < 0) & (own > -2) & (own < 2), own, reference)
    if min(own.shape) < 16 or ground.sum() < 256:
        return None
    metres = 156543.03392*math.cos(math.radians(tile_lat(top+height/2, zoom)))/2**(zoom-shift)

    def slope(field):
        return float(np.degrees(np.arctan(np.hypot(*np.gradient(field, metres))))[ground].mean())

    peaks = [float(np.percentile(field[ground], 99.9)) for field in (own, reference)]
    slopes = [slope(own), slope(reference)]
    span = float(np.ptp(np.percentile(reference[ground], (.1, 99.9))))
    apart = float(np.percentile(np.abs(own-reference)[ground], 95))
    smooth = slopes[0]/max(slopes[1], 1e-6)
    differs = (abs(peaks[0]-peaks[1]) > max(80, .15*span) or apart > max(40, .15*span)
               or slopes[1] > 3 and not .65 < smooth < 1.6)
    return {"reference": "terrarium", "differs": bool(differs), "top_m": round(peaks[0], 1),
            "reference_top_m": round(peaks[1], 1), "slope_deg": round(slopes[0], 2),
            "reference_slope_deg": round(slopes[1], 2), "apart_p95_m": round(apart, 1)}


def without_buildings(ctx, elevation, tiles, field, data, unit, result):
    """``field`` with the hills made by tall buildings taken off, and ``result`` brought in line with it."""
    from . import bare_ground
    meta = result["metadata"]
    try:
        if not bare_ground.holds_buildings(ctx, elevation, *tiles):
            return field
    except (OSError, ValueError) as e:  # not knowing the survey is no reason to touch the ground or lose the area
        meta["bare_ground"] = {"unavailable": (str(e) or type(e).__name__)[:200]}
        return field
    field, report = bare_ground.clean(field, data, meta, unit)
    if report:
        meta["bare_ground"] = report
        result.update(output(field))
        meta.update(min_m=result["min_m"], max_m=result["max_m"])
    return field


def length(xyz):
    """Metres of a line of ``[x, y, z, x, y, z, ...]``, seen from above."""
    points = np.asarray(xyz, float).reshape(-1, 3)
    return float(np.hypot(*np.diff(points[:, [0, 2]], axis=0).T).sum())


def land_into(ctx, result, field, photo, unit, most=2049):
    """The land classes of a square area, as ``result["land"]`` (PNG) and ``metadata["land"]``."""
    from . import landcover
    if field.shape[0] != field.shape[1]:
        raise FeatureError("The land classes need a square area.")
    meta = result["metadata"]
    found = landcover.classes(ctx, meta["zoom"], *meta["pixel_origin"], field, photo, unit,
                              landcover.side_for(len(field)*unit, most), on=meta.get("local"))
    buffer = BytesIO()
    Image.fromarray(landcover.picture(found)).save(buffer, format="PNG", optimize=True)
    result["land"] = base64.b64encode(buffer.getvalue()).decode("ascii")
    meta["land"] = landcover.legend(len(found)) | {"percent": landcover.shares(found)}


def extract(ctx, south, west, north, east, zoom=12, vectors=False, fallback=True, forest_spacing=0,
            elevation="terrarium", imagery="eox", imagery_detail=0, buildings="osm", overture_read=None,
            vector_sources=("osm", "overture"), photo_trees=False, elevation_fallbacks=(), imagery_fallbacks=(),
            bare_ground=True, compare_relief=False, land=False):
    """``elevation_fallbacks``, ``imagery_fallbacks``: sources asked in order when the main one fails. Empty here, so a
    script that measures one source never gets another; the ``extract_area`` feature has its own defaults.
    ``compare_relief``: another source than Terrarium is compared with it (``relief_check`` in the metadata).
    ``land``: also a picture of what covers the ground (``landcover``)."""
    if not (-85.051128 <= south < north <= 85.051128 and -180 <= west < east <= 180):
        raise FeatureError("Invalid bounds. Split areas crossing the antimeridian.")
    if vectors and max(north-south, east-west) > 0.1:
        raise FeatureError("Reduce vector bounds to 0.1 degrees or less.")
    x0, y0 = tilexy(north, west, zoom)
    x1, y1 = tilexy(south, east, zoom)
    left, top = math.floor(x0), math.floor(y0)
    width, height = math.ceil(x1)-left, math.ceil(y1)-top
    if width*height > 16:
        raise FeatureError("Maximum 16 tile pairs. Reduce zoom or area.")
    box = tuple(round(v*256) for v in (x0-left, y0-top, x1-left, y1-top))
    if abs((x1-x0)-(y1-y0))*256 < 1.5 and box[2]-box[0] != box[3]-box[1]:
        # A square request (the editor squares areas) must stay square after snapping to pixels, or the Unity city
        # importer rejects the frame as cropped.
        side = round(((x1-x0)+(y1-y0))*128)
        bx = min(box[0], width*256-side)
        by = min(box[1], height*256-side)
        box = (bx, by, bx+side, by+side)
    if min(box[2]-box[0], box[3]-box[1]) < 2:
        raise FeatureError("Area below two pixels. Increase zoom or area.")
    from . import custom_sources
    for kind, names in (("elevation", elevation_fallbacks), ("imagery", imagery_fallbacks)):
        for name in names:
            _limit(ctx, kind, name)  # an unknown id is a mistake in the request, not a source that failed
    deepest = _limit(ctx, "elevation", elevation)
    if zoom > deepest:
        raise FeatureError(f"Zoom {zoom} is above {deepest} for {elevation} elevation.")
    deepest = _limit(ctx, "imagery", imagery)
    if zoom + imagery_detail > deepest and not custom_sources.is_custom(imagery):
        raise FeatureError(f"Image zoom {zoom+imagery_detail} is above {deepest} for {imagery}. Lower the detail.")
    task = ctx.task
    task.plan("elevation", "imagery", *(["vectors", "city"] if vectors else []), *(["land"] if land else []), "package")
    frame = (zoom, left, top, width, height)
    # Elevation: one float mosaic over the tile frame, 256 samples per tile at ``zoom``.
    elevation, (mosaic, credits), relief_failures = first_answer(
        "elevation", [elevation, *elevation_fallbacks], lambda name: _elevation(ctx, name, *frame))
    compared = None
    if compare_relief and elevation != "terrarium":
        try:
            compared = relief_check(ctx, mosaic, *frame)
        except SOURCE_ERRORS:  # a second opinion that did not come is no reason to lose the area
            pass
    # Imagery: 256 * 2**imagery_detail pixels per elevation tile, from tiles at the zoom that gives at least that.
    asked = imagery
    imagery, (photo, photo_credits), photo_failures = first_answer(
        "imagery", [imagery, *imagery_fallbacks], lambda name: _imagery(ctx, name, *frame, imagery_detail, name != asked))
    credits = photo_credits + credits
    own = [custom_sources.get(ctx, name) for name in (elevation, imagery) if custom_sources.is_custom(name)]
    aerial = imagery in ORTHO or (custom_sources.is_custom(imagery) and own[-1]["max_zoom"] >= 18)
    field = mosaic[box[1]:box[3], box[0]:box[2]]
    result = output(field)
    factor = 2**imagery_detail
    photo = photo.crop(tuple(v*factor for v in box))
    result["texture"] = photo_text(photo)
    result["metadata"] = {"requested_bbox_4326": [south, west, north, east], "crs": "EPSG:3857",
                          "zoom": zoom, "pixel_origin": [left*256+box[0], top*256+box[1]],
                          "width": field.shape[1], "height": field.shape[0],
                          "min_m": result["min_m"], "max_m": result["max_m"],
                          "sources": {"elevation": elevation, "imagery": imagery, "imagery_detail": imagery_detail},
                          "credits": [*dict.fromkeys(c for c in credits if c),
                                      *(["https://creativecommons.org/licenses/by/4.0/"] if imagery == "eox" else []),
                                      "© OpenStreetMap contributors https://www.openstreetmap.org/copyright ODbL"]}
    tiles, unit = frame, 156543.03392*math.cos(math.radians((north+south)/2))/2**zoom
    if own:
        result["metadata"]["custom_sources"] = [custom_sources.summary(source) for source in own]
    if compared:
        result["metadata"]["relief_check"] = compared
    if relief_failures:
        result["metadata"]["elevation_failures"] = relief_failures
    if photo_failures:
        result["metadata"]["imagery_failures"] = photo_failures
    frame = [zoom,*result["metadata"]["pixel_origin"],field.shape[1],field.shape[0]]
    result["metadata"]["frame_id"] = hashlib.sha256(json.dumps(frame).encode()).hexdigest()
    if vectors:
        from . import vector_sources as registry
        failures = []
        for source, endpoint, load in registry.attempts(ctx, (south, west, north, east), vector_sources, fallback):
            task.step("vectors")
            try:
                data = load()
                if "remark" in data or "elements" not in data:
                    raise ValueError("Incomplete response")
                if buildings == "osm+overture" and source == "osm":
                    merged = overture_into(ctx, data, south, west, north, east, overture_read)
                    result["metadata"]["overture"] = merged
                    result["metadata"]["sources"]["buildings"] = buildings
                    if merged.get("added") or merged.get("enriched"):
                        result["metadata"]["credits"].append(merged["credit"])
                task.step("city")
                if bare_ground:
                    field = without_buildings(ctx, elevation, tiles, field, data, unit, result)
                from .city import derive
                result["city"] = derive(data,result["metadata"],field,forest_spacing,
                                        photo if aerial else None,  # Sentinel-2 is too coarse for roofs
                                        photo_trees)
                if source == "overture":
                    from .overture_query import describe
                    describe(data, result)
                result["vectors"] = data
                result["metadata"]["vector_source"] = endpoint
                result["metadata"]["sources"]["vectors"] = source
                break
            except (OSError, ValueError, KeyError, FeatureError) as e:
                failures.append({"source": source, "endpoint": endpoint, "error": (str(e) or type(e).__name__)[:200]})
        else:
            result["metadata"]["vectors_unavailable"] = True
        if failures:
            result["metadata"]["vector_failures"] = failures
    if land:
        task.step("land")
        try:
            land_into(ctx, result, field, np.asarray(photo.convert("RGB")), unit)
            if "city" in result:
                from .landcover import gaps
                city, side = result["city"], len(field)*unit/1000
                missing = gaps(result["metadata"]["land"]["percent"], side*side, sum(length(r["xyz"]) for r in city["roads"])/1000,
                               trees=len(city["vegetation"]["instances"]))
                if missing:
                    result["metadata"]["map_gaps"] = missing
        except SOURCE_ERRORS as e:
            result["metadata"]["land_unavailable"] = (str(e) or type(e).__name__)[:200]
    task.step("package")
    package = BytesIO()
    with zipfile.ZipFile(package, "w") as archive:
        for key in ("png", "texture"):
            archive.writestr("height.png" if key == "png" else "texture.jpg", base64.b64decode(result[key]))
        archive.writestr("metadata.json", json.dumps(result["metadata"], indent=2, ensure_ascii=False))
        if "vectors" in result:
            archive.writestr("city.json",json.dumps(result["city"],ensure_ascii=False,separators=(",",":"),allow_nan=False))
            archive.writestr("osm.json", json.dumps(result["vectors"], ensure_ascii=False))
        if "land" in result:
            archive.writestr("land.png", base64.b64decode(result["land"]))
    result["bundle"] = base64.b64encode(package.getvalue()).decode("ascii")
    return result
