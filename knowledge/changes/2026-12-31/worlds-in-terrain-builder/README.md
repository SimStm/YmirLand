---
type: Change
title: Large worlds in the Terrain Builder
description: Import, split into tiles and edit again, whole or only some tiles, in one window of the Unity package; any object goes along, and each group has its own distance.
tags: [change, unity, streaming, terrain, roads]
---

# Large worlds in the Terrain Builder

A user with a very large terrain and many roads had to find eight menu items in the right order, and after the split there was no visible way back: the window forgot the grid, and the editable world was one scene that opened only as a whole.

## The window

- **Import** takes the `terrain.json`, finds the `city.json` of the same export and offers roads, buildings, trees and the split as numbered steps (`WorldImport.cs`). A run that was cancelled goes on with **Import What Is Missing**. The choices of the menu are the same ones.
- **World** shows a split world: up to date, older or unknown, with **Edit Whole World**, **Edit Selected Tiles**, **Update Tiles** and **Close Without Updating**. The map shows open tiles in green and old ones in orange.
- Names: Stream Terrain Grid is **Split World into Tiles**, Open Streamed Grid to Edit is **Edit Whole World**.
- **In Parts** asks Arcade Road Builder for roads in parts also when the memory would do for one piece.

## How a world is kept for editing

`StreamedWorld.cs` is the only place that knows it. In `<name> Streamed`:

- `Edit_x_y.unity`: a tile with its ground and what stands on it. `Edit.unity`: the empty grid with its folders.
- `Source.unity`: the open tiles together. It exists only while the world is edited, and counts until it is put away.
- `World.asset` (`WorldFile`): the dependency hash of everything each tile was made from. It tells which tiles are old, and only within one version of Unity.

A grid with only some tiles is a `TerrainGrid` of full size with null in the closed places. Tools for the whole ground refuse it.

A part of the asset shapes every terrain below it, so the tiles under an opened part open too (`Reach`, from the dependencies of the scene of the part). The borders of closed tiles follow the open ones (`Meet`). Three kinds of world stay in `Source.unity` and open only whole (`OnlyWhole`): one road network, objects that point to objects of other tiles, and terrain data that is not a file.

A world of 1.2.1 is taken apart the first time some of its tiles open. The old scene stays as `Source before tiles.unity`.

Work can stop at any stage. The rules that keep the user's work:

- Nothing is cancelled after the scene with everything in it goes away, so the horizon is made before that. A first split that stops puts the grid back and leaves no files.
- A tile counts as older (`Begun`) before its old roads are deleted.
- `Meet` runs when tiles are closed too, not only in an update. Sculpting is in the terrain data and leaves the scene as it was, so nobody would know later. A closed tile that followed during an update gets a new light mesh.
- What **Bring In** took from the main scene is saved with both scenes or goes back (`WorldOutside.Return`).
- A deleted `World.asset` is made again from the scenes (`Found`).

`Streaming.Again` updates tile by tile, without opening the grid, and makes only the tiles that are due. `RoadPieces` cuts only the parts that changed or that reach those tiles.

## Objects and distances

- `WorldItems.cs` tells folders from things: an object with only a Transform that holds others is a folder, and its content is shared out. Below the first level it has to be wider than 64 m, or it is a thing made of parts. An object with a component, or a prefab, stays whole. Objects that were off stay off.
- `WorldOutside.cs` finds scenery beside the grid. **Bring In** puts it into the grid, with undo.
- `StreamedTile.groups` holds the content by folder, in cells of 64 m. `TerrainStreamer.groups` has the distance of each folder, and `SetDistance` changes it in the game. One loaded tile is looked at each frame. A cell leaves at 10% more than its distance, at least 20 m, so that it does not flicker.
- Tiles without groups, made by an earlier version, work as before.

## Measured

Sintra, 4 × 4 km, 16 tiles, 2,710 roads of the asset in 4 parts, 4,101 simple buildings, Unity 6000.6:

| Step | Time | Memory of the Editor |
| --- | --- | --- |
| Terrain | 4.2 s | |
| Roads in 4 parts | 25 s | |
| Buildings and split | 29 s | 726 MB |
| Open 6 of 16 tiles | 1.8 to 3.4 s | about 800 MB |
| Open the whole world, without the parts | 1.7 to 2.2 s | 1,147 MB |
| Update 7 tiles | 17 to 28 s | 905 MB |

One tile opens 6 to 15 of the 16, because the four parts are large next to the tiles. In a larger world the share is smaller.

An invented world of 16 × 16 km, 256 tiles, with 25,600 objects in two folders inside another: split in 56 s, 4 tiles open in 0.3 s, a change in them updated in 3 s with 4 tiles made again, the whole world open in 5.5 s. All 25,600 objects were in the tiles afterwards. The Editor stayed below 500 MB.

- Opened, built again without a change and updated: at 20,000 points a tile, ground and roads moved 0.000 m in all 16 tiles.
- One road raised by a metre: only the open tiles changed.
- At 61 ends where a road goes on in a closed part, the point beside the end raised by a metre: the shared edge moved 0.0000 m (57 ends compared), and the ground of the closed road, up to 20 m beyond, 8 cm at most.
- Play mode, buildings at 1,000 m: the farthest one shown was at 994 to 1,098 m and the nearest one hidden at 1,004 to 1,013 m, in three places.

## Tests

`WorldImportTests`, `StreamedWorldTests`, `WorldAreaTests`, `DistanceTests` and `ArcadeStreamingTests`. The whole suite on 2026-12-31:

| Project | Passed | Skipped | Failed |
| --- | --- | --- | --- |
| Unity 6000.6, with Arcade Road Builder | 96 | 0 | 0 |
| Unity 6000.6, without it | 92 | 4 | 0 |
| Unity 6000.7, without it | 92 | 4 | 0 |

The four that are skipped need the asset. A split and an update are cancelled at the start and in the middle of each stage. `ImportJob.Stop` and `StreamedWorld.Ask` stand in for the Cancel button and for the question about saving.

## Limits

- The end of a road that goes on in a closed part has to stay in place.
- Not tried: hundreds of tiles with roads of the asset, Unity 6000.0, consoles and phones.
- Millions of objects still need one object each. That is another change.
