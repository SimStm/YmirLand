# Lit windows at night

Modular buildings can light part of their windows. `CityImporter.LitWindows` (0 to 1, default 0) is the share of
window bays whose `window_interior` batch becomes `window_interior_lit`. The menu Tools > YmirLand > Lit Windows (Night)
toggles it between 0 and 0.35. The value lives in `SessionState`, so batch checks never change the owner's prefs.

- `Facades.Lit` picks each bay with an integer hash of building, wall, floor and bay. Shop fronts get twice the share.
  The same city.json lights the same windows on every import.
- `CityImporter.Glow` sets `_EmissionColor` (warm, 1.0/0.6/0.28 × 1.3) and `_EMISSION` for Built-in Standard and URP
  Lit, with baked emissive GI. At 2.2× the glow clipped to white in an LDR camera, so it stays near 1.3.
- `*_lit` slots read the textures of their unlit slot. `window_interior` has no texture set: `CityGridCheck` skips it in
  the PBR check, and `scripts/city_grid.py --materials` skips texture sets that do not exist.

## Checks

- `CityGridCheck` (run with `scripts/city_grid.py --kits --materials`): `YMIR_CITY_NIGHT 45 lit and 45 dark window
  batches, 23997 warm pixels` and `YMIR_CITY_PASS 45 buildings on 4 terrains, frame, courtyard, ground, reload`. Night
  render: `out/CityGrid/Night.png`.
- Earlier CityGrid runs used an old kit in `out/CityGrid/Check/Assets/YmirLandKit` (without `window_interior`). Run
  `city_grid.py --kits` to copy the current kit.
- Kit fix: the first run lit only the residential tower, because the building shell that Unity keeps behind the facade
  hid the backing. The kit now puts `window_glass` at -72 to -62 mm and `window_interior` at -12 to -4 mm, both outside
  the wall, with refined frames and sills (`kit.schema.md`). Blender: 286 modules, at most 372 triangles per panel, 204
  visibility checks over the seven styles and both LODs.
- After the fix: `YMIR_CITY_NIGHT 45 lit and 45 dark window batches, 37977 warm pixels`, with houses, industrial and the
  tower lit in `Night.png`. `YMIR_REAL_PASS 4 buildings, 17 road splines, 307 trees (131 pines), 4 glazed buildings on 4
  terrains after reload`. pytest: 314 passed.
