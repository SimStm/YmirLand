"""Where an extract's buildings, roads, water and land come from: an ordered list of sources, each a fallback of the
one before it.

``SOURCES`` maps the id used by ``extract_area`` ``vector_sources`` to a function of ``Area`` that returns its attempts,
``[(endpoint, load)]``. ``load()`` answers in the shape of Overpass ``out geom`` or raises. The first attempt that works
gives the whole result, so sources never mix. To add a source: write its function here, add it to ``SOURCES`` and to
``VECTOR_SOURCES`` in ``web/src/vectorSources.ts``, and name it in the guide and in ``knowledge/rules/local-only.md``.
"""
import json
import time
from typing import NamedTuple
from urllib.parse import urlencode


class Area(NamedTuple):
    ctx: object
    south: float
    west: float
    north: float
    east: float
    mirrors: bool  # OSM only: also try the second Overpass server and the OSM API
    reserve: bool  # another source follows, so a busy server gets one retry instead of three, and both get less time


SERVER_SECONDS = 60  # with a source in reserve: silence allowed to one Overpass server (a 2 km answer takes 40 to 50 s)
OVERPASS_SECONDS = 90  # with a source in reserve: both servers together


def _osm(area):
    from . import geography
    ctx, box = area.ctx, area[1:5]
    query = geography.overpass_query(*box)
    seconds, size = geography.overpass_budget(*box)
    options = {} if seconds == 25 else {"timeout": seconds+15, "limit": size}
    if area.reserve:
        options["patient"] = False
    started = []

    def overpass(endpoint):
        def load():
            limits = dict(options)
            if area.reserve and "timeout" in options:
                started.append(time.monotonic())
                left = OVERPASS_SECONDS - (started[-1]-started[0])
                if left < 15:
                    raise TimeoutError("Skipped: the servers before it used up the time for OpenStreetMap")
                limits["timeout"] = min(SERVER_SECONDS, left)
            return json.loads(geography.fetch(ctx, endpoint + "?" + urlencode({"data": query}), ttl=86400, **limits))
        return load
    found = [(endpoint, overpass(endpoint)) for endpoint in geography.OVERPASS[:2 if area.mirrors else 1]]
    if area.mirrors:
        found.append((geography.OSM_API, lambda: geography.osm_api_elements(ctx, *box)))
    return found


def _overture(area):
    from . import overture_query
    return [("overture", lambda: overture_query.vectors(area.ctx, *area[1:5]))]


SOURCES = {"osm": _osm, "overture": _overture}
DEFAULT = ["osm", "overture"]  # OSM first: it has lane counts, which Overture lacks


def attempts(ctx, box, names, mirrors=True):
    """``(source id, endpoint, load)`` of every attempt, in the order of ``names`` (repeated ids count once)."""
    names = list(dict.fromkeys(names))
    for k, name in enumerate(names):
        for endpoint, load in SOURCES[name](Area(ctx, *box, mirrors, k < len(names)-1)):
            yield name, endpoint, load
