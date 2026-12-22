# Area photos export at their own resolution

The export resampled every texture to the terrain size (at most 2049 px), so NAIP ×4 or MapTiler ×8 photos lost most
of their detail in `base-color.png` and in the Unity tiles.

- `build.native_photo(graph)`: when the output is `surfaceYL` fed by `textureFile` at 100% with no mask (what "Use
  area" builds), the export decodes that photo and crops it to the same frame as the heights. `base-color.png` keeps
  its resolution (up to 8193 px; manifest `base_color_side`). Masks, partial blends and world grids keep the old path.
- Unity tiles: colours get their own grid. `unity/terrain.json` carries `colorResolution` (up to 4097 per tile) when it
  differs from `resolution`; edge texels stay shared between tiles. `TerrainImporter` accepts that size, validates it
  and places the terrain layer from the colour grid.
- `knowledge/product/file-format.md` and guide section 30 describe it.

## Checks

- `tests/test_tiles.py::test_native_photo_keeps_its_resolution` (exact base colour, 513 px tile colours over 129 px
  heights, shared edges, corners; a 60% blend falls back). pytest: 327 passed.
- Unity, San Francisco 1.4 km, USGS z16 + NAIP ×4, terrain 1025 (`real_grid.py ... --size 1025 --kits`): photo 2984 px,
  tile colours 1492 px over 513 px heights. `YMIR_REAL_PASS 3746 buildings, 1302 road splines`; the top view matches the
  2049 px terrain run.
