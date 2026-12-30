---
type: Change
title: Memory of the roads in Unity
description: The app and the Unity package say when the roads of a map need more memory than the computer has, and lead to Import in Parts of Arcade Road Builder.
tags: [change, unity, memory, roads]
---

# Memory of the roads in Unity

An island with 48,000 roads needs 33.5 GB in Unity with Arcade Road Builder. Nothing said so before the Editor ran out of memory.

- `unity_memory(roads)` in `ymirland/build_cost.py` estimates the memory in one piece and in parts, and compares it with this computer (`terrain.computer_memory`). `list_regions`, `read_region` and `export_region` answer with it, so the page, the CLI and MCP share one number.
- `LargeRegion.tsx` shows it on a region only when it exceeds the memory of this computer or what is free, and asks before the export with an explanation of parts. Unity may run on another computer, so the export is never refused.
- `RoadMemory.cs` and `CityImporter.RoadsFit` do the same in Unity before Import Road Splines and in the Terrain Builder. With a version of the asset that has `OpenInParts`, the question opens its window with the map and the street look of the country.
- A map in parts has its networks in other scenes, so `TerrainGrid.roadNetwork` stays empty. `ArcadeShapes` asks the asset (`HasParts`), or the levelling of YmirLand would change the ground under finished roads.

## Limits

- The numbers were measured with street objects, on Gran Canaria. The simple roads of YmirLand are not covered.
- Free memory is known on Windows, and on Linux in the app. Elsewhere only the total counts.
- A map stretched to a terrain of another shape cannot be handed over in parts.
