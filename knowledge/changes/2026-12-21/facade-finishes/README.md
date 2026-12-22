# Facade and roof finishes from material and colour tags

`city.json` buildings already had `facade_color` and `material`, and now also carry `roof_color` and `roof_material`
(from `roof:colour` and `roof:material`). Overture's `facade_color`, `facade_material`, `roof_color` and
`roof_material` map to the same OSM tags. In a merge they fill only tags that OSM lacks.

The Unity modular importer now uses them. `Facades.Remap(slot, building)` rewrites the kit slots of each building:

- Walls (`facade_*`, `industrial_metal_siding`): brick or clay → brick; glass or mirror → curtain glass; metal, steel,
  aluminium or plastic → metal siding; concrete, cement, stone or block → concrete; plaster, render, stucco, wood or
  timber → light render. A colour without a material means painted render.
- Pitched roofs: tile, clay or eternit → clay tiles; metal, copper, zinc, tin, steel or solar → metal sheet; slate,
  shingle, asphalt, tar, bitumen or wood → shingles. Flat roofs keep gravel.
- Colours tint render, concrete, metal and roofs (not brick or glass). They become `<slot>__rrggbb`, rounded to 1/16 per
  channel, so similar colours share one material. Named colours use Unity's HTML names ("gray" is read as "grey").
  Tinted and lit slots read the textures of their plain slot.

## Checks

- `CityGridCheck`: the fixture gives apartments a painted render (`#d9a441`) and a green metal roof, and some offices
  concrete. `YMIR_CITY_FINISHES 4 painted, 8 concrete facade batches`, plus `YMIR_CITY_PBR_PASS 17` and
  `YMIR_CITY_PASS`. Overview: `out/CityGrid/City.png`.
- `tests/test_overture.py::test_colours_and_materials_reach_city_json` checks the Overture mapping, the city fields
  and that OSM tags win in a merge. pytest: 321 passed.
