# Curved roads and larger real areas

The owner asked for real-area tests larger and denser than the 450 m blocks used so far, and whether roads curve. A
2 km × 2 km area in São Paulo (Sumaré and Pacaembu: hills, curved streets, 9,258 buildings, 950 roads) exposed the
problems below. All are fixed.

- **Road shape.** Roads joined OSM nodes with straight segments, so a bend drawn with few nodes looked angular.
  `CityImporter.SmoothRoad` now samples a centripetal Catmull-Rom curve, every 0.75 m or less. The curve passes through
  every node, so junctions stay joined, without loops or overshoot. Turns sharper than 50° (`CornerDegrees`) stay
  corners. Road ends take a neighbour extrapolated from the next three nodes, so a bend carries on to the end.
  `CityGridCheck`: `YMIR_CITY_CURVES arc error 0.042 m (straight segments 0.739 m)` for a 90° arc of radius 60 m drawn
  with 6 nodes. A square L corner keeps its corner.
- **Overpass budget.** Areas over 0.006° ask for 90 s on the server (the client waits 105 s) and accept up to 64 MB.
  Smaller areas keep 25 s and 8 MB.
- **Back-off.** Overpass answers 429/502/503/504 when its queue is full. `fetch` now retries after 3, 9 and 27 s, as the
  server asks. During the test the main server was full and the private.coffee mirror returned a database error page.
- **Square pixel frames.** A request square in Web Mercator could still snap to 228 × 229 pixels, and the Unity city
  importer then refused the frame ("Use the full geographic terrain without cropping"). This affected the editor too.
  `extract` now keeps such requests square in pixels. `scripts/real_grid.py` squares its box like the editor's
  `squareArea`.
- **Import speed.** Every road, building and facade mesh was its own asset, and the 2 km area was still a third done
  after 30 minutes. All meshes of one import now go into one `Meshes.asset` (`AddObjectToAsset`, a single `SaveAssets`).

## Relief detail

The keyless elevation (Terrarium, mostly SRTM) holds about 30 m of real detail, sampled at about 9.5 m per pixel at
zoom 14 near the equator. A 450 m block has about 50 elevation samples across, so streets and buildings sit on smooth
relief. A larger area shows more relief but no more detail per metre. OpenTopography COP30 (with a key) is also 30 m.
Finer relief needs a 1–5 m DEM source (national LiDAR), which is not supported yet.

## Checks

- pytest: 322 passed, including `test_square_requests_stay_square_in_pixels`.
- `CityGridCheck`: `YMIR_CITY_PASS`, with reload, using the single mesh file.
- São Paulo 2 km × 2 km (`real_grid.py -23.5500 -46.6800 -23.5320 -46.660364 --kits`): `YMIR_REAL_PASS 9237 buildings,
  937 road splines, 42 trees (0 pines), 9236 glazed buildings on 4 terrains after reload`, in about 10 minutes of Unity
  batch time. Before the single mesh file, the import was a third done after 30 minutes. `RealGridCheck` now counts only
  drawn buildings (`render`; 21 parents are drawn by their `building:part` pieces) and draped roads (13 bridges and
  tunnels are skipped by design). It also renders a top view of the central 500 m, `out/RealGrid/RealStreets.png`, next
  to `RealCity.png`.
