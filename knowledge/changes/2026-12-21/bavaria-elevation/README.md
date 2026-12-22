# DGM1 Bavaria elevation, with Terrarium past the border

- New elevation source `bavaria`: the Bavarian DGM1 (1 m lidar terrain model, CC BY 4.0, Bayerische
  Vermessungsverwaltung) from its open-data tiles `download1.bayernwolke.de/a/dgm/dgm1/{e}_{n}.tif`: 1 km × 1 km
  GeoTIFFs in UTM zone 32 (EPSG:25832), named by kilometre, HTTP 404 outside the state. Zoom up to 17, at most 25 tiles
  (25 km²) per extract.
- `geography.utm(lat, lon, zone)`: Krüger series for ETRS89/WGS84 to UTM. Each Web Mercator pixel is projected to UTM
  and sampled bilinearly in the tile mosaic.
- Past the border, DGM1 has no tile (404) or marks the cells `-9999`. `geotiff_grid` now reads `GDAL_NODATA` (tag
  42113) for every GeoTIFF source, and `fill=False` keeps no-data as NaN for a caller that mosaics. Bavaria fills those
  pixels from Terrarium (parent tiles enlarged once above zoom 15) and blends over 16 pixels inside the state, so the
  border shows no cliff. Both sources are credited. Without a single Bavarian tile, "DGM1 Bavaria covers Bavaria only".
- Terrarium/MapTiler tile download moved to `geography.terrain_tiles`, shared by the default path and the fallback.
- API enum and zoom text, Editor option **DGM1 Bayern · Bavaria, 1 m**, About (also fixes a duplicated, half-English
  Portuguese About text), `local-only.md`, guide section 35, roadmap.

## Checks

- `tests/test_keys.py::test_utm_zone_32` (equator at 9° E, Marienplatz) and
  `::test_bavaria_dgm1_tiles_with_terrarium_past_the_border` (fake tiles; a 404 tile and a tile half `-9999`, both
  filled from a fake Terrarium; all 404; the 25-tile limit). pytest: 338 passed. Web build OK, web tests 21 passed,
  `docs_reference.py --check` OK.
- Real probe, Zugspitze summit on the Austrian border (47.416, 10.978 to 47.426, 10.993): Terrarium z15 2171.8–2956.0 m,
  soft; DGM1 z16 (689 px, 1.61 m/px) 2170.5–2961.6 m in 2.7 s (cached tiles), summit 2962 m. Before the nodata fix the
  Austrian half was a blocky flat fill; now it comes from Terrarium with no seam (`out/usgs-probe/bavaria-compare.png`).
- Unity: the Zugspitze has no tree points, and `CityImporter` threw "Choose a tree prefab and a map with tree points",
  aborting the whole import. It now logs a warning and imports the rest; `RealGridCheck` expects no vegetation group
  then. Unity package README updated.
- Unity, Zugspitze 1.1 km, DGM1 z16, terrain 1025 (`real_grid.py 47.4160 10.9780 47.4260 10.99278 --zoom 16 --elevation
  bavaria --size 1025 --kits`): `YMIR_REAL_PASS 22 buildings, 29 road splines, 0 trees, 22 glazed buildings on 4
  terrains`, with the warning for the missing tree points. The summit buildings, the ridges and the gullies read clearly in
  `out/RealGrid/RealCity.png`.
