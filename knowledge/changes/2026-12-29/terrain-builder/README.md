---
type: Change
title: Terrain Builder
description: One window in Unity to import, shape, weld, texture, split and check a grid of terrains.
tags: [change, unity, terrain, textures]
---

# Terrain Builder

**Tools → YmirLand → Terrain Builder**, in UI Toolkit. Every action is also a method.

| Section | Code | What it does |
| --- | --- | --- |
| Import | `HeightmapImporter` | RAW, R16, PNG, TIFF and EXR of any program, through the same importer as an export of YmirLand |
| Heights | `GridHeights` | move, scale, flatten, smooth and replace the chosen tiles as one surface, with a fade towards the others |
| Seams | `GridHeights.Check`, `Weld` | measures and joins the borders, heights and paint |
| Textures | `GroundSet`, `GroundPainter` | rules by land class or colour, height and slope; hand painting is kept |
| Streaming | `Streaming` | see [unity-streaming](../unity-streaming/README.md) |
| Report | `GridReport` | size, heights, borders, textures, land classes, roads against the ground |

- `LandMap` keeps the land classes beside the terrain, and `GroundSet` the rules: both are assets.
- Two textures more in the package: sand and forest floor.
- `Ymir/Terrain`: a turn below 0 leaves the repeat of a layer as it is.
- `Ymir/Terrain`: the picture of the map covers the textures with the distance (`_Picture`, `_PictureFar`, `_PictureNear`, `_PictureFrom`, `_PictureTo`). Only soil textures made a forested country look brown from the air. `_PictureArea` says where the grid is, and the global `_YmirMoved` how far a `TerrainStreamer` moved the world.

## Decisions

- **Undo.** The Undo of Unity does not cover heights and paint of many tiles. `GridHistory` writes the touched tiles to `Temp/YmirLandUndo` and answers the undo of the Editor.
- **Hand work.** `PaintMemory` keeps one number for each block of 8 × 8 painted points. A block whose number changed was painted by hand and stays.
- **Range.** Ground above or below the range of the terrain gives all the tiles a larger one, at the same heights.
- **No line where Unity changes to its baked colours.** Beyond the base map distance of a terrain Unity draws one baked picture, without the bumps and the shade of the stones. `YmirPicture` fades both out with the distance, so the two look the same where they meet.
- **Options are saved first.** Unity can read an asset again from its file while others are made. `GroundPainter.Keep` saves the rules before a paint, or options set by a script would go back.
- **Order.** Heights do not change under a road network of Arcade Road Builder.

## Checks

`Tests/Editor/GridTests.cs`, in the Editor.

Mount Fuji, 63.5 km, 8 × 8 tiles of 513, painted by land classes with the default rules. Unity 6000.6, PC:

| Pipeline | Import | Paint | Paint again | Assets |
| --- | --- | --- | --- | --- |
| URP | 17 s | 47 s | 40 s | 804 MB |
| HDRP | 16 s | 47 s | 39 s | 804 MB |
| Built-in | 23 s | 62 s | 43 s | 804 MB |

The report found every one of the 112 borders closed and 7 textures in use. The pictures look the same in the three.
