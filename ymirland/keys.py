"""API keys for optional providers: saved in the app folder, protected for the current Windows user, never returned.

Every provider here is optional. The default extract uses public sources only (``geography.py``). A key is stored in
``config/keys.json``: on Windows it is sealed with DPAPI (only this Windows account can read it back); elsewhere it is
kept in a file only the owner may read. An environment variable (``YMIRLAND_KEY_<PROVIDER>``) wins over the saved key
and is never written. Features return the provider, a masked hint (last four characters), where the key comes from and
the result of the last test; never the key itself.
"""
from __future__ import annotations

import base64
import ctypes
import json
import os
import sys
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .features import FeatureError

AGENT = "YmirLand/0.1 (https://forge.sims.dev.br/ymirland/)"
LOCK = threading.Lock()

# name, what it adds, where to get a key, terms the user accepts, and a cheap request that only answers with a valid key.
PROVIDERS: dict[str, dict] = {
    "maptiler": {
        "name": "MapTiler",
        "uses": ["elevation", "imagery"],
        "signup": "https://cloud.maptiler.com/account/keys/",
        "terms": "https://www.maptiler.com/terms/",
        "credit": "© MapTiler https://www.maptiler.com/copyright/ © OpenStreetMap contributors",
    },
    "opentopography": {
        "name": "OpenTopography",
        "uses": ["elevation"],
        "signup": "https://portal.opentopography.org/myopentopo",
        "terms": "https://opentopography.org/citations",
        "credit": "Copernicus GLO-30 DEM © DLR e.V. 2010-2014 and © Airbus 2014-2018, via OpenTopography",
    },
    "openrouter": {
        "name": "OpenRouter",
        "uses": ["textures"],
        "signup": "https://openrouter.ai/settings/keys",
        "terms": "https://openrouter.ai/terms",
        "credit": "",
    },
}


def _check_request(provider: str, key: str) -> Request:
    if provider == "maptiler":
        return Request("https://api.maptiler.com/tiles/terrain-rgb-v2/tiles.json?" + urlencode({"key": key}),
                       headers={"User-Agent": AGENT})
    if provider == "opentopography":
        # A one-pixel area: the API answers 401 for a wrong key before doing any work.
        query = {"demtype": "COP30", "south": 0, "north": 0.0003, "west": 0, "east": 0.0003, "outputFormat": "GTiff",
                 "API_Key": key}
        return Request("https://portal.opentopography.org/API/globaldem?" + urlencode(query),
                       headers={"User-Agent": AGENT})
    if provider == "openrouter":
        return Request("https://openrouter.ai/api/v1/key",
                       headers={"User-Agent": AGENT, "Authorization": "Bearer " + key})
    raise FeatureError(f"unknown provider {provider!r}", 404)


# ---- sealing -----------------------------------------------------------------------------------------------------------


class _Blob(ctypes.Structure):
    _fields_ = [("cbData", ctypes.c_uint32), ("pbData", ctypes.POINTER(ctypes.c_char))]


def _dpapi(data: bytes, protect: bool) -> bytes:
    crypt = ctypes.windll.crypt32  # type: ignore[attr-defined]
    buffer = ctypes.create_string_buffer(data, len(data))
    source, target = _Blob(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char))), _Blob()
    call = crypt.CryptProtectData if protect else crypt.CryptUnprotectData
    # CRYPTPROTECT_UI_FORBIDDEN (1): never show a prompt.
    if not call(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(target)):
        raise FeatureError("Windows could not open the saved key (was it saved by another user?)", 500)
    try:
        return ctypes.string_at(target.pbData, target.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(target.pbData)  # type: ignore[attr-defined]


def seal(key: str) -> dict:
    if sys.platform == "win32":
        return {"scheme": "dpapi", "data": base64.b64encode(_dpapi(key.encode(), True)).decode("ascii")}
    return {"scheme": "plain", "data": key}


def unseal(entry: dict) -> str:
    if entry.get("scheme") == "dpapi":
        return _dpapi(base64.b64decode(entry["data"]), False).decode()
    return str(entry.get("data", ""))


# ---- store -------------------------------------------------------------------------------------------------------------


def _file(ctx):
    return ctx.home.config / "keys.json"


def _load(ctx) -> dict:
    path = _file(ctx)
    try:
        data = json.loads(path.read_text("utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(ctx, data: dict) -> None:
    path = _file(ctx)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2), "utf-8")
    if sys.platform != "win32":
        os.chmod(temp, 0o600)
    os.replace(temp, path)


def _env(provider: str) -> str:
    return os.environ.get("YMIRLAND_KEY_" + provider.upper(), "").strip()


def _known(provider: str) -> None:
    if provider not in PROVIDERS:
        raise FeatureError(f"unknown provider {provider!r}; known: {', '.join(PROVIDERS)}", 404)


def get(ctx, provider: str) -> str:
    """The key for a provider, or an error that says how to add one. Used only by the code that calls the provider."""
    _known(provider)
    key = _env(provider)
    if not key:
        entry = _load(ctx).get(provider)
        key = unseal(entry) if entry else ""
    if not key:
        raise FeatureError(f"No {PROVIDERS[provider]['name']} key. Add one in Preferences → API keys "
                           f"(or the save_key feature).", 400)
    return key


def has(ctx, provider: str) -> bool:
    return bool(_env(provider)) or provider in _load(ctx)


def _hint(key: str) -> str:
    return "••••" + key[-4:] if len(key) >= 8 else "••••"


def describe(ctx) -> list[dict]:
    data = _load(ctx)
    rows = []
    for provider, info in PROVIDERS.items():
        entry = data.get(provider)
        env = _env(provider)
        row = {"provider": provider, "name": info["name"], "uses": info["uses"], "signup": info["signup"],
               "terms": info["terms"], "source": "env" if env else "saved" if entry else "none"}
        if entry:
            row.update({k: entry[k] for k in ("hint", "saved", "checked", "status", "message") if k in entry})
            row["protected"] = entry.get("scheme") == "dpapi"
        if env:
            row["hint"] = _hint(env)
        rows.append(row)
    return rows


def _probe(provider: str, key: str, opener=None) -> tuple[str, str]:
    """``(status, message)``: ok, invalid (the provider refused the key) or error (could not tell)."""
    opener = opener or urlopen
    try:
        with opener(_check_request(provider, key), timeout=20) as response:
            body = response.read(200_001)
    except HTTPError as e:
        if e.code in (401, 403):
            return "invalid", f"{PROVIDERS[provider]['name']} refused the key (HTTP {e.code})"
        return "error", f"{PROVIDERS[provider]['name']} answered HTTP {e.code}"
    except (URLError, OSError) as e:
        return "error", f"Could not reach {PROVIDERS[provider]['name']}: {getattr(e, 'reason', e)}"
    if provider == "openrouter":
        try:
            info = json.loads(body).get("data", {})
        except ValueError:
            return "error", "Unexpected answer"
        limit = info.get("limit_remaining")
        return "ok", "Valid" + (f" · {limit:.2f} credits left on this key" if isinstance(limit, (int, float)) else "")
    if provider == "opentopography" and body[:2] not in (b"II", b"MM"):
        return "error", "Unexpected answer: " + body[:120].decode("utf-8", "replace")
    return "ok", "Valid"


def _record(ctx, provider: str, status: str, message: str) -> None:
    data = _load(ctx)
    if provider in data:
        data[provider].update({"checked": time.strftime("%Y-%m-%dT%H:%M:%S"), "status": status, "message": message})
        _save(ctx, data)


def save(ctx, provider: str, key: str, test: bool = True, opener=None) -> dict:
    _known(provider)
    key = key.strip()
    if len(key) < 8 or any(c.isspace() for c in key):
        raise FeatureError("That does not look like a key (at least 8 characters, no spaces).")
    status, message = _probe(provider, key, opener) if test else ("unchecked", "")
    if status == "invalid":
        raise FeatureError(message + ". Nothing was saved.", 400)
    with LOCK:
        data = _load(ctx)
        data[provider] = {**seal(key), "hint": _hint(key), "saved": time.strftime("%Y-%m-%dT%H:%M:%S"),
                          "status": status, "message": message}
        if test:
            data[provider]["checked"] = data[provider]["saved"]
        _save(ctx, data)
    return {"provider": provider, "status": status, "message": message, "keys": describe(ctx)}


def test(ctx, provider: str, opener=None) -> dict:
    key = get(ctx, provider)
    status, message = _probe(provider, key, opener)
    with LOCK:
        _record(ctx, provider, status, message)
    return {"provider": provider, "status": status, "message": message, "keys": describe(ctx)}


def delete(ctx, provider: str) -> dict:
    _known(provider)
    with LOCK:
        data = _load(ctx)
        removed = data.pop(provider, None) is not None
        _save(ctx, data)
    return {"provider": provider, "removed": removed, "keys": describe(ctx)}
