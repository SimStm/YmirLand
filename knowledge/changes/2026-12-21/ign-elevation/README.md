# IGN RGE ALTI elevation and one path for keyless lidar sources

- New elevation source `ign`: IGN RGE ALTI (1 m, 5 m in parts of the mountains, Licence Ouverte 2.0) through the
  Géoplateforme WMS-R (`ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES`, `image/geotiff`, EPSG:4326, NoData -99999). Zoom up
  to 17.
- `geography.LIDAR` holds the URL builder, credit and coverage for `usgs3dep`, `ahn` and `ign`; `extract` has one branch
  for all of them (fetch one GeoTIFF over the tile frame, resample to Web Mercator, coverage message on no data).
- `destair` in `geotiff_grid`: the WMS-R reprojects Lambert-93 by nearest neighbour, so 77% of rows and 67% of columns
  repeat at 1 m over a 5 m model, rendering as terraces. Lines that mostly (>60%) repeat the previous one are dropped
  and rebuilt by linear interpolation between run centres; along axes where more than 30% of neighbours are equal, a
  Gaussian with sigma 0.6 x the enlargement removes partial repeats and creases. USGS (0.5% equal neighbours) and AHN
  (14%) are left alone.
- API enum and zoom text, Editor option **IGN RGE ALTI · France, 1 to 5 m**, About, `local-only.md`, guide section 32,
  roadmap.

## Checks

- `tests/test_keys.py::test_ign_elevation_without_a_key` (fake WMS with NoData rows; outside France) and
  `test_destair_turns_repeated_rows_into_ramps` (5x enlarged ramp; random grid untouched).
- Real probe, Chamonix valley side (45.910, 6.864 to 45.920, 6.878): Terrarium z15 3.33 m/px, 1025.9–1676.7 m; IGN z16
  1.66 m/px, 1023.1–1682.2 m, 12 s; valley-floor streets, a railway embankment and slope folds visible, no terraces
  (`out/usgs-probe/ign-compare.png`).
- Unity, Chamonix 1.1 km, IGN z16, terrain 1025 (`real_grid.py 45.9100 6.8640 45.9200 6.8784 --zoom 16 --elevation ign
  --size 1025 --kits`): `YMIR_REAL_PASS 526 buildings, 347 road splines, 518 trees (496 pines) on 4 terrains`. The first
  render showed floating trees: the check camera sat below the high edge of the 660 m slope and saw the terrain from
  underneath. `RealGridCheck` now keeps the perspective camera above the highest ground.
