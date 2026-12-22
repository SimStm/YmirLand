"""Copernicus DEM heights from the public AWS buckets, without a key: a small Cloud Optimized GeoTIFF range reader.

GLO-30 (``copernicus-dem-30m``) holds 1° x 1° tiles named after their south-west corner: 3600 rows, and 3600 columns
below 50° of latitude, fewer toward the poles (2400, 1800, 1200, 720, 360). Pixels are points (GTRasterType 2): pixel
(0, 0) sits on the north-west corner of the degree, and the east and south edges belong to the neighbour tiles. Each
file is deflate compressed with the floating point predictor, in internal blocks, with overviews at half steps.

Only the header and the blocks an area needs are read, from the overview whose pixels are no coarser than the output.
Ocean has no tiles (height 0). A few countries are not released at 30 m: where the 30 m tile is missing but the 90 m
one (``copernicus-dem-90m``, GLO-90) exists, GLO-90 is used. It is a surface model (DSM): tree crowns and buildings are
part of the heights.
"""
import ssl
import struct
import time
import urllib.request
import zlib
from urllib.error import HTTPError, URLError

import numpy as np

from . import region_cache
from .features import FeatureError

BUCKETS = {30: "https://copernicus-dem-30m.s3.amazonaws.com", 90: "https://copernicus-dem-90m.s3.amazonaws.com"}
ARCSECONDS = {30: 10, 90: 30}  # the resolution code in the file names
NOTICE = ("produced using Copernicus WorldDEM-{0} © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 "
          "provided under COPERNICUS by the European Union and ESA; all rights reserved. The organisations in charge of "
          "the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus "
          "WorldDEM-{0}. https://registry.opendata.aws/copernicus-dem/")
KEEP = 90*86400  # seconds: the 2021 release does not change often
HEADER = 65536
MAX_TILES = 64  # 1° cells of one area (16 tile pairs at zoom 8 span about 49)
MAX_BLOCKS = 96  # decoded blocks of one request, edge neighbours included


def tile_url(metres, lat, lon):
    """The GeoTIFF of the degree whose south-west corner is (lat, lon)."""
    ns, ew = "N" if lat >= 0 else "S", "E" if lon >= 0 else "W"
    name = f"Copernicus_DSM_COG_{ARCSECONDS[metres]}_{ns}{abs(lat):02d}_00_{ew}{abs(lon):03d}_00_DEM"
    return f"{BUCKETS[metres]}/{name}/{name}.tif"


def read_range(url, offset, length):
    """Bytes of one HTTP range, or None when the object does not exist."""
    from .geography import AGENT
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Range": f"bytes={offset}-{offset+length-1}"})
    for wait in (1, 3, None):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                if response.status != 206 and offset:
                    raise ValueError("The server ignored the byte range")
                return response.read(length+1)[:length]
        except HTTPError as e:
            if e.code == 404:
                return None
            if wait is None or e.code not in (500, 502, 503, 504):
                raise
        except (URLError, ConnectionError, TimeoutError, ssl.SSLError) as e:  # a reset connection or TLS handshake
            if wait is None or not isinstance(getattr(e, "reason", e), (ConnectionError, TimeoutError, ssl.SSLError)):
                raise
        time.sleep(wait)


def _ifds(head):
    """The image directories of a little-endian classic TIFF, as {tag: tuple or bytes}."""
    if head[:4] != b"II*\0":
        raise ValueError("Not a little-endian TIFF")
    formats = {1: "B", 2: "s", 3: "H", 4: "I", 11: "f", 12: "d"}
    offset, out = struct.unpack_from("<I", head, 4)[0], []
    while offset and len(out) < 12:
        count = struct.unpack_from("<H", head, offset)[0]
        tags = {}
        for i in range(count):
            at = offset+2+12*i
            tag, kind, number = struct.unpack_from("<HHI", head, at)
            if kind not in formats:
                continue
            size = struct.calcsize(formats[kind])*number
            start = at+8 if size <= 4 else struct.unpack_from("<I", head, at+8)[0]
            if start+size > len(head):
                raise ValueError("TIFF directory beyond the header read")
            tags[tag] = (head[start:start+size] if kind == 2
                         else struct.unpack_from(f"<{number}{formats[kind]}", head, start))
        out.append(tags)
        offset = struct.unpack_from("<I", head, offset+2+12*count)[0]
    return out


class Tile:
    """One COG: its levels (finest first) and the place of its pixels."""

    def __init__(self, head):
        ifds = _ifds(head)
        first = ifds[0]
        scale, tie = first[33550], first[33922]
        keys = first.get(34735, ())
        point = any(keys[i] == 1025 and keys[i+3] == 2 for i in range(4, len(keys)-3, 4))
        self.dx, self.dy = scale[0], scale[1]
        # Coordinates of the centre of pixel (0, 0).
        self.west, self.north = tie[3] + (0 if point else self.dx/2), tie[4] - (0 if point else self.dy/2)
        self.levels = []
        for tags in ifds:
            if (tags.get(259, (1,))[0] != 8 or tags.get(317, (1,))[0] != 3 or tags.get(258, (0,))[0] != 32
                    or tags.get(339, (0,))[0] != 3 or 322 not in tags):
                raise ValueError("Unexpected Copernicus GeoTIFF layout")
            width, height = tags[256][0], tags[257][0]
            self.levels.append({"width": width, "height": height, "factor": round(first[257][0]/height),
                                "block": (tags[322][0], tags[323][0]), "offsets": tags[324], "sizes": tags[325]})

    def level(self, spacing):
        """The coarsest level whose rows are still no farther apart than ``spacing`` degrees."""
        best = self.levels[0]
        for level in self.levels[1:]:
            if level["factor"]*self.dy <= spacing*1.05 and level["factor"] > best["factor"]:
                best = level
        return best

    def position(self, level, lats, lons):
        """Fractional row and column of the coordinates in ``level`` (averaged overviews sit between base pixels)."""
        k = level["factor"]
        return (((self.north-lats)/self.dy - (k-1)/2)/k, ((lons-self.west)/self.dx - (k-1)/2)/k)

    def coordinates(self, level, rows, cols):
        k = level["factor"]
        return self.north - (rows*k + (k-1)/2)*self.dy, self.west + (cols*k + (k-1)/2)*self.dx


class _Flat(Tile):
    """The pixel grid an ocean degree would have, at 1 arc second."""

    def __init__(self, lat, lon):
        self.west, self.north, self.dx, self.dy = lon, lat+1, 1/3600, 1/3600


def _cubic(t):
    """Catmull-Rom weights of the four pixels around a position ``t`` (0 to 1) past the second one. Smooth enlargement
    of the 30 m pixels (bilinear shows their grid as facets); exact on pixel centres."""
    t = np.asarray(t, np.float32)
    t2, t3 = t*t, t*t*t
    return [(-t3 + 2*t2 - t)/2, (3*t3 - 5*t2 + 2)/2, (-3*t3 + 4*t2 + t)/2, (t3 - t2)/2]


def decode_block(data, width, height):
    """One deflate block with the floating point predictor: each row holds the big-endian bytes of its samples as four
    planes, differenced byte by byte."""
    raw = np.frombuffer(zlib.decompress(data), np.uint8)
    if raw.size != width*height*4:
        raise ValueError("Incomplete Copernicus block")
    rows = np.cumsum(raw.reshape(height, width*4), axis=1, dtype=np.uint8)
    samples = np.ascontiguousarray(rows.reshape(height, 4, width).transpose(0, 2, 1))
    return samples.view(">f4")[..., 0].astype(np.float32)


class _Reader:
    """Tiles, headers and blocks of one request, through the download cache."""

    def __init__(self, ctx, read):
        self.ctx, self.read, self.tiles, self.blocks = ctx, read, {}, {}
        self.bytes = 0

    def fetch(self, url, offset, length, missing_ok=False):
        def load():
            data = self.read(url, offset, length)
            if data is None:
                if not missing_ok:
                    raise ValueError("The Copernicus tile disappeared")
                return b""  # remembered: this degree has no tile
            self.bytes += len(data)
            if len(data) != length and not missing_ok:  # a header read may run past a small file
                raise ValueError("Incomplete Copernicus download")
            return data
        return region_cache.cached(self.ctx, f"copernicus:{url}#{offset}+{length}", load, KEEP)

    def tile(self, lat, lon):
        """(Tile, url, metres) for the degree with south-west corner (lat, lon), or None over the ocean."""
        if (lat, lon) not in self.tiles:
            self.tiles[lat, lon] = None
            for metres in (30, 90):
                url = tile_url(metres, lat, lon)
                head = self.fetch(url, 0, HEADER, missing_ok=True)
                if head:
                    try:
                        self.tiles[lat, lon] = Tile(head), url, metres
                    except (ValueError, KeyError, struct.error):
                        region_cache.entry(self.ctx, f"copernicus:{url}#0+{HEADER}").unlink(missing_ok=True)
                        raise
                    break
        return self.tiles[lat, lon]

    def block(self, url, level, index):
        key = url, level["factor"], index
        if key not in self.blocks:
            if len(self.blocks) >= MAX_BLOCKS:
                raise FeatureError("Area too large for Copernicus. Raise the zoom or select less.")
            offset, size = level["offsets"][index], level["sizes"][index]
            width, height = level["block"]
            data = self.fetch(url, offset, size)
            try:
                # The last blocks are padded past the image: keep only its pixels (overviews are smaller than a block).
                across = (level["width"]+width-1)//width
                by, bx = divmod(index, across)
                block = decode_block(data, width, height)[:level["height"]-by*height, :level["width"]-bx*width]
                self.blocks[key] = block.copy()
            except (ValueError, zlib.error):
                region_cache.entry(self.ctx, f"copernicus:{url}#{offset}+{size}").unlink(missing_ok=True)
                raise ValueError("Damaged Copernicus block") from None
        return self.blocks[key]

    def pixels(self, url, level, rows, cols):
        """Values at the product of the integer ``rows`` and ``cols`` (both inside the level)."""
        width, height = level["block"]
        across = (level["width"]+width-1)//width
        out = np.zeros((rows.size, cols.size), np.float32)
        for by in np.unique(rows//height):
            r = np.flatnonzero(rows//height == by)
            for bx in np.unique(cols//width):
                c = np.flatnonzero(cols//width == bx)
                block = self.block(url, level, int(by*across+bx))
                out[np.ix_(r, c)] = block[np.ix_(rows[r]-by*height, cols[c]-bx*width)]
        return out

    def nodes(self, lats, lons, spacing):
        """Nearest pixel values at the product of ``lats`` and ``lons``, whichever tile holds each of them."""
        out = np.zeros((lats.size, lons.size), np.float32)
        below = np.ceil(lats-1e-9).astype(int)-1  # a tile holds its north edge, not its south edge
        left = np.floor((lons+180) % 360 - 180 + 1e-9).astype(int)
        for lat in np.unique(below):
            r = np.flatnonzero(below == lat)
            for lon in np.unique(left):
                c = np.flatnonzero(left == lon)
                found = self.tile(int(lat), int(lon))
                if found is None:
                    continue
                tile, url, _ = found
                level = tile.level(spacing)
                row, col = tile.position(level, lats[r], (lons[c]+180) % 360 - 180)
                row = np.clip(np.round(row).astype(int), 0, level["height"]-1)
                col = np.clip(np.round(col).astype(int), 0, level["width"]-1)
                out[np.ix_(r, c)] = self.pixels(url, level, row, col)
        return out


def heights(ctx, lats, lons, read=None):
    """Bicubic heights at the product of the row latitudes (north to south) and column longitudes.

    Returns ``(grid, info)``; info lists the models used (30 and 90 m), the ocean degrees and the bytes downloaded."""
    lats, lons = np.asarray(lats, np.float64), np.asarray(lons, np.float64)
    spacing = abs(lats[0]-lats[-1])/max(lats.size-1, 1) or 1/3600
    reader = _Reader(ctx, read or read_range)
    below, left = np.ceil(lats-1e-9).astype(int)-1, np.floor(lons+1e-9).astype(int)
    if np.unique(below).size*np.unique(left).size > MAX_TILES:
        raise FeatureError("Area too large for Copernicus. Raise the zoom or select less.")
    out = np.zeros((lats.size, lons.size), np.float32)
    ocean, models = 0, set()
    cells = [(int(a), int(o)) for a in np.unique(below) for o in np.unique(left)]
    from .geography import parallel
    parallel(lambda cell: reader.tile(*cell), cells)  # headers first, together
    for lat, lon in cells:
        r, c = np.flatnonzero(below == lat), np.flatnonzero(left == lon)
        found = reader.tile(lat, lon)
        if found is None:
            ocean += 1
        if found is None:
            # A missing degree still blends with a neighbour within half a pixel of its edge.
            tile, level = _Flat(lat, lon), {"factor": 1}
        else:
            tile, _, metres = found
            models.add(metres)
            level = tile.level(spacing)
        row, col = tile.position(level, lats[r], lons[c])
        r0, c0 = np.floor(row), np.floor(col)
        node_lats = [tile.coordinates(level, r0+i, c0)[0] for i in range(-1, 3)]
        node_lons = [tile.coordinates(level, r0, c0+i)[1] for i in range(-1, 3)]
        # Each source pixel is read once, whichever output points share it.
        lat_nodes, lat_at = np.unique(np.round(np.concatenate(node_lats), 9), return_inverse=True)
        lon_nodes, lon_at = np.unique(np.round(np.concatenate(node_lons), 9), return_inverse=True)
        values = reader.nodes(lat_nodes, lon_nodes, spacing)
        lat_at, lon_at = lat_at.reshape(4, r.size), lon_at.reshape(4, c.size)
        down, across = _cubic(row-r0), _cubic(col-c0)
        cell = np.zeros((r.size, c.size), np.float32)
        for i in range(4):
            line = sum(values[np.ix_(lat_at[i], lon_at[j])]*across[j][None, :] for j in range(4))
            cell += line*down[i][:, None]
        out[np.ix_(r, c)] = cell
    if not np.isfinite(out).all() or out.min() < -11000 or out.max() > 9000:
        raise ValueError("Copernicus returned invalid heights")
    return out, {"models_m": sorted(models), "ocean_tiles": ocean, "bytes": reader.bytes}


def credits(info):
    """The licence notices for the models used (all ocean still names GLO-30)."""
    return [NOTICE.format(m) for m in info["models_m"] or [30]]
