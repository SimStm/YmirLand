"""The map tiles of a region on disk, small.

A country has billions of samples, and as plain numbers they take seven bytes each. ``Mosaic`` keeps one file per piece
(``<folder>/<x>_<y>``, in map tiles), made of square blocks that are opened one at a time:

- heights: whole numbers of 1/256 m (the step of Terrarium), or 1/1024 m when the source has finer ones, as the
  differences between neighbours, deflated;
- photo: the JPEG files of the map service as they came, or JPEG at quality 95 where there is no such file.

It reads like an array (``Reads``), and keeps the last blocks in memory.
"""
from __future__ import annotations

import json
import os
import struct
import threading
import zlib
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

import numpy as np

MAGIC = b"YMB1"
WORKERS = 6
KEPT = 384_000_000  # bytes of open blocks in memory, for each mosaic


def pack(values, bits):
    """Whole numbers in a square as differences in both directions, one plane for each byte, deflated."""
    d = values.astype(np.int64)
    g = d.copy()
    g[1:, 1:] = d[1:, 1:]-d[:-1, 1:]-d[1:, :-1]+d[:-1, :-1]
    g[0, 1:], g[1:, 0] = np.diff(d[0]), np.diff(d[:, 0])
    g = g.astype(f"i{bits//8}")
    signless = ((g << 1) ^ (g >> (bits-1))).astype(f"<u{bits//8}")
    packer = zlib.compressobj(6, zlib.DEFLATED, -15)
    planes = signless.reshape(-1).view(np.uint8).reshape(-1, bits//8).T.tobytes()
    return packer.compress(planes)+packer.flush()


def unpack(data, side, bits):
    kind = np.dtype(f"u{bits//8}")
    planes = np.frombuffer(zlib.decompress(data, -15), np.uint8).reshape(bits//8, -1)
    code = np.ascontiguousarray(planes.T).view(f"<u{bits//8}").reshape(side, side).astype(kind)
    steps = (code >> kind.type(1)) ^ (kind.type(0)-(code & kind.type(1)))
    return np.cumsum(np.cumsum(steps, axis=0, dtype=kind), axis=1, dtype=kind)


class Reads:
    """What a class with ``shape``, ``dtype`` and ``block(r0, r1, c0, c1)`` needs to read like an array: rows, blocks and
    single samples."""

    def start(self, shape, dtype):
        self.shape, self.dtype, self.ndim = shape, np.dtype(dtype), len(shape)
        self.near, self.ends = OrderedDict(), None

    def __len__(self):
        return self.shape[0]

    def read(self, r0, r1, c0, c1):
        parts = [(r, c) for r in range(r0, r1, 512) for c in range(c0, c1, 1024)]
        if len(parts) == 1:
            return self.block(r0, r1, c0, c1)
        out = np.empty((r1-r0, c1-c0, *self.shape[2:]), self.dtype)

        def one(at):
            r, c = at
            out[r-r0:r-r0+512, c-c0:c-c0+1024] = self.block(r, min(r+512, r1), c, min(c+1024, c1))
        if len(parts) < 3:
            for part in parts:
                one(part)
        else:
            with ThreadPoolExecutor(WORKERS) as pool:
                list(pool.map(one, parts))
        return out

    def some(self, rows, cols):
        """The samples where these rows and columns cross. Both grow, and span no more than a block."""
        return self.block(rows[0], rows[-1]+1, cols[0], cols[-1]+1)[np.ix_(rows-rows[0], cols-cols[0])]

    def pick(self, rows, cols):
        """The samples where these rows and columns cross, both in growing order: a small copy of a country reads each
        place once, a block at a time, and not once for every row."""
        out = np.empty((len(rows), len(cols), *self.shape[2:]), self.dtype)

        def spans(at, reach):
            cuts = [0, *(np.flatnonzero(np.diff(at//reach))+1), len(at)]
            return [slice(a, b) for a, b in zip(cuts[:-1], cuts[1:], strict=True)]

        def one(part):
            out[part] = self.some(rows[part[0]], cols[part[1]])
        with ThreadPoolExecutor(WORKERS) as pool:
            list(pool.map(one, [(r, c) for r in spans(rows, 512) for c in spans(cols, 1024)]))
        return out

    def __getitem__(self, key):
        rows, cols = key if isinstance(key, tuple) else (key, slice(None))
        if not isinstance(rows, slice) and not isinstance(cols, slice):
            return self.one(int(rows), int(cols))
        spans = []
        for part, size in ((rows, self.shape[0]), (cols, self.shape[1])):
            if isinstance(part, slice):
                start, stop, step = part.indices(size)
                if step != 1:
                    raise IndexError("Only whole blocks")
                spans += [start, max(start, stop)]
            else:
                spans += [int(part) % size, int(part) % size+1]
        if spans[0] == spans[1] or spans[2] == spans[3]:
            return np.empty((spans[1]-spans[0], spans[3]-spans[2], *self.shape[2:]), self.dtype)
        found = self.read(*spans)
        if not isinstance(rows, slice):
            return found[0]
        return found if isinstance(cols, slice) else found[:, 0]

    def one(self, row, col):
        """One sample. Roads ask for millions, each beside the last: the blocks around them stay in memory."""
        row, col = row % self.shape[0], col % self.shape[1]
        key = row//128, col//128
        block = self.near.get(key)
        if block is None:
            r, c = key[0]*128, key[1]*128
            block = self.near[key] = self.block(r, min(r+128, self.shape[0]), c, min(c+128, self.shape[1]))
            if len(self.near) > 2048:
                self.near.popitem(last=False)
        return block[row % 128, col % 128]

    def __array__(self, dtype=None, copy=None):
        whole = self.read(0, self.shape[0], 0, self.shape[1])
        return whole if dtype is None else whole.astype(dtype)

    def extremes(self, tick=lambda: None):
        """The lowest and the highest sample. ``tick`` is called after each 512 rows: a country takes minutes."""
        if self.ends is None:
            pairs = []
            for start in range(0, self.shape[0], 512):
                strip = self[start:start+512]
                pairs.append((float(strip.min()), float(strip.max())))
                tick()
            self.ends = min(p[0] for p in pairs), max(p[1] for p in pairs)
        return self.ends

    def min(self):
        return self.extremes()[0]

    def max(self):
        return self.extremes()[1]


class Window(Reads):
    """A square of ``source``."""

    def __init__(self, source, y, x, side):
        self.source, self.y, self.x = source, y, x
        self.start((side, side, *source.shape[2:]), source.dtype)

    def block(self, r0, r1, c0, c1):
        return self.source.block(r0+self.y, r1+self.y, c0+self.x, c1+self.x)


class Mosaic(Reads):
    """``width`` x ``height`` map tiles in pieces of ``piece`` tiles a side, ``unit`` samples to a tile. Colours when
    ``colours``. A piece that has not come reads as zeros."""

    def __init__(self, folder, width, height, piece, unit=256, colours=False):
        self.folder, self.step, self.unit, self.colours = folder, piece*unit, unit, colours
        self.start((height*unit, width*unit, *([3] if colours else [])), np.uint8 if colours else np.float32)
        self.piece, self.heads, self.open, self.bytes, self.guard = piece, {}, OrderedDict(), 0, threading.Lock()

    def path(self, x, y):
        return self.folder/f"{x}_{y}"

    def put(self, x, y, values, files=None):
        """The piece whose first map tile is ``x``, ``y``. ``files``: the JPEG files it was made of, by (column, row)."""
        from PIL import Image
        values, side, scale = np.asarray(values), 256, 0
        rows, cols = values.shape[0]//side, values.shape[1]//side
        if self.colours:
            if files:  # some may be missing: the size comes from a file, not from how many there are
                with Image.open(BytesIO(next(iter(files.values())))) as tile:
                    side = tile.width
                rows, cols = values.shape[0]//side, values.shape[1]//side
            if files and files.keys() == {(c, r) for c in range(cols) for r in range(rows)}:
                parts = [files[c, r] for r in range(rows) for c in range(cols)]
            else:
                side = 256
                rows, cols = values.shape[0]//side, values.shape[1]//side
                parts = []
                for r in range(rows):
                    for c in range(cols):
                        stream = BytesIO()
                        Image.fromarray(values[r*side:(r+1)*side, c*side:(c+1)*side]).save(stream, "JPEG", quality=95, subsampling=0)
                        parts.append(stream.getvalue())
        else:
            values = values.astype(np.float32)
            scale = 256 if (np.rint(values*256)/256 == values).all() else 1024
            whole = np.rint(values.astype(np.float64)*scale).astype(np.int32)
            parts = [pack(whole[r*side:(r+1)*side, c*side:(c+1)*side], 32) for r in range(rows) for c in range(cols)]
        head = json.dumps({"side": side, "cols": cols, "rows": rows, "scale": scale, "sizes": [len(p) for p in parts]},
                          separators=(",", ":")).encode()
        self.folder.mkdir(parents=True, exist_ok=True)
        path = self.path(x, y)
        fresh = path.with_name(path.name+".part")
        fresh.write_bytes(b"".join([MAGIC, struct.pack("<I", len(head)), head, *parts]))
        with self.guard:
            os.replace(fresh, path)
            self.heads.pop((x, y), None)
            for key in [k for k in self.open if k[:2] == (x, y)]:
                self.bytes -= self.open.pop(key).nbytes
            self.near.clear()
            self.ends = None

    def head(self, x, y):
        found = self.heads.get((x, y))
        if found is None:
            try:
                with self.path(x, y).open("rb") as stream:
                    start = stream.read(8)
                    if start[:4] != MAGIC:
                        raise ValueError(f"{self.path(x, y).as_posix()} is damaged. Import the region again.")
                    size = struct.unpack("<I", start[4:])[0]
                    found = json.loads(stream.read(size))
                found["at"] = np.concatenate([[0], np.cumsum(found["sizes"])])+8+size
            except FileNotFoundError:
                found = {"side": self.step, "scale": 0, "at": None}
            self.heads[x, y] = found
        return found

    def opened(self, x, y, col, row):
        """One block of a piece, or None where the piece has not come."""
        head = self.head(x, y)
        if head["at"] is None:
            return None
        key = x, y, col, row
        with self.guard:
            if key in self.open:
                self.open.move_to_end(key)
                return self.open[key]
        k = row*head["cols"]+col
        with self.path(x, y).open("rb") as stream:
            stream.seek(int(head["at"][k]))
            data = stream.read(head["sizes"][k])
        if self.colours:
            from PIL import Image
            with Image.open(BytesIO(data)) as picture:
                block = np.asarray(picture.convert("RGB"))
        else:
            block = (unpack(data, head["side"], 32).astype(np.int32)/head["scale"]).astype(np.float32)
        with self.guard:
            if key not in self.open:
                self.open[key] = block
                self.bytes += block.nbytes
                while self.bytes > KEPT:
                    self.bytes -= self.open.popitem(last=False)[1].nbytes
        return block

    def block(self, r0, r1, c0, c1):
        out = np.zeros((r1-r0, c1-c0, *self.shape[2:]), self.dtype)
        step = self.step
        for j in range(r0//step, (r1-1)//step+1):
            for i in range(c0//step, (c1-1)//step+1):
                x, y = i*self.piece, j*self.piece
                side = self.head(x, y)["side"]
                top, left = j*step, i*step
                for row in range((max(r0, top)-top)//side, (min(r1, top+step)-1-top)//side+1):
                    for col in range((max(c0, left)-left)//side, (min(c1, left+step)-1-left)//side+1):
                        found = self.opened(x, y, col, row)
                        if found is None:
                            continue
                        a, b = top+row*side, left+col*side
                        ya, yb, xa, xb = max(r0, a), min(r1, a+side), max(c0, b), min(c1, b+side)
                        out[ya-r0:yb-r0, xa-c0:xb-c0] = found[ya-a:yb-a, xa-b:xb-b]
        return out
