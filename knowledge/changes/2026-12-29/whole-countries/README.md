---
type: Change
title: Whole countries
description: Regions of up to 65,537 samples a side with a map of their own, a choice of roads, a question before many requests, and precise roads in Unity.
tags: [change, maps, unity, cli, mcp]
---

# Whole countries

- **Scale.** Web Mercator has one scale at one latitude: over all of Japan distances were off by −6.5% to +6.5%. A region that would be off by more than 1% (`STRAIGHTEN`) now gets an ellipsoidal stereographic map around its middle (`ymirland/local.py`). Relief, picture, land classes and roads use the same map, written in `region.json` and `terrain.json`. Regions made before keep theirs.
- The pieces stay as they came, in Web Mercator. `local.Straight` reads them through the new map a block at a time, so there is no second copy on disk. Places come from a lattice every 32 samples, so a sample is the same whichever block asks for it and tiles meet exactly.
- **Size.** A region and a Unity grid go up to 65,537 samples a side. Tiles are written four at a time, in order. Open sea comes three zooms coarser.
- **Roads.** `content` gains `highways`, `arterials` and `streets`; `min_road_width` leaves narrow roads out.
- **Many requests.** Above 64 cells (`MOST_CELLS`) `import_region` answers 409 until it gets `confirmed`; `plan_region` says `cells`, `cells_seconds` and `ask`. The page asks with the number and the time.
- A road query reads with 24 threads: they wait for the network nearly all the time.
- **Download speed.** `at_once` (5, 1 to 50) and `tries` (3, 1 to 20) belong to the call, not to the region: changing them continues the same region. All pieces share 60 tile downloads (`SOCKETS`) and 96 database reads (`READS`), and roads stop at 12 cells at once. After a cancel, pieces on their way still end and are kept.
- **Join** works on six pieces at once: 162 pieces went from 44 s to 9.5 s, with identical files.
- **Roads of a large region** are worked out in squares of about 5 km, neighbours one after the other, so a block of heights is opened once: 464,932 elements of Japan went from 45 minutes to under 2, with the same roads. The search for the highest and the lowest sample counts in the progress bar.
- **Land classes of a large region** are read with `Reads.pick`, one pass over the blocks, instead of row by row: all of Japan went from about 34 minutes to under 2, with the same samples.
- **Unity.** A float has steps of 12 cm at 1,600 km. In grids wider than 60 km each road counts from the corner of its tile, `city.json` is read as doubles, and grid indices are 64 bits. From 50,000 roads on (`CityImporter.Joined`) the importer lays them in meshes of up to 65,535 points by tile and pavement, without an object and a spline for each: 464,384 roads as single objects passed 40 GB and did not finish. A streamed world wider than 60 km starts with **Recentre Distance** 5000.

- **All of Japan in Unity:** the grid took 446 s and 5.4 GB; the roads 323 s, 467 objects, 26.6 million vertices and 1.2 GB. Memory peaked at 33 GB. Road over ground: median 0.29 m, 0.10% of the vertices below it.

## Checks

| Distance | Before | Now |
| --- | --- | --- |
| Tokyo – Osaka | −4.05% | −0.31% |
| Sapporo – Hakodate | +6.49% | −0.17% |
| Kagoshima – Fukuoka | −6.50% | +0.12% |

- Largest error inside the area: Japan 0.37%, New Zealand 0.26%, Portugal 0.04%, Chile 1.52%, Brazil 2.9%.
- With Arcade Road Builder the positions stay in single precision: when the roads spread over more than 120 km the importer warns and suggests a smaller area or the simple roads.
- `tests/test_large_countries.py` runs without network; `WideTests.cs` lays a road 1,590 km from the corner.
- The docs page **Giant maps** (`docs/site/maps/giant-maps.md`) walks through all of Japan, with the times measured here.
