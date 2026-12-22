# Roof valleys where split roofs meet

`roof_frames` split L, T and U footprints into rectangles that only touched. Two hipped pieces then met hip to hip, with
a notch between them. `city.valleys` now grows each wing into the piece it joins. A wing is a piece whose whole side lies
on a longer side of a neighbour whose ridge runs along that side. The roofs then intersect and form valleys, with no new
mesh and no change to the Unity importer.

- Gabled wings grow to the main ridge line.
- The kit's hipped module has a hip run of 0.3375 of its scaled length (`HIP`). A hipped wing crosses the whole main
  piece when its hip run is at least the main half-depth, so its hip end stays under the far slope. A shorter wing grows
  until its ridge ends on the main ridge. The two cases cover every wing length.
- Skillion roofs and wings that meet the main piece's ridge end-on stay as before. Wings that would turn wider than
  long (their ridge would flip) are not grown.
- The rectangles may overlap but stay inside the footprint, so the frame-bounds check still holds.

## Checks

- `tests/test_city.py::test_roof_wings_run_into_the_main_roof`. pytest: 315 passed.
- `CityGridCheck`: `YMIR_CITY_ROOFS 3 variants, 27 on notched footprints, 9 split into rectangles` and `YMIR_CITY_PASS`.
  `out/CityGrid/Split.png` shows the wing running across the main roof, with a valley at the inner corner.
