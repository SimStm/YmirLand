# Transparent window glass with recessed openings

The Blender city kit cuts each glazed opening through the wall. That covers windows, storefronts, balcony doors and
curtain-wall panes. Four wall boxes surround the opening, and a dark `window_interior` backing sits 10 cm behind the
glass, inside the original 0.14 m panel depth, so the facade extents do not change. Doors keep a solid wall. Houses
keep their solid core and add a 4 mm backing plate. Curtain-wall panes now use `window_glass`.

In Unity, `CityImporter.Glaze` turns `window_glass` into transparent glass with alpha 0.38 and smoothness 0.94. Built-in
Standard uses its Transparent (premultiplied) mode. URP Lit uses the Transparent surface with alpha blending.
`Facades` gives `window_interior` a dark fallback colour.

## Checks

- Blender 5.3 headless rebuilt the kit: 286 modules, validation passed, at most 372 triangles per facade panel.
- `RealGridCheck` checks that every glazed building has transparent glass (queue ≥ 3000, alpha < 0.5) and the
  `window_interior` backing. Result: `YMIR_REAL_PASS 4 buildings, 17 road splines, 307 trees (131 pines), 4 glazed
  buildings on 4 terrains after reload`.
- `CityGridCheck`: `YMIR_CITY_PASS 45 buildings on 4 terrains, frame, courtyard, ground, reload`. Close-up:
  `out/CityGrid/Facade.png`.
- Not checked: interior lighting and parallax rooms. Reflections need a reflection probe or a skybox in the scene.
