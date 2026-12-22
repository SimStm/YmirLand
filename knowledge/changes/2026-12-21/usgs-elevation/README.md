# USGS 3DEP elevation, NAIP imagery and per-source zoom limits

Terrarium carries about 30 m of real detail outside the US, so zooms past 14 only resampled it. In the United States the
USGS 3D Elevation Program serves lidar elevation (1 m over most of the country, 10 m elsewhere) through a public
ArcGIS ImageServer, with no key and in the public domain.

- New elevation source `usgs3dep`. `extract` requests one F32 GeoTIFF (`exportImage`, EPSG:4326, bilinear) over the
  tile frame at 256 samples per tile and resamples it to Web Mercator with `geotiff_grid` and `resample_geographic`.
  NoData next to covered land is filled from the ground around it (bundle `ahn-elevation`). An area with no data at all (outside the US) stops with "USGS 3DEP covers
  the United States only". The extract credits USGS.
- Zoom limits per source (`ELEVATION_ZOOM`): Terrarium 15, MapTiler 14, OpenTopography 14, USGS 3DEP 17. The API zoom
  maximum is now 17.
- `fetch` retries a reset connection or TLS handshake (after 1 s and 3 s) and HTTP 502/503/504 from any provider.
  Overpass keeps its own 3/9/27 s back-off, which also covers 429.
- New imagery source `naip` (USDA NAIP aerial photos, 0.3 to 1 m, US only, public domain): one `exportImage` per
  elevation tile in EPSG:3857 at `256 * 2**detail` pixels. Image zoom up to 19. All-black photos (outside the US) stop
  with "NAIP covers the United States only". NAIP is credited first.
- Area photos are encoded as JPEG (quality 92) instead of PNG, and the extract ZIP stores `texture.jpg`. A 4096 px
  PNG photo passed the 6 MB image limit of `textureFile`, so "Use area" with ×4 or ×8 detail failed with "Invalid graph,
  incompatible port or cycle". The web picks the data URL type from the bytes.
- `real_grid.py` gained `--elevation`, `--imagery` and `--detail`.
- Editor: **NAIP · US, aerial to 0.3 m** in **Imagery**; **USGS 3DEP · US, lidar to 1 m** in **Elevation**. About and `knowledge/rules/local-only.md` list the provider.
- Guide section 30 (`#usgs`) in both languages.

## Checks

- `tests/test_keys.py::test_usgs_3dep_elevation_without_a_key` (fake GeoTIFF with NoData, zoom limits, non-US error)
  `test_fetch_retries_a_reset_connection` and `test_naip_imagery_without_a_key`. pytest: 326 passed. Web build and tests pass. `docs_reference.py --check`
  passes.
- Real probe, Twin Peaks, San Francisco (37.748, -122.452 to 37.756, -122.442, 880 m): Terrarium z14 117 px at 7.5 m,
  Terrarium z15 233 px at 3.8 m, USGS 3DEP z16 466 px at 1.9 m (122.2 to 280.7 m, 4.6 s). The hillshade shows road
  cuts and terrace edges that Terrarium blurs (`out/usgs-probe/hillshade-compare.png`). Berlin with `usgs3dep` stops
  with the US-only error.
- Unity, real area with USGS 3DEP z16 (`real_grid.py 37.7465 -122.4500 37.7590 -122.4340 --zoom 16 --elevation usgs3dep
  --kits`, 1.4 km, 1.9 m pixels): `YMIR_REAL_PASS 3746 buildings, 1302 road splines, 25 trees (0 pines), 3746 glazed
  buildings on 4 terrains after reload`. Renders `out/RealGrid/RealCity.png` and `RealStreets.png`: the Twin Peaks
  trails and the curved streets follow the hillside. `real_grid.py` gained `--elevation`.
- Unity with NAIP ×4 and a 2049 px terrain (`real_grid.py ... --zoom 16 --elevation usgs3dep --imagery naip --detail 2
  --size 2049 --kits`, about 0.7 m per texture pixel): `YMIR_REAL_PASS 3746 buildings, 1302 road splines`. Backyards,
  tennis courts, parked cars and the Twin Peaks reservoir are visible; at the default 257 px the same photo is about
  5.5 m per pixel. `real_grid.py` gained `--size`.
