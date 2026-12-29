---
type: Change
title: Unity tiles of 4097 samples
description: Tiles of 4097 import, a grid reaches 16,385 samples a side, and the app says what it takes.
tags: [change, unity, terrain]
---

# Unity tiles of 4097 samples

- `TerrainImporter.cs` refused tiles above 2049 that the app offered. It accepts 4097, the largest of Unity.
- The picture of a tile has a side that is a power of two and is imported as a compressed PNG with mip levels, without alpha. It was an uncompressed asset, twice its size in projects that save as text. Tools that read the pixels use `Ground.Pixels`.
- All the pictures of a grid are imported together, not one by one.
- `tiles.py` reads heights and photo in strips, so they can stay on disk, and refuses a grid above 32,769 a side. The page shows the ZIP and the space in Unity before the export, and hides the sizes that would not work.
- `Grading.cs` keeps its maps in blocks and only where there is a road. Whole maps of a 16,385 grid would take over 5 GB.

## Checks

Unity 6000.6.10f1, Editor in batch mode, RTX 3060 Ti. Every height of every tile against the file.

| Grid | Pipeline | Import | In the project | Largest error | Seams |
| --- | --- | --- | --- | --- | --- |
| 2 × 2 of 4097 | URP | 28 s | 166 MB | 1 step of 16 bits | 0 |
| 2 × 2 of 4097 | HDRP | 15 s | 166 MB | 1 step | 0 |
| 2 × 2 of 4097 | Built-in | 15 s | 166 MB | 1 step | 0 |
| 4 × 4 of 4097 | URP | 49 s | 655 MB | 1 step | 0 |

## Traps

- Unity compresses a texture with mip levels only when its sides are multiples of four all the way down.
- Terrain shaders read smoothness from the alpha of the picture: an opaque picture makes a mirror.

## Limits

Players were not built. The package now declares Unity 6 (6000.0), the oldest version it is meant for.
