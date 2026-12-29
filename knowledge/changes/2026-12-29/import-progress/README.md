---
type: Change
title: Import progress and time in Unity
description: Imports in Unity say what they are doing and how long is left, and are faster.
tags: [change, unity, performance]
---

# Import progress and time in Unity

- `ImportJob.cs`: a list of stages with an amount of work each. The bar shows the stage, the share and the time left, and can cancel. The speeds of the computer are remembered, so the second import estimates better.
- Imports over 20 seconds ask first and say about how long they take. The page says it too, before the export.
- Tiles are imported in groups of 16 inside one `StartAssetEditing`: 64 tiles took 27.4 s and take 14.9 s, with the same heights.
- The heights under the roads are levelled on all cores, and the root of the roads is inactive while they are made: an active spline container listens to the changes of every other.

## Checks

Unity 6000.6.10f1 in batch mode, URP, RTX 3060 Ti. Every height against the file, all borders equal.

| Place | Tiles | Terrain | Roads | Road over the ground, middle case | Below the ground |
| --- | --- | --- | --- | --- | --- |
| Isle of Man | 8 × 8 of 513 | 14.9 s | 21.9 s for 12,383 | 0.29 m | 0% |
| Ibiza | 8 × 8 of 513 | 23.0 s | 86.4 s for 24,186 | 0.29 m | 0.02% |
| Puerto Rico | 16 × 16 of 513 | 59.2 s | 152.3 s for 47,816 | 0.29 m | 0.01% |
| Honolulu | 8 × 8 of 513 | 14.9 s | 48.8 s for 26,799 | 0.29 m | 0% |
