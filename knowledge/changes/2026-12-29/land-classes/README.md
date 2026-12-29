---
type: Change
title: Land classes
description: A map of what covers the ground comes with a real place and goes to Unity with its tiles.
tags: [change, maps, unity, nodes, mcp]
---

# Land classes

- `ymirland/landcover.py` reads ESA WorldCover 2021 (10 m, CC BY 4.0) from its public cloud files, only the blocks the area needs. No key, no account.
- Eleven classes: water, sand, soil, rock, snow, grass, shrub, tree, crop, built, wetland. WorldCover has one class for all open ground: the slope, the shore and the photo split it into sand, rock and soil, and open ground among buildings counts as built.
- Parameter `land` in `extract_area`, `read_region` and `export_region` (on by default there). Page: **Land classes** in **Real map**, with the share of each class.
- Nodes **Land classes** (holds the map and corrects it with a mask) and **Land class mask**.
- Export: `unity/tiles/<column>_<row>.land.png` (one byte for each pixel, north first), `unity/land.png` and `unity/land.json`.
- `metadata.map_gaps` and `map_gaps` of `export_region`: the page says when the map source has few streets for the built land, or few trees for the forest.

## Checks

| Place | Time with a warm cache | Shares |
| --- | --- | --- |
| Fuji, 64 km | 7.6 s | trees 76%, built 11%, grass 5%, crops 4%, water 4% |
| Honolulu, 20 km | 1.0 s | trees 51%, built 21%, water 15%, grass 9%, rock 3% |
| Isle of Man, 45 km | 1.0 s | water 71%, grass 21%, trees 5%, crops 2%, built 1% |

- Beside the photo, the classes follow the coast, the towns and the forests, also under clouds.
- Kilometres of road for each built km²: 32 to 100 with every street, 8 to 13 with the main roads. The warning starts below 8 and 2.5.
- `tests/test_landcover.py` runs without network, with a small file made by the test.

## Traps

- Resize a picture of classes with the nearest sample. Smoothing between water (1) and soil (3) makes sand.
- The classes are from 2021 and have squares of 10 m.
