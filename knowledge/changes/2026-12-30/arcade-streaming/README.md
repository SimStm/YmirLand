---
type: Change
title: Tiles with roads of Arcade Road Builder
description: A streamed terrain takes the finished roads of Arcade Road Builder along in its tiles, instead of refusing to be split.
tags: [change, unity, streaming, memory, roads]
---

# Tiles with roads of Arcade Road Builder

A user built all of Gran Canaria as one scene: 12.2 GB at its peak, 29,840 road colliders always on, 256 terrains loaded. `Streaming.Build` refused a terrain shaped by that asset, so there was no way to load it by distance.

- `CityImporter.ArcadePieces` calls `ARBRoadPieces.Cut` of the asset by reflection. It hands over copies of the finished roads for each tile, without the components that edit them. Without that method, the split still refuses, and says that a newer version is needed (`ArcadeSplits`).
- `RoadPieces.cs` saves the meshes of each piece in `Arcade_<tile>_<n>.asset` and lets go of them at once, so the memory holds one piece at a time. The pieces wait in a scene of their own until their tile is made. Materials that only live in the scene of the network are saved once, in `Arcade_shared.asset`.
- A piece is a cell of 200 m: one entry of `StreamedTile.content`, shown within the budget of the streamer. Its meshes are in `StreamedTile.own` and leave with the tile.
- The road colliders get a `CityColliders` of 300 m.
- The network moves to `Source.unity` with the grid. The parts of a map in parts stay where they are: `ArcadeHome` finds them from the scene of the `TerrainStreamer`.
- Meshes that nothing reads in the game are saved as not readable (`UploadMeshData(true)`): joined roads, the horizon and the pieces.
- The ground behind the walls of a road is a mesh with a material that shows the satellite picture of the tile below it, and it may stand in the next tile. `TerrainStreamer` unloaded that picture with its tile, and the ground came back black. Such materials and pictures are now in the `own` list of every tile that uses them, and the streamer counts the loaded tiles for each asset: it frees one when no loaded tile has it, and never while a tile is on its way.
- `CityColliders.Reset` was a static method with the name of a Unity message, and gave an error on every `AddComponent`. It is `Forget` now.

## Measured

4 × 4 tiles (13 × 13 km) of Gran Canaria, 703 roads with sidewalks and street objects, Windows development build, Built-in pipeline, camera in the densest town, load distance 1,000 m: 2,307 MB of private memory in one scene and 1,649 MB in tiles; meshes 685 and 340 MB. All 41 places looked at were solid in both, and the pictures match. The split took 144 s and the roads take 735 MB in the project.

## Borders

53 places where a road crosses the border of a tile, 74,925 points on and beside its middle, against the network before the split: no point lost, 0.0 mm of difference in height. The road is cut at the edge of a 200 m cell, not at the border of the tile, so it reaches up to 171 m over the next tile. After an edit in `Source.unity` (a hill and a moved road on a border) and a new split, the same. Between the edit and the split, the tiles have the new ground, which they share with `Source.unity`, and the old roads.

## Limits

- The copies have no traffic, no light from lamps, and traffic lights that do not change.
- A whole island was not split.
- Buildings are still one object each. Tiles spread them over many scenes, which was not measured.
