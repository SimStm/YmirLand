---
type: Change
title: Large regions in pieces
description: Areas of tens of kilometres with roads, a list of stages with progress, and tiles straight from the measured samples.
tags: [change, maps, unity, cli, mcp]
---

# Large regions in pieces

- `ymirland/region.py` and the features `plan_region`, `import_region`, `list_regions`, `read_region`, `export_region` and `delete_region`: up to 16,640 samples a side, in pieces of 4 × 4 map tiles, on disk in `<home>/regions/<id>/`. The same request continues after a failure or a cancel.
- Roads come from Overture in cells aligned to the globe, and each id counts once: a road across two cells stays whole. OpenStreetMap's public servers are asked only for up to four small cells.
- A piece without data in the chosen source comes from Terrarium, and its border fades into the neighbours.
- `ymirland/tasks.py`: every stage is listed from the start, with its state, count, time and error. The page shows the list, the CLI writes it to the error output, and MCP over stdio sends it as progress notifications (`follow`).
- Page: **Real map → Large region**, with the plan, the suggested tiles, the saved regions and a warning when the area is so tall that one scale does not fit.
- `CityImporter.cs`: above 150 km of roads, samples on straight and even stretches are left out (2 cm of tolerance, 12 m at most between two).

## Checks

| Region | Import | Result |
| --- | --- | --- |
| Oahu, 72 km, USGS, 18 m, main roads | 5 min 37 s, after a cancel at 25 s | 4078 samples a side, highest 1231.7 m, 1716 km of roads |
| Honolulu, 20 km, USGS, 4.4 m, every street | about 5 min, one piece asked again after a "Bad Gateway" | 4504 a side, highest 958.3 m (known: 960 m), 2643 km of streets |

- Steps across the borders of the pieces are the same as beside them (Oahu 3.35 m against 3.33 m on average).
- Oahu in Unity, URP, 16 × 16 tiles of 257: heights within one step, no seams. Roads: 0.53 million vertices, 43 MB, 0.29 m above the ground in the middle case, 0.08% below it.
- `tests/test_region.py`, `tests/test_tasks.py` and `tests/test_mcp.py` run without network.

## Limits

- One import of a region at a time inside a program; two programs on the same region are not kept apart.
- The scale is exact at the middle latitude only.
