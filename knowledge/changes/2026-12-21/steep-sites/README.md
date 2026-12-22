# Trails and buildings on steep sites (Unity)

Seen on the Zugspitze render, which passed every check: trails were wide black asphalt bands and summit buildings
were sunk into the slope.

- Road material depends on class and surface. `path`, `track`, `bridleway` and `via_ferrata` without a surface tag use
  `road_rural_dirt`; rock, stone, ice, snow and pebbles use `road_gravel`; mud, sand, grass and woodchips use
  `road_rural_dirt`. Streets without a surface, and trails tagged `paved`, stay asphalt.
- Default widths in `city.py` for classes that fell back to 5 m: via ferrata 1, steps and bridleway 2, track 3,
  tertiary 7, secondary 8, trunk 11 (secondary and tertiary were narrower than residential, 6).
- A building used to sit on its lowest corner. It now rises until one storey (3 m, or its height if lower) clears the
  highest ground sampled under the footprint. A `Foundation` child closes the gap (concrete with kits). Tall buildings
  on gentle ground do not move. Parts with `min_height` keep the old rule.
- `base_y` in `city.json` is still the lowest corner. Unreal and Godot do not have the foundation rule yet.

## Streets on hillsides

- The pavement followed every bump and leaned with the slope. `Grading.cs` levels the terrain itself, once per grid
  (`TerrainGrid.roadsLevelled`), before the first city layer, so buildings, roads and trees share one ground: flat
  across the street, Gaussian profile (10 m) along it, bank of 5 m or two terrain cells, whichever is larger.
- Streets that meet negotiate one surface: every street smooths its profile, the surface takes the average weighted by
  distance to each centre line (through roads count three times), and the profiles are read again from it, ten rounds.
  A 10% pull to the first profile limits cuts. Tried and dropped on steep junctions in São Paulo, because they made
  the pavement rougher than the raw relief: one ruling street per junction, a tilted plane per junction, and shared
  node heights only.
- Trails, footways, steps, bridges and tunnels keep the measured relief. World cells fade to zero at their borders.
- On by default; **Tools > YmirLand > Level Terrain Under Roads** turns it off. A terrain that already has city layers
  is left alone, with a warning.
- Modular buildings fill the gap under a raised base with up to three storeys before the foundation. Doors and
  storefronts go to the storey that meets the ground; storeys fully under the ground are not generated.
- Fixed: planting trees on a map without tree points went on to import a second, plain copy of all buildings. It now
  warns and returns null. The check requires exactly one building layer.

## Checks

- `RealGridCheck.cs`: untagged or rock trails are not asphalt; no roof vertex is under the terrain; new
  `RealSlope.png` of the deepest foundation. `CityGridCheck.cs`: a base above the lowest corner needs a foundation.
- Unity, Zugspitze: `YMIR_REAL_PASS 22 buildings, 29 road splines, 22 on foundations`.
- Unity, San Francisco 1.4 km (`real_grid.py 37.7465 -122.4500 37.7590 -122.4340 --zoom 16 --elevation usgs3dep
  --kits`): `YMIR_REAL_PASS 3746 buildings, 1302 road splines, 1020 on foundations`. Synthetic city check passed.
- `tests/test_city.py::test_default_road_widths`.
- Streets at terrain size 1025, raw relief -> levelled (tilt across p95; wobble along p95; joints between streets p95 and
  max, height off the straight line over 10 m within 10 m of another street; most moved terrain):

  | Area | Tilt | Wobble | Joints p95 | Joints max | Moved max |
  | --- | --- | --- | --- | --- | --- |
  | San Francisco, USGS 3DEP | 12.0 -> 5.3 % | 0.122 -> 0.080 m | 0.160 -> 0.152 m | 1.269 -> 0.504 m | 10.65 m |
  | São Paulo 2 km, OSM and Terrarium | 30.9 -> 5.3 % | 0.204 -> 0.125 m | 0.218 -> 0.233 m | 0.841 -> 1.120 m | 9.38 m |
  | São Paulo 2 km, Overture and Copernicus | 26.5 -> 4.2 % | 0.189 -> 0.095 m | 0.210 -> 0.207 m | 0.880 -> 1.235 m | 5.40 m |

- All three passed with buildings, kits and trees (3,746, 9,237 and 9,801 buildings), and so did the synthetic city.
  Zugspitze has no streets to level and passed too. `RealJoint.png` shows the worst joint: a hump or dip, no step.
- Known limit: on very steep blocks the worst joints are still rougher than the raw relief. Streets only overlap; there
  is no junction mesh. There is no hard limit on cut or fill: it would tilt the pavement again exactly there.
- `YMIR_STREETS=1` runs only the street part of `RealGridCheck` (about 40 s).
