# Worlds that load by distance

Split a large terrain into tiles that load around the player, with the roads, buildings and trees that stand on them.

## TL;DR

1. Save the scene and choose **Tools → YmirLand → Terrain Builder**.
2. In **Import**, click **Choose Export…** and pick `unity/terrain.json`.
3. Choose the roads, the buildings and the trees.
4. Under **When it ends**, choose **Split into Tiles**.
5. Click **Import World**.
6. Press **Play** and move the camera. Tiles load as you come near.

## When you need it {#when}

A terrain that fits in memory does not need it: in one scene there is nothing to wait for. Split it when the scene takes too long to open, when memory runs out, or when the buildings of a whole city are too much to draw.

Splitting is not the end of the work. You can open the world again, whole or only some tiles: see [Edit a split world](unity-edit-tiles.md).

## A very large terrain with many roads {#large}

This order keeps the memory low and lets you edit a small area later.

1. Save an empty scene. The tiles go to a folder beside it.
2. In **Import**, choose the export. To change heights by hand first, choose **None** for roads, buildings and trees, import, and come back.
3. In **Roads**, choose **Simple**. With Arcade Road Builder in the project, choose it and turn on **In Parts**.
4. In **Buildings**, choose **Simple**. **Modular** is for a district, not for a whole region.
5. Under **When it ends**, choose **Split into Tiles**, and click **Import World**.
6. With **In Parts**, the **Import Map** window opens. Click **Import Roads** there. When it ends, come back and click **Import What Is Missing**.
7. In **World**, set how far each group is [shown](#groups).

- One road network opens only as a whole. Roads in parts open with the tiles they stand on.
- Heights, seams and textures by rules work on the whole ground. Do them before you split, or open the whole world for them.
- Simple roads are joined from 50,000 stretches on, and then have no splines to edit.

Measured with 4 × 4 km around Sintra, in 16 tiles, with 2,710 roads of Arcade Road Builder in 4 parts and 4,101 simple buildings:

| Step | Time |
| --- | --- |
| Terrain | 4 s |
| Roads, in 4 parts | 25 s |
| Buildings, and the split | 29 s |
| Open 6 tiles to edit | 3 s |
| Update the 7 tiles that a change reached | 28 s |

The size of the world matters little when you open a few tiles: in an invented one of 256 tiles with 25,600 objects, 4 tiles opened in less than a second.

## Split a terrain that is in the scene {#split}

1. Finish the terrain first: heights, textures, roads and buildings.
2. Keep the root of the grid without a parent, a rotation or a scale.
3. In the **Terrain Builder**, open **Tiles** and click **Split World into Tiles**. The same command is in **Tools → YmirLand**.
4. Keep the scenes of the tiles in the build when Unity builds your game. The tool puts them in the list for you.

| Field | What it does |
| --- | --- |
| **Load Distance** | metres around the player where the tiles are loaded. 0 chooses it by the size of the tiles |
| **Far Detail** | squares on a side of the light mesh of each tile. 0 chooses it by the number of tiles |
| **Keep Splines** | keeps the splines of the simple roads in the game too |

- Each tile becomes a scene. What stands on it goes along, and a road goes with the tile where most of it is.
- A light mesh with the picture of the map shows every tile that is not loaded, up to the horizon.
- Roads of Arcade Road Builder go along as finished pieces: see [Roads of Arcade Road Builder](#arcade).
- Your own objects go along too, when they are inside the terrain: see [Your own objects](unity-edit-tiles.md#objects).

## Roads of Arcade Road Builder {#arcade}

A terrain shaped by that asset splits in the same way, also when its roads were imported in parts. The tiles get a copy of the finished roads: lanes, sidewalks, bridges, street objects, levels of detail and colliders.

- Splitting needs a version of the asset that has it. An older one gives a message, and nothing changes.
- With a map in parts, finish the import and save the parts first. Splitting opens them one after the other.
- Roads are solid within 300 m of the player, like the buildings. Change it in **City Colliders**, on **Arcade Roads** in each tile.
- The copies are for driving on. They have no traffic of the asset, no light from lamps, and traffic lights that do not change.
- Do not add the parts to the build: the tiles have their roads.
- A road that crosses the border of a tile is cut without a gap or a step.

An area of 13 × 13 km of Gran Canaria, with 703 roads, sidewalks and street objects, seen from its densest town in a Windows build:

| | One scene | Tiles, **Load Distance** 1000 |
| --- | --- | --- |
| Memory of the game | 2.3 GB | 1.6 GB |
| Road and horizon meshes in memory | 685 MB | 340 MB |
| Terrain tiles in memory | 16 | 3 |

The first column grows with the map. The second depends on what is around the player.

## Show each group up to its own distance {#groups}

A house matters from farther away than a stone. In **World**, under **Shown up to**, each folder of the world has a distance in metres.

![Distances of the groups, in the Terrain Builder](/images/ui/unityWorldDistances.webp)

| Group | A good start |
| --- | --- |
| Roads | 0 |
| Buildings | 3000 |
| Trees | 1000 |
| Stones and small props | 200 |

- 0 shows the group as far as tiles are loaded. No group is seen farther than **Load Distance**.
- A folder inside another takes the distance of the one it is in, until you give it its own.
- It works at once, without updating the tiles.
- From a script, also while the game runs: `streamer.SetDistance("YmirLand City", 800)`, for a quality setting for example.

## Set the loading {#settings}

Select the object with the **TerrainStreamer** component.

| Field | What it does |
| --- | --- |
| **Load Distance** | metres around the player where the tiles are loaded |
| **Margin** | extra metres before a tile leaves, so that it does not come and go at the border |
| **Solid Distance** | metres where the ground has a collider |
| **At Once** | tiles that load at the same time: one is smoother, more is faster |
| **Budget** | milliseconds of a frame for showing what stands on a new tile |
| **Recentre Distance** | metres from the origin at which the world moves back to it. 0 never moves it |
| **Groups** | how far each group is shown, the same as in the Terrain Builder |

The component follows the main camera and every object with a **PhysicsFocus**. A server without a camera uses only the second.

## Far from the origin {#origin}

Numbers lose precision far from the origin: past some 10 km, wheels and shadows start to tremble. Set **Recentre Distance** to 5000 and the world moves back under the player when they get that far. A terrain wider than 60 km starts with 5000.

- Everything in the loaded scenes moves with it. To move your objects yourself, turn off **Move Everything** and listen to `TerrainStreamer.WorldMoved`.
- `Fixed(position)` gives the place in the world as if it had never moved: use it to save games and between computers.
- Static batching and baked occlusion do not work with a world that moves.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| "Splitting roads of Arcade Road Builder into tiles needs a newer version" | the asset in the project cannot hand over its roads in pieces | update it, or import the streets as simple roads |
| "Save the scene first" | the tiles go to a folder beside the scene | save it and try again |
| The player falls when the game starts | the ground was not loaded yet | wait for `Settled` before you let the player go |
| Tiles appear late at high speed | they load one by one | raise **Load Distance**, or **At Once** to 2 |
| There are no distances under **World** | an earlier version made the tiles | click **Update Tiles** once |
| A tile is missing in the game but not in the Editor | its scene is not in the build | add the scenes of the folder to the build profile |

## Related

- [A real place in Unity, step by step](../real-place/index.md)
- [Edit a split world](unity-edit-tiles.md)
- [Terrain Builder in Unity](unity-builder.md)
- [Streets, buildings and trees in Unity](unity-city.md)
- [Large regions](../maps/regions.md)
