# Trees seen in the aerial photo

OpenStreetMap has few single trees: 3 in the 1.4 km test area of San Francisco.

- `extract_area` gains `photo_trees` (off by default; CLI `--photo-trees`, MCP; no control in the editor yet). With
  vectors and a high-resolution aerial photo (pixels up to 1 m), `ymirland/canopy.py` adds the crowns it sees to
  `vegetation.instances` as `photo:<col>:<row>`, up to 4,000, widest first.
- A crown is a round patch that is green, darker than a lit lawn and uneven. The median colour of the streets' asphalt
  is the grey reference, since every photo has its own colour cast. Mapped trees win over the photo.
- Trunks stay out of buildings, water and pavements: a crown over the street gets its trunk at the kerb, or is dropped.
- Estimates: the height comes from the crown width (2 m + crown); species and leaf type are unknown. Shrubs and some
  lawns are taken for trees; red or bare crowns are missed.
- The Unity importer needs no change.

## Checks

- `tests/test_canopy.py` (drawn photos, no network); whole suite 446 passed.
- Munich, 1.1 km: 90 % of the 899 mapped trees have a detected crown over them; random points of open ground 45 %.
  The share of false trees was not measured.
- Unity 6000.6, San Francisco: 4,003 trees planted, each on the ground after reload; whole check 4.5 min; renders
  looked at. Frame rate not measured. The sample oak still has 4,036 triangles in its last LOD, so 4,000 of them reach
  16 million: use a model that ends in an impostor or culls.
- This Unity run came before the last change (2 m more distance to mapped trees, which are few there).
