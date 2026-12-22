"""World imagery at 10 m from single Sentinel-2 scenes in a public AWS bucket, without a key.

EOX serves a finished cloudless mosaic; this module reads the scenes themselves, from another provider, so one can stand
in for the other. Earth Search (a STAC index by Element 84) lists the scenes over the area, least cloudy first. Each has
a true colour image (``TCI.tif``) as a Cloud Optimized GeoTIFF in UTM: 8-bit RGB, deflate, horizontal predictor, with
overviews. Only the header and the blocks an area needs are read (the range reader is the one of ``copernicus.py``).
Scenes with a high sun come first, so mountains are not white and valleys not black with winter. Where a scene has no
data, the next one fills in. A single scene can hold a small cloud or haze a mosaic would not.
"""
import json
import urllib.request
import zlib
from urllib.error import HTTPError

import numpy as np

from . import region_cache
from .copernicus import HEADER, _ifds, read_range
from .features import FeatureError

SEARCH = "https://earth-search.aws.element84.com/v1/search"
BUCKET = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
SINCE = "2021-01-01T00:00:00Z"
CREDIT = ("Contains modified Copernicus Sentinel data {years}, Sentinel-2 L2A scenes by Element 84 on AWS "
          "https://registry.opendata.aws/sentinel-2-l2a-cogs/")
KEEP_SEARCH = 30*86400
KEEP = 90*86400
MAX_SPAN = 1.5  # degrees: scenes are 110 km wide
MAX_SCENES = 12
MAX_BLOCKS = 64


def search(body):
    from .geography import AGENT
    request = urllib.request.Request(SEARCH, data=json.dumps(body).encode(),
                                     headers={"User-Agent": AGENT, "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read(16_000_000)


def _inside(ring, x, y):
    """Whether the point is inside the ring ``[[x, y], ...]`` (even-odd)."""
    hit = False
    for (x0, y0, *_), (x1, y1, *_) in zip(ring, ring[1:]+ring[:1]):
        if (y0 > y) != (y1 > y) and x < (x1-x0)*(y-y0)/(y1-y0)+x0:
            hit = not hit
    return hit


def scenes(ctx, south, west, north, east, find=search):
    """``[{"url", "epsg", "year", "veiled", "sun", "bbox", "whole"}]``, best first: the ones that cover the whole area, the
    sun within 15 degrees of its highest, the least cloud and snow."""
    box = [round(v, 5) for v in (west, south, east, north)]
    for cloud in (10, 40):
        body = {"collections": ["sentinel-2-l2a"], "bbox": box, "limit": 100, "datetime": SINCE + "/..",
                "query": {"eo:cloud_cover": {"lt": cloud}},
                "sortby": [{"field": "properties.eo:cloud_cover", "direction": "asc"}]}

        def load():
            data = find(body)
            if not isinstance(json.loads(data).get("features"), list):
                raise ValueError("Unexpected answer from Earth Search")
            return data
        found = []
        for item in json.loads(region_cache.cached(ctx, "sentinel:" + json.dumps(body), load, KEEP_SEARCH))["features"]:
            p = item["properties"]
            code = p.get("proj:epsg") or str(p.get("proj:code") or "").partition(":")[2]
            url = item.get("assets", {}).get("visual", {}).get("href", "")
            if not code or not url.startswith(BUCKET):  # only the public bucket this module documents
                continue
            shape = item.get("geometry") or {}
            ring = shape["coordinates"][0] if shape.get("type") == "Polygon" else None
            whole = bool(ring) and all(_inside(ring, x, y) for x in (west, east) for y in (south, north))
            found.append({"url": url, "epsg": int(code), "year": p["datetime"][:4], "sun": p.get("view:sun_elevation") or 0,
                          "veiled": p["eo:cloud_cover"] + (p.get("s2:snow_ice_percentage") or 0),
                          "bbox": item["bbox"], "whole": whole})
        if found:
            highest = max(s["sun"] for s in found)
            return sorted(found, key=lambda s: (not s["whole"], int((highest-s["sun"])//15), s["veiled"]))
    return []


def decode_block(data, width, height):
    raw = np.frombuffer(zlib.decompress(data), np.uint8)
    if raw.size != width*height*3:
        raise ValueError("Incomplete Sentinel-2 block")
    return np.cumsum(raw.reshape(height, width, 3), axis=1, dtype=np.uint8)  # horizontal predictor


class _Scene:
    def __init__(self, ctx, url, read):
        self.ctx, self.url, self.read, self.bytes = ctx, url, read, 0
        ifds = _ifds(self.fetch(0, HEADER, whole=False))
        first = ifds[0]
        self.pixel, tie = first[33550][0], first[33922]
        self.west, self.north = tie[3], tie[4]
        self.levels = []
        for tags in ifds:
            if (tags.get(259, (1,))[0] != 8 or tags.get(317, (1,))[0] != 2 or tags.get(258) != (8, 8, 8)
                    or tags.get(284, (1,))[0] != 1 or 322 not in tags):
                raise ValueError("Unexpected Sentinel-2 GeoTIFF layout")
            self.levels.append({"width": tags[256][0], "height": tags[257][0], "factor": round(first[256][0]/tags[256][0]),
                                "block": (tags[322][0], tags[323][0]), "offsets": tags[324], "sizes": tags[325]})

    def fetch(self, offset, length, whole=True):
        def load():
            data = self.read(self.url, offset, length)
            if not data or (whole and len(data) != length):
                raise ValueError("Incomplete Sentinel-2 download")
            self.bytes += len(data)
            return data
        return region_cache.cached(self.ctx, f"sentinel:{self.url}#{offset}+{length}", load, KEEP)

    def sample(self, easting, northing, metres, wanted):
        """Bilinear colours (float, h x w x 3) and where they are valid. ``wanted``: the output pixels still empty."""
        from .geography import parallel
        level = self.levels[0]
        for other in self.levels[1:]:
            if other["factor"]*self.pixel <= metres*1.05:
                level = other
        size = self.pixel*level["factor"]
        cols, rows = (easting-self.west)/size-.5, (self.north-northing)/size-.5
        inside = (rows > -.5) & (cols > -.5) & (rows < level["height"]-.5) & (cols < level["width"]-.5)
        out = np.zeros((*easting.shape, 3), np.float32)
        need = inside & wanted
        if not need.any():
            return out, np.zeros(easting.shape, bool)
        r0 = np.clip(np.floor(rows).astype(int), 0, level["height"]-2)
        c0 = np.clip(np.floor(cols).astype(int), 0, level["width"]-2)
        top, bottom, left, right = r0[need].min(), r0[need].max()+1, c0[need].min(), c0[need].max()+1
        bw, bh = level["block"]
        across = (level["width"]+bw-1)//bw
        blocks = [(by, bx) for by in range(top//bh, bottom//bh+1) for bx in range(left//bw, right//bw+1)]
        if len(blocks) > MAX_BLOCKS:
            raise FeatureError("Area too large for Sentinel-2 scenes. Raise the zoom or select less.")

        def load(at):
            offset, length = level["offsets"][at[0]*across+at[1]], level["sizes"][at[0]*across+at[1]]
            if not length:  # an empty block: no data
                return np.zeros((bh, bw, 3), np.uint8)
            data = self.fetch(offset, length)
            try:
                return decode_block(data, bw, bh)
            except (ValueError, zlib.error):
                region_cache.entry(self.ctx, f"sentinel:{self.url}#{offset}+{length}").unlink(missing_ok=True)
                raise ValueError("Damaged Sentinel-2 block") from None

        y0, x0 = blocks[0][0]*bh, blocks[0][1]*bw
        window = np.zeros(((blocks[-1][0]+1)*bh-y0, (blocks[-1][1]+1)*bw-x0, 3), np.uint8)
        for (by, bx), block in zip(blocks, parallel(load, blocks)):
            self.ctx.task.check()
            window[by*bh-y0:(by+1)*bh-y0, bx*bw-x0:(bx+1)*bw-x0] = block
        r, c = r0[need]-y0, c0[need]-x0
        v = np.clip(rows[need]-r0[need], 0, 1)[:, None].astype(np.float32)
        u = np.clip(cols[need]-c0[need], 0, 1)[:, None].astype(np.float32)
        corners = [window[r, c], window[r, c+1], window[r+1, c], window[r+1, c+1]]
        valid = np.all([p.any(axis=1) for p in corners], axis=0)  # 0, 0, 0 is "no data"
        out[need] = (corners[0]*(1-u)+corners[1]*u)*(1-v) + (corners[2]*(1-u)+corners[3]*u)*v
        have = np.zeros(easting.shape, bool)
        have[need] = valid
        return out, have


def photo(ctx, lats, lons, find=search, read=read_range):
    """RGB (uint8, h x w x 3) at the product of row latitudes (north to south) and column longitudes, and
    ``{"years", "scenes", "bytes"}``."""
    from .geography import utm
    lats, lons = np.asarray(lats, np.float64), np.asarray(lons, np.float64)
    south, north, west, east = lats.min(), lats.max(), lons.min(), lons.max()
    if max(north-south, east-west) > MAX_SPAN:
        raise FeatureError("Area too large for Sentinel-2 scenes. Raise the zoom or select less.")
    metres = (north-south)*111_320/max(lats.size-1, 1) or 10
    out = np.zeros((lats.size, lons.size, 3), np.float32)
    empty = np.ones(out.shape[:2], bool)
    used, total, places, failure = [], 0, {}, None
    for scene in scenes(ctx, south, west, north, east, find):
        if len(used) >= MAX_SCENES or not empty.any():
            break
        w, s, e, n = scene["bbox"][:4] if len(scene["bbox"]) == 4 else (*scene["bbox"][:2], *scene["bbox"][3:5])
        if not (empty & ((lats >= s) & (lats <= n))[:, None] & ((lons >= w) & (lons <= e))[None, :]).any():
            continue
        zone, code = scene["epsg"] % 100, scene["epsg"]
        if code not in places:
            easting, northing = utm(lats[:, None], lons[None, :], zone)
            places[code] = easting, northing + (10_000_000 if code//100 == 327 else 0)
        try:
            image = _Scene(ctx, scene["url"], read)
            colours, have = image.sample(*places[code], metres, empty)
        except HTTPError as error:  # one scene that is gone or refused: try the next
            failure = error
            continue
        total += image.bytes
        if scene["whole"] and have.mean() > .98:  # black pixels inside a full scene are deep shadow, not holes
            have[:] = True
        have &= empty
        if have.any():
            out[have] = colours[have]
            empty &= ~have
            used.append(scene)
    if not used and failure:
        raise failure
    if empty.mean() > .02:
        raise FeatureError("Sentinel-2 has no clear scene over this whole area.")
    if empty.any():  # a few pixels at a scene's edge
        out[empty] = out[~empty].mean(axis=0)
    return (np.clip(np.round(out), 0, 255).astype(np.uint8),
            {"years": sorted({s["year"] for s in used}), "scenes": [s["url"].split("/")[-2] for s in used], "bytes": total})
