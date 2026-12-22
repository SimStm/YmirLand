"""Build the program icons (packaging/ymirland.ico and packaging/ymirland.icns) from the app's own icon.

A development tool, run only when the icon changes; the results are committed::

    .venv/Scripts/python scripts/make_icons.py

The source is ``web/public/brand/app-icon.svg`` (the same file as the page's title bar and favicon). Pillow does not
draw SVG, so the file is drawn once at 1024 px by a headless Edge, Chrome or Chromium (set YMIRLAND_BROWSER to pick
one) on a transparent background; ``--png FILE`` skips that step and uses a square transparent PNG instead.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "web" / "public" / "brand" / "app-icon.svg"
OUT = ROOT / "packaging"
ICO_SIZES = [16, 24, 32, 48, 64, 128, 256]
ICNS_SIZES = [16, 32, 64, 128, 256, 512, 1024]
BROWSERS = [
    os.environ.get("YMIRLAND_BROWSER", ""),
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/microsoft-edge",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]


def find_browser() -> str:
    for candidate in BROWSERS:
        if candidate and Path(candidate).exists():
            return candidate
    for name in ("msedge", "google-chrome", "chromium", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    raise SystemExit("no Edge, Chrome or Chromium found: set YMIRLAND_BROWSER or pass --png")


def render_svg(size: int = 1024) -> Image.Image:
    """The SVG at size x size on a transparent background, drawn by a headless browser."""
    with tempfile.TemporaryDirectory() as scratch:
        page = Path(scratch) / "icon.html"
        shot = Path(scratch) / "icon.png"
        page.write_text(
            f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;background:transparent}}'
            f'img{{display:block;width:{size}px;height:{size}px}}</style><img src="{SVG.as_uri()}">',
            encoding="utf-8")
        subprocess.run(
            [find_browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
             "--default-background-color=00000000", f"--window-size={size},{size}", f"--screenshot={shot}",
             f"--user-data-dir={Path(scratch) / 'profile'}", page.as_uri()],
            check=True, capture_output=True, timeout=120)
        image = Image.open(shot).convert("RGBA")
        image.load()
    if image.size != (size, size):
        image = image.crop((0, 0, size, size))
    return image


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--png", help="a square transparent PNG to use instead of drawing the SVG")
    args = parser.parse_args(argv)
    base = Image.open(args.png).convert("RGBA") if args.png else render_svg()
    if base.width != base.height:
        raise SystemExit("the icon must be square")
    base = base.resize((1024, 1024), Image.LANCZOS) if base.width != 1024 else base
    OUT.mkdir(exist_ok=True)
    ico = OUT / "ymirland.ico"
    base.save(ico, format="ICO", sizes=[(s, s) for s in ICO_SIZES])
    icns = OUT / "ymirland.icns"
    base.save(icns, format="ICNS", sizes=[(s, s) for s in ICNS_SIZES])
    print(f"{ico.relative_to(ROOT)}: {ico.stat().st_size} bytes, sizes {ICO_SIZES}")
    print(f"{icns.relative_to(ROOT)}: {icns.stat().st_size} bytes, sizes {ICNS_SIZES}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
