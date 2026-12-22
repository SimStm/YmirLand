"""The Explorer preview handler, called directly (never registered on this computer). Needs packaging/preview/build.cmd."""
import base64
import importlib.util
import json
import sys
from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image

from ymirland.project import Project

ROOT = Path(__file__).resolve().parents[1]
DLL = ROOT/"build"/"preview"/"ymirland_preview.dll"


def test_names_agree():
    """The class id lives in three files, and the installer registers what the source implements."""
    read = lambda *p: ROOT.joinpath(*p).read_text(encoding="utf-8")  # noqa: E731
    name = "7E0D6B0B-9C0E-4E5C-9A55-3B1B7A3A4F21"
    assert "{"+name+"}" in read("packaging", "preview", "ymirland_preview.cpp")
    assert "{{"+name+"}" in read("packaging", "ymirland.iss")
    assert name.lower() in read("scripts", "check_preview.py")
    assert "ymirland_preview.dll" in read("packaging", "ymirland.iss")
    assert "preview\\build.cmd" in read(".github", "workflows", "release.yml")


@pytest.mark.skipif(sys.platform != "win32" or not DLL.is_file(), reason="packaging/preview/build.cmd was not run")
def test_thumbnail():
    spec = importlib.util.spec_from_file_location("check_preview", ROOT/"scripts"/"check_preview.py")
    handler = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(handler)
    picture = Image.new("RGB", (640, 360), (200, 40, 40))
    picture.paste((30, 160, 60), (0, 180, 640, 360))
    jpeg = BytesIO()
    picture.save(jpeg, "JPEG", quality=95)
    view = base64.b64encode(jpeg.getvalue()).decode()
    write = lambda doc: json.dumps(Project.ordered(doc), indent=2).encode()  # noqa: E731
    doc = {"name": 'a "preview": trap', "format": "ymirland-project", "version": 1, "terrain": {"filler": "x"*3_000_000},
           "preview": {"map": "", "view": view}}
    for size, shape in ((96, (96, 72)), (256, (256, 192)), (1024, (480, 360))):  # never larger than it is
        made = handler.thumbnail(DLL, write(doc), size)
        assert made.size == shape
        top, bottom = made.getpixel((shape[0]//2, 5)), made.getpixel((shape[0]//2, shape[1]-5))
        assert top[0] > 180 > top[1] and bottom[1] > 140 > bottom[0]
    without = {k: v for k, v in doc.items() if k != "preview"}
    broken = {**doc, "preview": {"view": "AAAA"}}
    for bad in (write(without), write(broken), b"", b"\x00"*50, b'{"preview": {"view": "'):
        with pytest.raises(OSError):
            handler.thumbnail(DLL, bad)
