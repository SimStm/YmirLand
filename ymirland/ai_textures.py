"""Tileable material textures from a text prompt through OpenRouter, with the key saved in Preferences → API keys.

Billed to the user's OpenRouter account, so it runs only on an explicit request (``generate_texture``). The image is
made seamless with a half-offset cross-fade, a normal map is derived from its luminance, and both are written to
``textures/<key>/albedo.png`` and ``normal.png`` in the app folder: the layout the Unity city importer reads next to
city.json.
"""
from __future__ import annotations

import base64
import json
import re
from io import BytesIO
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image

from . import keys
from .features import FeatureError

ENDPOINT = "https://openrouter.ai/api/v1/images"
MODEL = "google/gemini-3.1-flash-image"
PROMPT = ("Seamless tileable texture, orthographic top-down photo, flat even lighting, no shadows, no perspective, "
          "no text, no border, fills the whole frame: {subject}")


def seamless(img: np.ndarray) -> np.ndarray:
    """Cross-fade with a copy rolled by half a tile: its edges come from the middle of the image, which wraps cleanly."""
    h, w = img.shape[:2]
    shifted = np.roll(img, (h//2, w//2), axis=(0, 1))
    y = np.minimum(np.arange(h), np.arange(h)[::-1]) / (h*.25)
    x = np.minimum(np.arange(w), np.arange(w)[::-1]) / (w*.25)
    weight = np.clip(np.minimum.outer(y, x), 0, 1)[..., None]
    return img*weight + shifted*(1-weight)


def normal_from(img: np.ndarray, strength=2.0) -> np.ndarray:
    """Tangent-space normal map (OpenGL, +Y up) from the luminance of a tileable image, wrapping at the edges."""
    lum = img[..., :3] @ np.array([.299, .587, .114])
    for _ in range(2):  # light blur: luminance is not height, keep only the broad shapes
        lum = (lum + np.roll(lum, 1, 0) + np.roll(lum, -1, 0) + np.roll(lum, 1, 1) + np.roll(lum, -1, 1)) / 5
    dx = (np.roll(lum, -1, 1) - np.roll(lum, 1, 1)) * strength
    dy = (np.roll(lum, -1, 0) - np.roll(lum, 1, 0)) * strength
    n = np.stack([-dx, dy, np.ones_like(lum)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n*.5 + .5


def _request(key: str, model: str, prompt: str, opener) -> bytes:
    body = json.dumps({"model": model, "prompt": prompt}).encode()
    req = Request(ENDPOINT, data=body, headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                                                "User-Agent": keys.AGENT})
    try:
        with opener(req, timeout=180) as response:
            answer = json.loads(response.read(40_000_001))
    except HTTPError as e:
        if e.code in (401, 403):
            raise FeatureError(f"OpenRouter refused the saved key (HTTP {e.code}). Test it in Preferences → API keys.", 400) from None
        detail = ""
        try:
            detail = json.loads(e.read(20000)).get("error", {}).get("message", "")
        except (ValueError, AttributeError, OSError):
            pass
        raise FeatureError(f"OpenRouter answered HTTP {e.code}" + (f": {detail}" if detail else ""), 502) from None
    except (URLError, OSError, ValueError) as e:
        raise FeatureError(f"Could not reach OpenRouter: {getattr(e, 'reason', e)}", 502) from None
    images = answer.get("data") or []
    if not images:
        raise FeatureError("OpenRouter returned no image.", 502)
    first = images[0]
    if first.get("b64_json"):
        return base64.b64decode(first["b64_json"])
    url = first.get("url", "")
    if not url.startswith("https://"):
        raise FeatureError("OpenRouter returned no image.", 502)
    with opener(Request(url, headers={"User-Agent": keys.AGENT}), timeout=120) as response:
        return response.read(40_000_001)


def generate(ctx, name: str, subject: str, model: str = MODEL, size: int = 1024, normal: bool = True, opener=None) -> dict:
    if not re.fullmatch(r"[a-z0-9_]{1,64}", name):
        raise FeatureError("Texture key: lowercase letters, digits and _ (like road_asphalt_new).")
    key = keys.get(ctx, "openrouter")
    data = _request(key, model, PROMPT.format(subject=subject.strip()), opener or urlopen)
    try:
        with Image.open(BytesIO(data)) as source:
            rgb = source.convert("RGB")
    except (OSError, ValueError) as e:
        raise FeatureError(f"OpenRouter returned an unreadable image ({e}).", 502) from None
    side = min(rgb.size)
    rgb = rgb.crop(((rgb.width-side)//2, (rgb.height-side)//2, (rgb.width+side)//2, (rgb.height+side)//2))
    rgb = rgb.resize((size, size), Image.LANCZOS)
    tile = seamless(np.asarray(rgb, np.float32) / 255)
    folder = ctx.home.path / "textures" / name
    folder.mkdir(parents=True, exist_ok=True)
    albedo = Image.fromarray(np.rint(np.clip(tile, 0, 1)*255).astype(np.uint8))
    albedo.save(folder / "albedo.png")
    files = ["albedo.png"]
    if normal:
        Image.fromarray(np.rint(normal_from(tile)*255).astype(np.uint8)).save(folder / "normal.png")
        files.append("normal.png")
    (folder / "source.json").write_text(json.dumps({"provider": "openrouter", "model": model, "subject": subject,
                                                    "size": size}, indent=2), "utf-8")
    preview = BytesIO()
    albedo.resize((256, 256)).save(preview, "PNG")
    return {"folder": str(folder), "files": files, "model": model,
            "preview": base64.b64encode(preview.getvalue()).decode("ascii")}
