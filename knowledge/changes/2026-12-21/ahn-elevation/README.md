# AHN elevation and gap filling for GeoTIFF sources

- New elevation source `ahn`: the Dutch national lidar terrain model (DTM 0.5 m, CC0) from the PDOK WCS 2.0.1
  (`coverageId=dtm_05m`), requested in EPSG:4326 with `scalesize` at 256 samples per tile and resampled to Web
  Mercator. Zoom up to 17. Credit: AHN through PDOK.
- `geotiff_grid` treats values below -11000 m, above 9000 m or NaN as no data (AHN marks buildings and water with
  +3.4e38, which the old check missed) and fills them with `fill_holes` (push-pull: each hole takes the weighted mean of
  the first coarser level with data) and `relax` (40 Laplace steps inside the holes, so footprints leave no plateau).
  This replaces the single median value, and applies to OpenTopography and USGS 3DEP too. USGS no longer sets sea
  gaps to 0 m: they take the ground around them. More than 98% no data stops with the source's coverage message.
- Editor: **AHN · Netherlands, lidar 0.5 m**. API enum, About, `local-only.md`, guide section 31, roadmap updated.

## Checks

- `tests/test_keys.py::test_fill_holes_follows_the_ground_around` and `test_ahn_elevation_without_a_key` (fake WCS with
  a building hole; outside the Netherlands). pytest: 329 passed. Web build and tests and `docs_reference.py --check` pass.
- Real probe, Sint-Pietersberg, Maastricht (50.830, 5.680 to 50.840, 5.696): Terrarium z15 2.96 m/px, 45.7–102.8 m,
  soft blur; AHN z16 1.47 m/px, 44.1–103.0 m, 14 s, with the quarry wall, Fort Sint Pieter, paths and riverbanks
  (`out/usgs-probe/ahn-compare.png`, `ahn-relaxed.png`).
- Unity, Maastricht 1.1 km, AHN z16, terrain 1025 (`real_grid.py 50.8300 5.6800 50.8400 5.6960 --zoom 16 --elevation
  ahn --size 1025 --kits`): `YMIR_REAL_PASS 1761 buildings, 271 road splines, 346 trees (1 pines) on 4 terrains`. The
  fort, the quarry rim, embankments and the trench read clearly in `out/RealGrid/RealCity.png`.
