---
type: Change
title: Terrain that loads by distance
description: A grid becomes one scene for each tile, loaded around the player, with a light horizon.
tags: [change, unity, streaming]
---

# Terrain that loads by distance

- **Tools → YmirLand → Stream Terrain Grid** (`Streaming.cs`) writes a scene for each tile with the roads, buildings and trees that stand on it. The roads of a tile with the same surface become one mesh.
- `TerrainStreamer` loads the tiles around the camera and the objects with a `PhysicsFocus`, one at a time, and shows their content in a few milliseconds of each frame. Colliders are on only near the player.
- A light mesh with the picture of the map stands for each tile that is not loaded.
- The world can move back to the origin when the player gets far (`recentreDistance`, `WorldMoved`, `Fixed`).
- The whole grid stays in `Source.unity`, to change it and split it again.

## Checks

Isle of Man, 44.5 km, 8 × 8 tiles of 513, 12,383 roads. A camera crosses it at 200 km/h, URP, 1920 × 1080, compiled game on a Steam Deck. Milliseconds for each frame.

| Unity | Grid | Mean | p99 | Memory used | Tiles loaded | Pixels without ground |
| --- | --- | --- | --- | --- | --- | --- |
| 6000.0.85f2 | whole | 7.4 | 10.3 | 319 MB | 64 | 0 |
| 6000.0.85f2 | by distance | 1.9 | 2.8 | 125 MB | up to 13 | 0 |
| 6000.7.1f1 | whole | 8.0 | 11.8 | 454 MB | 64 | 0 |
| 6000.7.1f1 | by distance | 2.0 | 2.7 | 242 MB | up to 13 | 0 |
| 6000.7.1f1 | by distance, back to the origin every 3 km | 1.95 | 2.7 | 242 MB | up to 13 | 0 |

- Two frames of each flight take about 100 to 145 ms: as many as the pictures the test takes, and the slowest falls on one of them.
- Splitting the grid takes about 20 s and 210 MB on disk.
- Not measured: a long flight there and back, and occlusion culling.

## Traps

- Changing `Mesh.indexFormat` after `CombineMeshes` empties the triangles. Choose it before.
- An object of a closed scene cannot be read any more: take its name before.
- Static batching and baked occlusion do not follow a world that moves.
