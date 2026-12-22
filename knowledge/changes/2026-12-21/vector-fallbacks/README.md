# Ordered vector sources with fallbacks

Owner's decision (2026-12-21): Overpass first, for its lane counts, and Overture when it fails; the fallback is the
user's choice, over one or more sources, so more can be added later.

- `extract_area` `vector_sources`: an ordered list, default `["osm", "overture"]`. Each id is asked only when the ones
  before it fail; one id means no fallback; a result never mixes sources. It replaces `vector_source`
  (`osm` / `auto` / `overture`), which was never released.
- `ymirland/vector_sources.py` is the registry (id → attempts); its docstring lists the steps to add a source.
- With another source in reserve, a busy Overpass (429, 502, 503, 504) gets one retry instead of three. Timeouts are
  unchanged: up to 105 s per server for areas over about 600 m, since a good answer for 2 km can take 40 to 50 s.
- Metadata: `sources.vectors` (id used), `vector_source` (endpoint) and `vector_failures` (source, endpoint and error of
  each failed attempt; replaces `overture_unavailable`).
- Page: **Roads and buildings** plus **If it fails, use** (one more select per remaining source, `None` ends the list),
  kept in the page's preferences. A notice under **Import area** says when a fallback was used. The private.coffee box
  shows only when OpenStreetMap is in the list.

## Checks

- pytest 441, page tests 27, reference check, docs build.
- Real page, São Paulo box of `overture-duckdb-copernicus`, OSM endpoints pointed at a closed port: Overture answered,
  10,077 buildings and 1,271 road segments; 71 s with an empty cache. With `None`, the area came without vectors.
- Real Overpass, same box: 12,230 elements, 239 with lanes, 40 s. A minute earlier the public servers had failed and the
  page had fallen back to Overture by itself (42 s).
- Not measured: how long the fallback takes when both servers accept the request and never answer (up to 210 s by the
  timeouts). Not run in Unity.
