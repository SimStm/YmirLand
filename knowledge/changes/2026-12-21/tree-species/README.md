# Tree leaf classes and per-class models in Unity

`city.json` trees now carry `leaf`: broadleaved, needleleaved, palm or unknown. The genus, or the first word of the
species, decides first through a short list of conifer and palm genera. `leaf_type` decides next. Woods keep their
`leaf_type`. Generated forest trees inherit it, and mixed woods alternate classes by a stable hash of the tree ID.
Generated conifers are 10–18 m tall. `natural=tree_row` ways become evenly spaced points every 8 m.
`vegetation.leaves` counts the instances in each class.

In Unity, `CityImporter.TreePalette` selects a prefab per class: fallback, broadleaved, needleleaved and palm. Import
Vegetation has these four slots. The single-model overload still works. Trees whose class has no model are skipped and
counted in the Console.

## Checks

- `pytest tests/test_city.py` covers classes, rows, mixed and needleleaved woods and the kept `leaf_type`.
- Real Berlin area (Grunewald, mixed wood) produced 176 broadleaved and 131 needleleaved trees. RealGridCheck in Unity
  6000.6.10f1 batch mode imported them with AskrGarden english_oak and scots_pine:
  `YMIR_REAL_PASS 4 buildings, 17 road splines, 307 trees (131 pines) on 4 terrains after reload`. Every tree matched
  its expected source model, and ground contact stayed within 5 cm. Picture: `out/RealGrid/RealCity.png`.
