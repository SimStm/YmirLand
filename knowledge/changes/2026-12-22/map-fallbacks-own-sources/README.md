# Relief and image fallbacks, and the user's own map sources

Owner's decision (2026-12-22): no built-in Google Maps, Mapbox or HERE, whose terms forbid exporting; instead a source
the user adds under their own responsibility, and fallbacks for relief and image. MapTiler stays for now, although its
terms also forbid exporting without an agreement; remove it if asked.

- `geography.extract` is split into `_elevation` and `_imagery`, one source each. `first_answer` asks the main source and
  then the fallbacks; a result never mixes sources. `TooMuch` (too many tiles) stays an error of the request.
- `extract_area`: `elevation_fallbacks` (default `terrarium, copernicus`) and `imagery_fallbacks` (default
  `eox, sentinel2`); the main source is skipped when repeated. Python callers of `geography.extract` get no fallback unless
  they ask, so measuring scripts stay honest. Metadata: `sources` (used), `elevation_failures`, `imagery_failures`.
- `ymirland/sentinel.py`, new image source `sentinel2`: recent Sentinel-2 L2A scenes from `sentinel-cogs` on AWS through
  Earth Search. Order: covers the whole area, sun within 15 degrees of the highest, least cloud plus snow. Without the sun
  rule the least cloudy scene of the Zugspitze was a November one, blue with snow.
- `ymirland/custom_sources.py`: XYZ or WMS, imagery or elevation, `add_source` / `list_sources` / `test_source` /
  `remove_source`, ids `custom:<name>`. Gaps are filled from Sentinel-2 or Terrarium. Keys are sealed; addresses go through
  an opener that checks the address it connects to, so redirects and changing DNS answers cannot reach the local network.
- Overpass with another source in reserve: 60 s per silent server and 90 s for both (was up to 105 s each).
- `scripts/real_grid.py --out NAME`: a Unity project of its own.

## Checks

- pytest 553, page tests 45, reference check, docs build.
- Real page, São Paulo (-23.550,-46.680 to -23.532,-46.660) with Terrarium, EOX and OSM made unreachable in the server:
  Copernicus, Sentinel-2 on AWS and Overture answered; 10,102 buildings, 1,275 road segments, three notices. 17 s with a
  warm cache, 51 to 76 s on a busy computer. With `None`, the import stops with the reason. Choices survive a reload.
- Real services added as custom sources: PDOK tiles and GeoSampa WMS (photos), Terrarium tiles and the IGN WMS (relief).
  Both reliefs came out byte-identical to the built-in sources.
- Unity 6000.6.10f1, 447 m of São Paulo from Copernicus, Sentinel-2 on AWS and Overture (`--out SourcesGrid`):
  `YMIR_REAL_PASS`, 671 buildings and 43 roads; renders looked at.
- Not done: a paid or keyed service (keys tested with a fake), an Overpass that stays silent for real (time limits tested
  with a fake clock), the packaged desktop program.
