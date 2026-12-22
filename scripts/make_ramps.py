"""Makes ymirland/ramps.json: colour ramps sampled from open satellite imagery (Sentinel-2 cloudless 2016 by EOX, CC BY 4.0).

    python scripts/make_ramps.py [--sheet out/ramps.png]

Run by hand when the list of places changes; the app only reads the JSON. Each ramp is 256 colours of one real place,
ordered from dark to light ground, keeping the small differences between neighbouring colours that make a terrain look
natural. Tiles are cached in .cache/ramps, 9 per place.
"""
import argparse
import base64
import json
import math
import time
import urllib.request
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
CREDIT = ("Sentinel-2 cloudless by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016), "
          "CC BY 4.0 https://s2maps.eu")
URL = "https://e.tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/GoogleMapsCompatible/{z}/{y}/{x}.jpg"
# id, English, Portuguese, group, latitude, longitude
PLACES = [
    ("alpine-forest", "Alpine forest", "Floresta alpina", "green", 47.42, 11.12),
    ("tropical", "Tropical hills", "Morros tropicais", "green", -22.45, -43.00),
    ("cloud-forest", "Cloud forest", "Mata nublada", "green", -13.16, -72.54),
    ("boreal", "Boreal woods", "Mata boreal", "green", 61.60, 9.70),
    ("highland-moor", "Highland moor", "Charneca", "green", 57.15, -5.00),
    ("green-volcano", "Green volcano", "Vulcão verde", "green", -8.24, 114.35),
    ("meadow", "Mountain meadow", "Campo de altitude", "green", 42.75, 43.90),
    ("southern-range", "Southern range", "Serra do sul", "green", -28.30, -49.55),
    ("savanna", "Savanna", "Savana", "dry", -2.60, 35.10),
    ("cerrado", "Cerrado plateau", "Chapada do cerrado", "dry", -14.10, -47.60),
    ("mediterranean", "Mediterranean scrub", "Mato mediterrâneo", "dry", 37.10, -3.30),
    ("steppe", "Steppe", "Estepe", "dry", 43.20, 79.20),
    ("chaparral", "Dry shrubland", "Arbustos secos", "dry", 34.60, -119.30),
    ("outback", "Red outback", "Sertão vermelho", "red", -24.10, 132.60),
    ("canyon", "Layered canyon", "Cânion em camadas", "red", 36.10, -112.10),
    ("sandstone", "Red sandstone", "Arenito vermelho", "red", 38.20, -109.90),
    ("wadi", "Rose wadi", "Vale rosado", "red", 29.57, 35.42),
    ("rust-hills", "Rust hills", "Morros de ferrugem", "red", 39.95, 98.95),
    ("atlas", "Atlas slopes", "Encostas do Atlas", "red", 31.35, -6.10),
    ("sand-sea", "Sand sea", "Mar de areia", "sand", 27.30, 14.60),
    ("orange-dunes", "Orange dunes", "Dunas alaranjadas", "sand", -24.73, 15.35),
    ("pale-desert", "Pale desert", "Deserto claro", "sand", 27.35, 28.10),
    ("salt-edge", "Salt flat edge", "Borda de salar", "sand", -23.50, -68.20),
    ("stone-desert", "Stone desert", "Deserto de pedra", "sand", 23.30, 5.60),
    ("altiplano", "Altiplano", "Altiplano", "sand", -22.80, -67.80),
    ("granite", "Granite range", "Serra de granito", "rock", 36.58, -118.30),
    ("dolomite", "Pale limestone", "Calcário claro", "rock", 46.52, 11.85),
    ("dark-slate", "Dark slate", "Ardósia escura", "rock", 42.66, 0.65),
    ("high-karakoram", "High grey range", "Cordilheira cinza", "rock", 35.75, 76.40),
    ("bare-andes", "Bare Andes", "Andes nus", "rock", -32.60, -70.05),
    ("zagros", "Folded range", "Serra dobrada", "rock", 31.50, 50.40),
    ("basalt", "Basalt field", "Campo de basalto", "volcanic", 64.05, -18.90),
    ("black-lava", "Black lava", "Lava negra", "volcanic", 19.45, -155.55),
    ("ash-island", "Ash island", "Ilha de cinzas", "volcanic", 28.27, -16.63),
    ("old-crater", "Old crater", "Cratera antiga", "volcanic", 25.40, 17.45),
    ("ice-cap", "Ice cap edge", "Borda de geleira", "ice", 64.35, -16.90),
    ("fjord-ice", "Fjord ice", "Gelo de fiorde", "ice", 69.20, -50.00),
    ("patagonia-ice", "Southern ice field", "Campo de gelo sul", "ice", -49.30, -73.15),
    ("arctic-tundra", "Arctic tundra", "Tundra ártica", "ice", 78.20, 16.00),
    ("snow-peaks", "Snow peaks", "Picos nevados", "ice", 45.90, 6.95),
]
Z = 11


def tile(z, x, y):
    path = ROOT / ".cache" / "ramps" / f"{z}-{x}-{y}.jpg"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(URL.format(z=z, x=x, y=y), headers={"User-Agent": "terrain-ramps/1"})
        path.write_bytes(urllib.request.urlopen(request, timeout=30).read())
        time.sleep(.05)
    return np.asarray(Image.open(path).convert("RGB"), np.float32)


def patch(lat, lon):
    n = 2 ** Z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return np.vstack([np.hstack([tile(Z, x + dx, y + dy) for dx in (-1, 0, 1)]) for dy in (-1, 0, 1)])


def ramp(rgb, seed, ice):
    pixels = rgb.reshape(-1, 3)
    if not ice:  # bright sand is overexposed in the mosaic: a clipped channel shifts the hue, so those pixels go
        peak = pixels.max(1)
        pixels = pixels[peak <= max(246, np.percentile(peak, 3))]
    blue = (pixels[:, 2] > pixels[:, 0] * 1.35) & (pixels.sum(1) < 170)  # open water
    pixels = pixels[~blue]
    light = pixels @ np.array([.2126, .7152, .0722], np.float32)
    order = np.argsort(light, kind="stable")
    low, high = int(len(order) * .02), int(len(order) * .985)
    chunks = np.array_split(order[low:high], 256)
    rng = np.random.default_rng(seed)
    # A few pixels per step: the mean of all of them would lose the grain, one alone would be noise.
    colours = np.array([pixels[rng.choice(c, 5)].mean(0) for c in chunks])
    smooth = np.array([pixels[c].mean(0) for c in chunks])
    colours = smooth + (colours - smooth) * .4
    # The mosaic is dark: stretch to a daylight range, one gain for every channel so the hue stays.
    top = np.percentile(colours.max(1), 97)
    colours *= min(2.1, 225 / max(top, 1))
    # A place of one tone still needs shade and light: spread it to at least a third of the range.
    level = colours.max(1)
    span = level[-6:].mean() - level[:6].mean()
    if span < 85:
        colours *= np.linspace(1 - (85 - span) / 225, 1, 256)[:, None]
    # Never clip: scale the whole colour down when one channel would pass white.
    colours *= np.minimum(1, 250 / np.maximum(colours.max(1), 1))[:, None]
    return np.rint(colours).astype(np.uint8)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sheet")
    args = parser.parse_args()
    rows, strips = [], []
    for i, (key, en, pt, group, lat, lon) in enumerate(PLACES):
        colours = ramp(patch(lat, lon), i, group == "ice")
        strips.append((key, colours))
        rows.append({"id": key, "name": {"en": en, "pt": pt}, "group": group,
                     "rgb": base64.b64encode(colours.tobytes()).decode()})
        print(key)
    (ROOT / "ymirland" / "ramps.json").write_text(
        json.dumps({"credit": CREDIT, "ramps": rows}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if args.sheet:
        sheet = Image.new("RGB", (1180, 30 * ((len(strips) + 1) // 2)))
        draw = ImageDraw.Draw(sheet)
        for i, (key, colours) in enumerate(strips):
            x, y = 590 * (i % 2), 30 * (i // 2)
            sheet.paste(Image.fromarray(colours[None]).resize((460, 28), Image.Resampling.NEAREST), (x + 120, y))
            draw.text((x + 4, y + 8), key, fill="white")
        sheet.save(args.sheet)


if __name__ == "__main__":
    main()
