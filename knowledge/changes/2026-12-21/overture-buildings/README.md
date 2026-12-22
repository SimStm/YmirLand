# Overture Maps buildings merged with OSM

`extract_area` has a new `buildings` option, `osm` (default) or `osm+overture`, used with vectors. The new
`ymirland/overture.py` adds a keyless source of buildings.

- **Reader.** It reads the Overture PMTiles v3 archive by HTTP ranges: the header, the root and leaf directories (gzip),
  and the z14 tiles of the area, at most 16. It also decodes Mapbox Vector Tiles. Standard library only, and every
  range is cached in the app cache for 30 days. The release comes from the STAC catalog
  (`https://stac.overturemaps.org/catalog.json`, `latest`). The archive is
  `https://tiles.overturemaps.org/<release>/buildings.pmtiles` (181 GB; only the needed ranges are read).
- **Buildings.** Pieces of one building cut by tile edges are joined with shapely. Underground buildings and
  `building_part` are left out. Tags map Overture fields to OSM keys: `height`, `min_height`, `num_floors` →
  `building:levels`, `roof_shape`, `roof_height`, and `class`/`subtype` → `building`.
- **Merge with OSM.** Each building's `sources` gives its OSM way or relation (`record_id` "w123@4"). Twins already in
  the OSM response only gain missing height, levels and roof tags. Buildings Overture took from OSM but missing from the
  response are skipped. The rest, such as Google Open Buildings and Microsoft ML Buildings, are added as
  `overture:<GERS id>` with a `source` tag, unless more than 30% of their area lies under an OSM building.
- **Never fails the extract.** On errors (offline, area over 16 tiles) `metadata.overture` records `unavailable` and
  a reason, and the OSM buildings stay. Credit: "© Overture Maps Foundation, buildings theme ODbL 1.0" (licence from
  the STAC collection).
- **UI.** A **Buildings** select (OpenStreetMap or OpenStreetMap + Overture) appears in the area panel when vectors are
  on, with the Overture credit link. About and `knowledge/rules/local-only.md` list the new endpoint.
- `scripts/real_grid.py --overture` uses the option.

## Checks

- `tests/test_overture.py` (5 tests) builds a PMTiles archive and an MVT tile locally. It covers the Hilbert tile ids,
  decoding, tags, the merge counts (1 added, 1 enriched, 1 skipped), error tolerance and a full `extract` with
  `osm+overture`. pytest: 320 passed. Web: build OK, 21/21.
- Real archive (2026-12-16.0 release): a Berlin building matches its OSM way with IoU 0.997 and a 2 cm centroid offset.
  Lagos: 76 buildings (54 OSM, 17 Google, 5 Microsoft). Goiânia: 28 (24 Google, 4 Microsoft).
- Unity, `real_grid.py -16.7030 -49.3230 -16.6990 -49.318822 --overture --kits`: OSM alone has 0 buildings, and the
  merge adds 243. `YMIR_REAL_PASS 242 buildings, 21 road splines, 3 trees (0 pines), 242 glazed buildings on 4 terrains
  after reload`. Render: `out/RealGrid/RealCity.png`.
- The real-area check needs a box that is square in metres. At latitude -16.7 a 0.004° span is 0.004178° of longitude.
  The web app squares the area itself (`squareArea`).
