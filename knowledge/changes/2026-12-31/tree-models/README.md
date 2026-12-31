---
type: Change
title: As many tree models as you want
description: The trees of a map take any number of prefabs, each with a type and how often it is used, in the Terrain Builder and in Import Vegetation.
tags: [change, unity, vegetation]
---

# As many tree models as you want

The Unity package had four fields, one prefab for each type of leaf. A forest came out with one tree repeated.

- **Trees** is now a list (`Editor/TreeModels.cs`). Prefabs, models or a folder are dragged onto it, and each row has a type and how often it is used.
- The map still decides where the trees are, how many and how tall. The type of a tree (`leaf` in `city.json`) decides which models it can take: those of the type, or else those of the type **Any**.
- A tree takes its model from a hash of its id, so the same map with the same list gives the same trees.
- The type is read from the name of the prefab when it says one, such as pine or palm.
- The window says how many trees of each type the map has (`WorldSummary.leaves`), and how many would be left out.
- `CityImporter.TreePalette` keeps `fallback`, `broadleaved`, `needleleaved` and `palm` for scripts. They join `models`.

## Fixed on the way

- **Painted ground of a split world**: the place of the picture was written before the terrains had the new material, so it stayed in memory only. Tiles opened without the grid, as in the game, showed one flat colour far away. `GroundPainter.Dress` now places it last. A world painted before needs **Paint All** and **Update Tiles** once.
- **Street Look, Automatic**: the box of the map was read in the wrong order, so the window could name the wrong country. The import itself was right.
- **Time of an import**: `ImportJob` learned seconds for each unit of work, so a tiny map, mostly starting up, made a large one look many times slower: 23 minutes for an import of 2. It now adds up time and work, older imports counting half, from a few seconds at the usual speed. The old values are left behind under their old key.
- **Large region**: a stage that began and ended between two readings stayed as waiting after everything was done.

Tests: `TreeTests`, `WorldImportTests`, `ImportJobTests`.
