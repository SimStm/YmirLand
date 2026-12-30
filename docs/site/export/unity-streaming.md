# Worlds that load by distance

Split a large terrain into scenes that load around the player, with the roads, buildings and trees that stand on them.

## TL;DR

1. Import the terrain, and then the roads and buildings.
2. Save the scene and select the grid.
3. Choose **Tools → YmirLand → Stream Terrain Grid**.
4. Press **Play** and move the camera. Tiles load as you come near.

## When you need it {#when}

A terrain that fits in memory does not need it: without streaming there is nothing to wait for. Split it when the scene takes too long to open, when memory runs out, or when the buildings of a whole city are too much to draw.

## Split the grid {#split}

1. Finish the terrain first: heights, textures, roads and buildings.
2. Keep the root of the grid without a parent, a rotation or a scale.
3. Choose **Tools → YmirLand → Stream Terrain Grid**. The [Terrain Builder](unity-builder.md) has the same button, with options.
4. Add the scenes of the tiles to the build when Unity builds your game. The tool puts them in the list for you.

- Each tile becomes a scene. What stands on it goes along, and a road goes with the tile where most of it is.
- A light mesh with the picture of the map shows every tile that is not loaded, up to the horizon.
- Roads of Arcade Road Builder go along as finished pieces: see [Roads of Arcade Road Builder](#arcade).
- The whole grid stays in `Source.unity`. To change it, choose **Open Streamed Grid to Edit**, and split it again.

## Roads of Arcade Road Builder {#arcade}

A terrain shaped by that asset splits in the same way, also when its roads were imported in parts. The tiles get a copy of the finished roads: lanes, sidewalks, bridges, street objects, levels of detail and colliders.

- Splitting needs a version of the asset that has it. An older one gives a message, and nothing changes.
- With a map in parts, finish the import and save the parts first. Splitting opens them one after the other.
- Roads are solid within 300 m of the player, like the buildings. Change it in **City Colliders**, on **Arcade Roads** in each tile.
- The copies are for driving on. They have no traffic of the asset, no light from lamps, and traffic lights that do not change.
- To edit the roads, open `Source.unity`, or the parts, and split again. Do not add the parts to the build: the tiles have their roads.
- There all roads are one network, so a road that crosses the border of a tile is edited like any other, and the split cuts it without a gap or a step.
- Always split again after you change the ground or the roads. The tiles share the heights of the terrain with `Source.unity`, so their ground changes at once, while their roads stay the old ones until then.

An area of 13 × 13 km of Gran Canaria, with 703 roads, sidewalks and street objects, seen from its densest town in a Windows build:

| | One scene | Tiles, **Load Distance** 1000 |
| --- | --- | --- |
| Memory of the game | 2.3 GB | 1.6 GB |
| Road and horizon meshes in memory | 685 MB | 340 MB |
| Terrain tiles in memory | 16 | 3 |

The first column grows with the map. The second depends on what is around the player.

## Set the distances {#settings}

Select the object with the **TerrainStreamer** component.

| Field | What it does |
| --- | --- |
| **Load Distance** | metres around the player where the tiles are loaded |
| **Margin** | extra metres before a tile leaves, so that it does not come and go at the border |
| **Solid Distance** | metres where the ground has a collider |
| **At Once** | tiles that load at the same time: one is smoother, more is faster |
| **Budget** | milliseconds of a frame for showing what stands on a new tile |
| **Recentre Distance** | metres from the origin at which the world moves back to it. 0 never moves it |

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
| The player falls when the game starts | the ground was not loaded yet | wait for `Settled` before you let the player go |
| Tiles appear late at high speed | they load one by one | raise **Load Distance**, or **At Once** to 2 |
| A tile is missing in the game but not in the Editor | its scene is not in the build | add the scenes of the folder to the build profile |

## Related

- [Terrain Builder in Unity](unity-builder.md)
- [Streets, buildings and trees in Unity](unity-city.md)
- [Large regions](../maps/regions.md)
