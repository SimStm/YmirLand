"""Height files other terrain tools and map services write, read into the picture a ``heightfile`` node keeps.

Only formats with a public description: Terragen terrain (.ter), Esri ASCII grid (.asc), SRTM (.hgt), TIFF (.tif, 16-bit
or float), OpenEXR (.exr, scan lines without compression or with ZIP), square raw grids (.r16, .raw: little-endian 16-bit; .r32: float) and 16-bit PNG.
"""
import base64
import math
import struct
import zlib
from io import BytesIO

import numpy as np
from PIL import Image

from .features import FeatureError

SUFFIXES = (".ter", ".asc", ".hgt", ".tif", ".tiff", ".exr", ".r16", ".raw", ".r32", ".png")
DEGREE = 111320.  # metres along a meridian
LIMIT = 6_000_000  # characters of a node's picture (graph.py)
CELLS = 8193*8193


class Grid:
    """``z`` in metres (``metric``) or from 0 to 1, first row north; ``step`` in metres when the file says it."""

    def __init__(self, z, metric, step=None):
        self.z, self.metric, self.step = z, metric, step


def terragen(data):
    if data[:16] != b"TERRAGENTERRAIN ":
        raise FeatureError("not a Terragen terrain")
    at, columns, rows, scale = 16, None, None, (30., 30., 30.)
    while at+4 <= len(data):
        name, at = data[at:at+4], at+4
        if name == b"SIZE":
            columns = rows = struct.unpack_from("<h", data, at)[0]+1
            at += 4
        elif name in (b"XPTS", b"YPTS"):
            count = struct.unpack_from("<h", data, at)[0]
            columns, rows = (count, rows) if name == b"XPTS" else (columns, count)
            at += 4
        elif name == b"SCAL":
            scale = struct.unpack_from("<3f", data, at)
            at += 12
        elif name in (b"CRAD", b"CRVM"):
            at += 4
        elif name == b"ALTW":
            if not columns or not rows or columns < 2 or rows < 2:
                raise FeatureError("the Terragen terrain has no size")
            tall, base = struct.unpack_from("<2h", data, at)
            z = np.frombuffer(data, "<i2", columns*rows, at+4).reshape(rows, columns).astype(np.float32)
            return Grid((base+z*tall/65536)[::-1]*scale[2], True, float(scale[0]))  # the file starts at the south
        else:
            break
    raise FeatureError("the Terragen terrain has no heights")


def esri(data):
    words = data.decode("ascii", "replace").split()
    head = {}
    while words and len(head) < 6 and words[0][:1].isalpha():
        head[words[0].lower()] = float(words[1])
        words = words[2:]
    columns, rows = int(head.get("ncols", 0)), int(head.get("nrows", 0))
    if columns < 2 or rows < 2 or columns*rows > CELLS or len(words) < columns*rows:
        raise FeatureError("the ASCII grid is incomplete")
    z = np.array(words[:columns*rows], np.float32).reshape(rows, columns)
    step = head.get("cellsize")
    corner = head.get("yllcorner", head.get("yllcenter", 0))
    degrees = step and step < .02 and abs(corner) <= 90
    return Grid(holes(z, z == np.float32(head.get("nodata_value", -9999))), True, step*DEGREE if degrees else step)


def srtm(data):
    n = math.isqrt(len(data)//2)
    if n*n*2 != len(data) or n < 2:
        raise FeatureError("an .hgt tile is square")
    z = np.frombuffer(data, ">i2").reshape(n, n).astype(np.float32)
    return Grid(holes(z, z == -32768), True, DEGREE/(n-1))


def raw(data, kind):
    n = math.isqrt(len(data)//np.dtype(kind).itemsize)
    if n < 2 or n*n*np.dtype(kind).itemsize != len(data):
        raise FeatureError("a raw grid must be square, without a header")
    z = np.frombuffer(data, kind).reshape(n, n).astype(np.float32)
    # Floats are metres in some tools and 0 to 1 in others.
    return Grid(z/65535, False) if kind == "<u2" else Grid(z, bool(z.max() > 1.001 or z.min() < -.001))


def picture(data):
    try:
        with Image.open(BytesIO(data), formats=("PNG", "TIFF")) as image:
            if image.width*image.height > CELLS:
                raise FeatureError("the grid is too large (8193 x 8193)")
            tags = image.tag_v2 if image.format == "TIFF" else {}
            mode = image.mode
            z = np.asarray(image if mode == "F" or mode.startswith("I") else image.convert("L")).astype(np.float32)
    except (OSError, ValueError, SyntaxError) as e:
        raise FeatureError(f"cannot read the picture: {e}") from None
    scale, nodata = tags.get(33550), tags.get(42113)
    if mode == "F" or scale:  # georeferenced or float: metres
        bad = ~((z > -11000) & (z < 9000))
        try:
            bad |= z == np.float32(str(nodata).strip("\x00 "))
        except ValueError:
            pass
        step = float(scale[0]) if scale else None
        metric = bool(scale) or bool(z[~bad].max(initial=0) > 1.001)
        return Grid(holes(z, bad), metric, step*DEGREE if step and step < .02 else step)
    return Grid(z/(255 if mode in ("L", "P", "1", "RGB", "RGBA", "LA") else 65535), False)


def holes(z, bad):
    bad = bad | ~np.isfinite(z)
    if not bad.any():
        return z
    if bad.all():
        raise FeatureError("the file has no heights")
    from .geography import fill_holes
    return fill_holes(np.where(bad, 0, z), ~bad)


def read(name, data):
    suffix = "."+name.lower().rpartition(".")[2]
    if suffix not in SUFFIXES:
        raise FeatureError(f"use one of {' '.join(SUFFIXES)}")
    try:
        if suffix == ".ter":
            return terragen(data)
        if suffix == ".asc":
            return esri(data)
        if suffix == ".hgt":
            return srtm(data)
        if suffix in (".r16", ".raw"):
            return raw(data, "<u2")
        if suffix == ".r32":
            return raw(data, "<f4")
        if suffix == ".exr":
            from .exchange import read_exr
            z = read_exr(data)
            bad = ~np.isfinite(z)
            return Grid(holes(z, bad), bool(z[~bad].max(initial=0) > 1.001 or z[~bad].min(initial=0) < -.001))
        return picture(data)
    except zlib.error:
        raise FeatureError(f"{name}: the file is damaged") from None
    except (struct.error, ValueError, IndexError):
        raise FeatureError(f"{name}: the file is damaged or of another format") from None


def node(name, data):
    """The fields of a ``heightfile`` node for the file, and what was done to it."""
    grid = read(name, data)
    rows, columns = grid.z.shape
    side = min(rows, columns)
    top, left = (rows-side)//2, (columns-side)//2
    z = grid.z[top:top+side, left:left+side]
    if not np.isfinite(z).all():
        raise FeatureError(f"{name}: the file has invalid heights")
    low, high = float(z.min()), float(z.max())
    if grid.metric:
        z = (z-low)/max(high-low, 1e-6)
    out = {"source": [columns, rows], "cropped": rows != columns}
    for size in (2049, 1025, 513):
        if size > side and size != 513:
            continue
        small = z if side <= size else np.asarray(Image.fromarray(z).resize((size, size), Image.Resampling.BICUBIC))
        buffer = BytesIO()
        Image.fromarray(np.rint(np.clip(small, 0, 1)*65535).astype(np.uint16)).save(buffer, "PNG", optimize=True)
        image = base64.b64encode(buffer.getvalue()).decode("ascii")
        if len(image) <= LIMIT:
            break
    else:
        raise FeatureError("the grid does not fit in a project")
    fields = {"image": image}
    if grid.metric:
        fields |= {"low": round(low, 3), "high": round(high, 3)}
    if grid.step and 1 <= grid.step*(side-1) <= 1_000_000:
        fields["width_m"] = round(grid.step*(side-1), 2)
    return {"node": fields, "size": len(small), **out}
