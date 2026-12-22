"""Map services the user adds: tiles (XYZ) or WMS, for imagery or elevation. Used like the built-in sources.

The app ships no address of a restricted service and does not judge the user's rights: whoever adds a source gives its
credit line and confirms that its terms allow exporting. Both go with every area made from it. Sources live in
``config/sources.json``; a key is sealed like the ones in ``keys.py``, written as ``{key}`` in the address, and never
returned.

An address is user input that this computer then requests, so every connection (redirects included) is checked at the
moment it opens: only public internet addresses, never this computer or the local network (``guarded_open``).
"""
from __future__ import annotations

import base64
import http.client
import ipaddress
import json
import os
import re
import socket
import ssl
import sys
import time
import unicodedata
from io import BytesIO
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import (HTTPDefaultErrorHandler, HTTPErrorProcessor, HTTPHandler, HTTPRedirectHandler, HTTPSHandler,
                            OpenerDirector)

import numpy as np
from PIL import Image

from . import keys
from .features import FeatureError

PREFIX = "custom:"
KINDS = ("imagery", "elevation")
SERVICES = ("xyz", "wms")
ENCODINGS = ("terrarium", "terrain_rgb")
MAX_SOURCES = 32
MAX_SIDE = 2048  # pixels of one tile
SECRET_NAMES = re.compile(r"(^|[_-])(key|apikey|api_key|token|access_token|accesstoken|secret|signature|sig|password|auth)$", re.I)
WMS_OWN = {"service", "request", "version", "layers", "styles", "crs", "srs", "bbox", "width", "height", "format", "transparent"}


# ---- connections -------------------------------------------------------------------------------------------------------


def public_address(text: str) -> bool:
    address = ipaddress.ip_address(text.partition("%")[0])
    if address.version == 6:
        if address.ipv4_mapped:
            address = address.ipv4_mapped
        elif address in ipaddress.ip_network("64:ff9b::/96"):  # NAT64: an IPv4 address in the last 32 bits
            address = ipaddress.ip_address(int(address) & 0xFFFFFFFF)
        elif address.sixtofour or address.teredo:
            return False
    return address.is_global and not address.is_multicast


def _connect(address, timeout=socket._GLOBAL_DEFAULT_TIMEOUT, source_address=None, **_):
    """``socket.create_connection`` to public addresses only. The address checked is the one connected to, so a host
    name that changes its answer between a check and the request gains nothing."""
    host, port = address
    failure = None
    for family, kind, protocol, _, place in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM):
        if not public_address(place[0]):
            raise FeatureError(f"{host} is on this computer or on the local network. A source must be a public address.", 403)
        connection = socket.socket(family, kind, protocol)
        try:
            if timeout is not socket._GLOBAL_DEFAULT_TIMEOUT:
                connection.settimeout(timeout)
            connection.connect(place)
            return connection
        except OSError as e:
            connection.close()
            failure = e
    raise failure or OSError(f"No address for {host}")


class _Http(http.client.HTTPConnection):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._create_connection = _connect


class _Https(http.client.HTTPSConnection):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._create_connection = _connect


class _HttpHandler(HTTPHandler):
    def http_open(self, request):
        return self.do_open(_Http, request)


class _HttpsHandler(HTTPSHandler):
    def https_open(self, request):
        return self.do_open(_Https, request, context=ssl.create_default_context())


class _Redirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if req.type == "https" and not newurl.lower().startswith("https:"):
            raise HTTPError(req.full_url, code, "redirected to an address without HTTPS", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _opener():
    out = OpenerDirector()  # not build_opener: no file:, ftp:, data: or environment proxy
    for handler in (_HttpHandler, _HttpsHandler, _Redirects, HTTPErrorProcessor, HTTPDefaultErrorHandler):
        out.add_handler(handler())
    return out


def guarded_open(request, timeout=25):
    return _opener().open(request, timeout=timeout)


# ---- addresses ---------------------------------------------------------------------------------------------------------


def _checked_url(service: str, url: str, has_key: bool) -> str:
    url = url.strip()
    try:
        parts = urlsplit(url)
        host = (parts.hostname or "").rstrip(".").lower()
        parts.port
    except ValueError:
        raise FeatureError("That is not a valid address.") from None
    if parts.scheme not in ("http", "https") or not host or any(c.isspace() for c in url):
        raise FeatureError("The address must start with https:// (or http://) and have no spaces.")
    if parts.username or parts.password:
        raise FeatureError("Do not put a user name or password in the address.")
    if "{" in parts.netloc or parts.fragment:
        raise FeatureError("The address cannot have {…} in the server name, or a # part.")
    try:
        local = not public_address(host)
    except ValueError:
        local = host == "localhost" or host.endswith((".localhost", ".local", ".internal", ".lan")) or "." not in host
    if local:
        raise FeatureError("A source must be a public address, not this computer or the local network.", 403)
    found = re.findall(r"\{([^{}]*)\}", url)
    allowed = {"key"} | ({"z", "x", "y", "-y"} if service == "xyz" else set())
    if set(found) - allowed or url.count("{") != len(found) or url.count("}") != len(found):
        raise FeatureError("Only " + ", ".join("{%s}" % a for a in sorted(allowed)) + " can stand in the address.")
    if service == "xyz" and not ({"z", "x"} <= set(found) and len({"y", "-y"} & set(found)) == 1):
        raise FeatureError("A tile address needs {z}, {x} and {y} (or {-y} when rows count from the south).")
    if service == "wms":
        kept = [p for p in parts.query.split("&") if p and p.partition("=")[0].lower() not in WMS_OWN]
        url = f"{parts.scheme}://{parts.netloc}{parts.path}" + ("?" + "&".join(kept) if kept else "")
    for pair in urlsplit(url).query.split("&"):
        name, _, value = pair.partition("=")
        if SECRET_NAMES.search(name) and value and value != "{key}":
            raise FeatureError(f"The address carries a key in {name!r}. Write {name}={{key}} there and put the key in "
                               "its own field, so it is kept sealed.")
    if has_key != ("{key}" in url):
        raise FeatureError("The address has {key}: fill in the key." if not has_key else
                           "Write {key} in the address where the key goes.")
    if has_key and parts.scheme != "https":
        raise FeatureError("A source with a key must use https://.")
    return url


def _xyz_url(source, z, x, y, secret):
    values = {"z": z, "x": x, "y": y, "-y": 2**z-1-y, "key": secret}
    return re.sub(r"\{(z|x|y|-y|key)\}", lambda m: str(values[m[1]]), source["url"])


def _wms_url(source, box, width, height, secret, *, crs, form, mask=False):
    """GetMap. ``box`` is west, south, east, north; WMS 1.3.0 wants latitude first in EPSG:4326."""
    version = source.get("version", "1.3.0")
    w, s, e, n = box
    order = (s, w, n, e) if version == "1.3.0" and crs == "EPSG:4326" else (w, s, e, n)
    query = {"SERVICE": "WMS", "VERSION": version, "REQUEST": "GetMap", "LAYERS": source["layer"], "STYLES": "",
             "CRS" if version == "1.3.0" else "SRS": crs, "BBOX": ",".join(map(str, order)), "WIDTH": width,
             "HEIGHT": height, "FORMAT": "image/png" if mask else form, **({"TRANSPARENT": "TRUE"} if mask else {})}
    base = source["url"].replace("{key}", secret)
    return base + ("&" if "?" in base else "?") + urlencode(query)


# ---- store -------------------------------------------------------------------------------------------------------------


def _file(ctx):
    return ctx.home.config / "sources.json"


def _load(ctx) -> dict:
    try:
        data = json.loads(_file(ctx).read_text("utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError, AttributeError):  # AttributeError: a caller without an app folder (scripts)
        return {}


def _save(ctx, data: dict) -> None:
    path = _file(ctx)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False), "utf-8")
    if sys.platform != "win32":
        os.chmod(temp, 0o600)
    os.replace(temp, path)


def is_custom(name: str) -> bool:
    return name.startswith(PREFIX)


def get(ctx, name: str, kind: str = "") -> dict:
    source = _load(ctx).get(name)
    if source is None or (kind and source["kind"] != kind):
        raise FeatureError(f"There is no {kind or 'custom'} source {name!r}. List them with list_sources.", 404)
    return {**source, "id": name}


def _row(name: str, source: dict) -> dict:
    return {"id": name, **{k: v for k, v in source.items() if k != "key"}, "has_key": "key" in source}


def describe(ctx, kind: str = "") -> list[dict]:
    return [_row(name, s) for name, s in _load(ctx).items() if not kind or s["kind"] == kind]


def secret_of(source) -> str:
    return quote(keys.unseal(source["key"]), safe="") if "key" in source else ""


def summary(source) -> dict:
    """What an area made from this source records: no address, only its server."""
    return {"id": source["id"], "name": source["name"], "host": urlsplit(source["url"]).hostname,
            "credit": source["credit"], "rights_confirmed": source["rights_confirmed"]}


# ---- reading -----------------------------------------------------------------------------------------------------------


def _get(ctx, source, url, secret, **options):
    """One response through the app's download cache, over a guarded connection."""
    from . import geography
    try:
        return geography.fetch(ctx, url, secret=secret, open_url=guarded_open, **{"limit": 24_000_000, "timeout": 40, **options})
    except FeatureError as e:
        if "refused the saved key" in str(e):
            raise FeatureError(f"{source['name']} refused its key.") from None
        raise


def _picture(data: bytes, secret: str = "") -> Image.Image:
    """A tile as an image, or an error that quotes what the server said instead (WMS reports errors as text)."""
    try:
        picture = Image.open(BytesIO(data), formats=("PNG", "JPEG", "WEBP", "GIF", "TIFF"))
        if max(picture.size) > MAX_SIDE:
            raise FeatureError(f"The server sent a tile of {picture.width} x {picture.height} pixels (at most {MAX_SIDE}).")
        picture.load()
        return picture
    except (OSError, ValueError, SyntaxError):
        said = re.sub(r"<[^>]*>|\s+", " ", data[:2000].decode("utf-8", "replace"))
        said = " ".join("".join(c for c in said if c.isprintable()).split())[:160]
        if secret:
            said = said.replace(secret, "…")
        raise FeatureError("The server did not send an image" + (f": {said}" if said and "\ufffd" not in said else ".")) from None


def tile(ctx, source, z, x, y, secret=None, **options):
    """One XYZ tile as an image, or None where the service has none (404, 204 or an empty answer)."""
    secret = secret_of(source) if secret is None else secret
    try:
        data = _get(ctx, source, _xyz_url(source, z, x, y, secret), secret, **options)
    except HTTPError as e:
        if e.code in (404, 410):
            return None
        raise
    return _picture(data, secret) if data else None


def decode(picture: Image.Image, encoding: str) -> np.ndarray:
    """Heights of a tile; NaN where it has no data (transparent, or a value no place on Earth has)."""
    from . import geography
    rgba = np.asarray(picture.convert("RGBA"))
    heights = (geography.terrarium if encoding == "terrarium" else geography.terrain_rgb)(rgba[..., :3])
    return np.where((rgba[..., 3] > 0) & (heights > -9999) & (heights < 9000), heights, np.nan).astype(np.float32)


def heights(ctx, source, zoom, left, top, width, height):
    """Metres over a block of Web Mercator tiles, 256 samples each; NaN where the source has nothing."""
    from . import geography
    secret = secret_of(source)
    if source["service"] == "xyz":
        def load(z, x, y):
            picture = tile(ctx, source, z, x, y, secret)
            return None if picture is None else geography.shrink(decode(picture, source["encoding"]))
        return geography.terrain_tiles(ctx, zoom, left, top, width, height, load=load, limit=source["max_zoom"])
    north, south = geography.tile_lat(top, zoom), geography.tile_lat(top+height, zoom)
    west, east = left/2**zoom*360-180, (left+width)/2**zoom*360-180
    data = _get(ctx, source, _wms_url(source, (west, south, east, north), width*256, height*256, secret,
                                      crs="EPSG:4326", form=source["format"]), secret)
    if data[:2] not in (b"II", b"MM"):
        _picture(data, secret)  # raises with the server's own words when it is not an image
        raise FeatureError(f"{source['name']} did not send a GeoTIFF with heights.")
    lats, lons = geography.pixel_centres(zoom, left, top, width, height)
    return geography.resample_geographic(geography.geotiff_grid(data), lats, lons)


def ortho(ctx, source):
    """The (address, credit, coverage) of a WMS image source, in the shape of ``geography.ORTHO``, and its reader."""
    secret = secret_of(source)

    def url(w, s, e, n, size, mask=False):
        return _wms_url(source, (w, s, e, n), size, size, secret, crs="EPSG:3857", form=source["format"], mask=mask)

    def read(ctx_, address, **_):
        data = _get(ctx_, source, address, secret)
        _picture(data, secret)
        return data
    return (url, source["credit"], "its own region"), read


# ---- adding and testing ------------------------------------------------------------------------------------------------


def probe(ctx, source, lat: float, lon: float) -> dict:
    """Ask the service for one tile at a place: ``status`` ok, empty (it answers, with nothing there) or an error raised."""
    from . import geography
    zoom = min(source["max_zoom"], 15 if source["kind"] == "imagery" else 12)
    x, y = (min(max(int(v), 0), 2**zoom-1) for v in geography.tilexy(lat, lon, zoom))
    secret = secret_of(source)
    empty = {"status": "empty", "message": "The service answers, but has nothing at this place."}
    try:
        if source["kind"] == "elevation":
            if source["service"] == "xyz":
                picture = tile(ctx, source, zoom, x, y, secret, ttl=0)
                values = np.full((1, 1), np.nan) if picture is None else decode(picture, source["encoding"])
            else:
                try:
                    values = heights(ctx, source, zoom, x, y, 1, 1)
                except FeatureError as e:
                    if "no data" not in str(e):
                        raise
                    return empty
            if np.isnan(values).all():
                return empty
            low, high = float(np.nanmin(values)), float(np.nanmax(values))
            return {"status": "ok", "min_m": round(low, 1), "max_m": round(high, 1),
                    "message": f"Heights from {low:.0f} to {high:.0f} m."}
        if source["service"] == "xyz":
            picture = tile(ctx, source, zoom, x, y, secret, ttl=0)
        else:
            half, span = geography.HALF_WORLD, 2*geography.HALF_WORLD/2**zoom
            west, north = -half+x*span, half-y*span
            (url, _, _), _ = ortho(ctx, source)
            picture = _picture(_get(ctx, source, url(west, north-span, west+span, north, 256), secret, ttl=0), secret)
    except HTTPError as e:
        raise FeatureError(f"The server answered HTTP {e.code}.") from None
    except URLError as e:
        raise FeatureError(f"Could not reach the server: {e.reason}") from None
    except (OSError, http.client.HTTPException) as e:
        raise FeatureError(f"Could not reach the server: {e or type(e).__name__}") from None
    if picture is None:
        return empty
    rgba = np.asarray(picture.convert("RGBA"))
    if not rgba[..., 3].any() or rgba[..., :3].std() < 1:
        return empty
    small = BytesIO()
    picture.convert("RGB").resize((192, 192)).save(small, "JPEG", quality=80)
    return {"status": "ok", "tile_px": picture.width, "message": f"{picture.width} x {picture.height} pixels per tile.",
            "preview": base64.b64encode(small.getvalue()).decode("ascii")}


def add(ctx, name, kind, service, url, credit, rights, lat=0.0, lon=0.0, key="", layer="", encoding="terrarium",
        format="", version="1.3.0", max_zoom=0, test=True) -> dict:
    name, credit, key, layer = " ".join(name.split()), " ".join(credit.split()), key.strip(), layer.strip()
    if not rights:
        raise FeatureError("Confirm that the terms of this service allow you to download its data and export it.", 403)
    if not name or not credit:
        raise FeatureError("Give the source a name and the credit line its licence asks for.")
    if key and (len(key) < 4 or any(c.isspace() for c in key)):
        raise FeatureError("That does not look like a key (at least 4 characters, no spaces).")
    if service == "wms" and not layer:
        raise FeatureError("A WMS source needs the name of its layer.")
    source = {"name": name, "kind": kind, "service": service, "url": _checked_url(service, url, bool(key)), "credit": credit,
              "max_zoom": max_zoom or (18 if kind == "imagery" else 14),
              "rights_confirmed": time.strftime("%Y-%m-%d")}
    if service == "wms":
        source.update(layer=layer, version=version, format=format or ("image/jpeg" if kind == "imagery" else "image/tiff"))
    elif kind == "elevation":
        source["encoding"] = encoding
    if key:
        source["key"] = keys.seal(key)
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    base = PREFIX + (re.sub(r"[^a-z0-9]+", "-", plain).strip("-")[:40] or "source")
    answer = probe(ctx, {**source, "id": base}, lat, lon) if test else {"status": "unchecked", "message": ""}
    if "tile_px" in answer:
        source["tile_px"] = answer["tile_px"]
    with keys.LOCK:
        data = _load(ctx)
        if len(data) >= MAX_SOURCES:
            raise FeatureError(f"At most {MAX_SOURCES} sources. Remove one first.")
        found, count = base, 2
        while found in data:
            found, count = f"{base}-{count}", count+1
        data[found] = source
        _save(ctx, data)
    return {"id": found, **answer, "sources": describe(ctx)}


def test(ctx, name, lat, lon) -> dict:
    return {"id": name, **probe(ctx, get(ctx, name), lat, lon)}


def remove(ctx, name) -> dict:
    with keys.LOCK:
        data = _load(ctx)
        removed = data.pop(name, None) is not None
        if removed:
            _save(ctx, data)
    return {"id": name, "removed": removed, "sources": describe(ctx)}
