---
type: Change
title: Small on disk
description: Regions and Unity packages keep relief as differences and pictures as JPEG, sea tiles have few samples, and the world map says what it is loading.
tags: [change, maps, unity, web]
---

# Small on disk

- **Region, version 2** (`ymirland/mosaic.py`). One file for each piece instead of two raw files as large as the whole area. Heights are whole numbers of 1/256 m, or 1/1024 m when the source is finer, as differences to the sample above and to the left, in planes of bytes, deflated. The picture keeps the JPEG files of the service, or is written once at quality 95. Version 1 is still read.
- **Unity package, version 2** (`ymirland/tiles.py`). `terrain.json` says `"encoding": "uint16-differences-deflate"`, heights are in `.r16z` and the pictures of a region are JPEG at quality 95. Exports of a graph keep PNG. The importer reads versions 1 and 2; importers up to 1.1.0 refuse version 2.
- **Sea.** `terrain.json` lists in `sea` the tiles that are whole below -5 m, or flat. They get an eighth of the intervals a side. `TileSamples` reads them as if they had all the samples, and gives a tile its samples back when a tool changes it. Unity neighbours are set only between tiles of the same resolution. A tile with every sample draws the border it shares with a sea tile straight between the few samples of that tile, so the two meet along the whole border; without that, a trench left a crack of up to 470 m under the water in Japan.
- **World map.** `WorldMap.tsx` counts the pictures on their way, shows a bar after 0.3 s, keeps the pictures of the previous zoom below, and offers to ask again for those that failed.

## Bytes a sample

Measured on Mount Fuji and the plain around it, the worst part of Japan.

| Part | Before | Now |
| --- | --- | --- |
| Heights of the region | 4.0 | 0.56 |
| Picture of the region | 3.0 | 0.21 with the files of the service, 0.38 otherwise |
| Heights of the package | 2.0 | 0.52 |
| Pictures of the package | 1.43 | 0.38 |

`tests/test_small_on_disk.py` covers both formats without network; `SeaTests.cs` covers the tiles in Unity.
