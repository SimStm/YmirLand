"""Height files of other tools: each format written here from its public description, never from another app's files."""
import base64
import io
import struct

import numpy as np
import pytest
from PIL import Image

from ymirland import api  # noqa: F401 (registers the features)
from ymirland.features import Context, FeatureError, run
from ymirland.height_files import node, read
from ymirland.home import Home
from ymirland.terrain import evaluate


def ramp(rows=33, columns=33):
    """Rises to the south and a little to the east, so a flipped or turned grid shows."""
    y, x = np.mgrid[0:rows, 0:columns]
    return (100+y*10+x).astype(np.float32)


def heights(answer, size=257):
    return evaluate({"nodes": [{"op": "heightfile", "amount": 100, **answer["node"]}], "output": 0}, size=size)


def ter(z, step=20.):
    rows, columns = z.shape
    tall = int(np.ceil(z.max()/step))*2
    body = np.rint(z[::-1]/step*65536/tall).astype("<i2").tobytes()
    return (b"TERRAGENTERRAIN SIZE"+struct.pack("<hh", min(rows, columns)-1, 0)+b"XPTS"+struct.pack("<hh", columns, 0)
            + b"YPTS"+struct.pack("<hh", rows, 0)+b"SCAL"+struct.pack("<3f", step, step, step)
            + b"ALTW"+struct.pack("<hh", tall, 0)+body+b"EOF ")


def asc(z, step=20, hole=None):
    z = z.copy()
    if hole:
        z[hole] = -9999
    head = f"ncols {z.shape[1]}\nnrows {z.shape[0]}\nxllcorner 0\nyllcorner 0\ncellsize {step}\nNODATA_value -9999\n"
    return (head+"\n".join(" ".join(map(str, row)) for row in z)).encode()


def tif(z):
    out = io.BytesIO()
    Image.fromarray(z).save(out, "TIFF")
    return out.getvalue()


@pytest.mark.parametrize("name,data,width", [
    ("Hill.TER", ter(ramp()), 640), ("hill.asc", asc(ramp(), hole=(4, 4)), 640), ("hill.r32", ramp().astype("<f4").tobytes(), None),
    ("N00E000.hgt", ramp().astype(">i2").tobytes(), 111320), ("hill.tif", tif(ramp()), None)])
def test_metric_files(name, data, width):
    answer = node(name, data)
    assert answer["node"].get("width_m") == width and not answer["cropped"]
    h = heights(answer)
    assert h[0, 0] == pytest.approx(100, abs=2) and h[-1, -1] == pytest.approx(452, abs=2)
    assert h[-1, 0] == pytest.approx(420, abs=3) and h[0, -1] == pytest.approx(132, abs=3)  # neither flipped nor turned


def test_grids_without_metres_use_the_terrain_height():
    z = (ramp()-100)/352
    for name in ("a.r16", "a.raw"):
        answer = node(name, np.rint(z*65535).astype("<u2").tobytes())
        assert set(answer["node"]) == {"image"} and heights(answer).max() == pytest.approx(600, abs=1)
    assert "low" not in node("a.r32", z.astype("<f4").tobytes())["node"]


def test_a_grid_that_is_not_square_keeps_its_middle():
    answer = node("wide.ter", ter(ramp(33, 65)))
    assert answer["cropped"] and answer["source"] == [65, 33] and answer["node"]["width_m"] == 640
    assert heights(answer)[0, 0] == pytest.approx(116, abs=2)


def test_large_grids_are_reduced_to_fit_a_project():
    noise = np.random.default_rng(1).integers(0, 65535, (2100, 2100)).astype("<u2")  # the worst case for a PNG
    answer = node("noise.r16", noise.tobytes())
    assert answer["size"] == 1025 and len(answer["node"]["image"]) <= 6_000_000


@pytest.mark.parametrize("name,data", [
    ("a.ter", b"TERRAGENTERRAIN SIZE"), ("a.ter", b"nope"), ("a.ter", ter(ramp())[:200]), ("a.asc", b"ncols 3\nnrows 3\n1 2"),
    ("a.asc", b"ncols x"), ("a.hgt", b"123"), ("a.r16", b"\x00"*10), ("a.tif", b"II*\x00"), ("a.doc", b""), ("a.asc", b""),
    ("a.r32", np.full((4, 4), np.nan, "<f4").tobytes())])
def test_damaged_files_are_refused(name, data):
    with pytest.raises(FeatureError):
        node(name, data)


def test_feature(tmp_path):
    ctx = Context(Home(tmp_path/"home"))
    path = tmp_path/"hill.ter"
    path.write_bytes(ter(ramp()))
    by_path = run(ctx, "read_height_file", {"file": str(path)})
    sent = {"name": "hill.ter", "data": base64.b64encode(path.read_bytes()).decode()}
    assert by_path == run(ctx, "read_height_file", sent)
    assert read("hill.ter", path.read_bytes()).z.shape == (33, 33)
    with pytest.raises(FeatureError):
        run(ctx, "read_height_file", {"name": "hill.ter"})
    closed = Context(Home(tmp_path/"home"), caller="mcp", unrestricted=False)
    with pytest.raises(FeatureError):
        run(closed, "read_height_file", {"file": str(path)})
