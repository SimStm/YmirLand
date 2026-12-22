# DGM1 NRW elevation, and Overture roads measured

- New elevation source `nrw`: Geobasis NRW DGM1 (1 m lidar terrain model, dl-de/zero-2-0) from the WCS 2.0.1
  `wcs_nw_dgm` (`COVERAGEID=nw_dgm`), requested in EPSG:4326 with `SCALESIZE`. Zoom up to 17. Germany has one DGM1
  service per state; this is the first.
- The keyless lidar branch turns HTTP 400 (a WCS refusing a box outside its coverage) into the source's coverage
  message.
- API enum and zoom text, Editor option **DGM1 NRW · North Rhine-Westphalia, 1 m**, About, `local-only.md`, guide
  section 33, roadmap.
- Overture roads and `building_part` were measured and moved to low priority in the roadmap: non-OSM (TomTom)
  segments are 0.1% to 2.7% of the transportation theme in Goiânia, Lagos, São Paulo and San Francisco, and building
  parts mirror OSM `building:part`, which Overpass already returns.

## Checks

- `tests/test_keys.py::test_nrw_elevation_and_wcs_refusal` (fake WCS, HTTP 400 outside). pytest: 332 passed.
- Real probe, Drachenfels, Siebengebirge (50.660, 7.205 to 50.670, 7.221): Terrarium z15 3.02 m/px, 50.0–315.8 m, two
  soft hills; DGM1 z16 1.51 m/px, 47.2–323.7 m, 12.5 s, with cliffs, quarries, vineyard terraces, paths and the Rhine
  railway (`out/usgs-probe/nrw-compare.png`). Munich (outside NRW) gets HTTP 400 from the service.
- Unity, Drachenfels 1.1 km, DGM1 z16, terrain 1025 (`real_grid.py 50.6600 7.2050 50.6700 7.2208 --zoom 16 --elevation
  nrw --size 1025 --kits`): `YMIR_REAL_PASS 116 buildings, 342 road splines, 621 trees (261 pines) on 4 terrains`. The
  castle ruin on the summit, the cliffs, the quarry bowls and the serpentine roads read clearly in
  `out/RealGrid/RealCity.png`.
