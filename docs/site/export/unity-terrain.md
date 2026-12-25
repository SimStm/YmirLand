# Unity terrain

Export the terrain as native Unity Terrains that fit each other, with their colours, colliders and neighbours already set.

## TL;DR

1. In **Properties → Output**, set **Unity tiles** to **2 × 2** or more and press `Ctrl+E`.
2. Extract the whole ZIP to a folder that will not move.
3. In Unity, open **Window → Package Manager**, click **+**, choose **Install package from disk** and pick `unity/Package/package.json`.
4. Choose **Tools → YmirLand → Import Terrain Grid** and open `unity/terrain.json`.
5. Save the scene. You should see the terrain with its colours.

## Connect multiple Unity Terrains {#unity-grid}

![Unity tile settings](/images/ui/unityTiles.webp)

1. Select a height or surface output. Pick 513 samples and 2000 m width. Set **Unity tiles** to **4 × 4** and use the full area. Export the ZIP and extract it. Each of the 16 tiles covers 500 m with 129 samples per side. Adjacent tiles share the last sample.
2. Install the importer once in the Unity Package Manager. Choose **Install package from disk** and select **unity/Package/package.json**. Keep the package folder at a stable location outside Assets.
3. In the destination scene choose **Tools → YmirLand → Import Terrain Grid** and select **unity/terrain.json**. Save the scene. Move the grid root to reposition all tiles together. Keep scale at one.
4. Inspect the TerrainGrid component. **Reconnect Terrains** restores the links. A new import creates another asset folder and grid. Undo removes the scene objects while retaining the assets.

![Connected grid rendered after scene reload](/images/ui/unityGrid.webp)

![Same tiles moved apart for inspection](/images/ui/unitySplit.webp)

The second view temporarily moves the tiles apart for inspection. Heights and colours use the same borders. Each Terrain has a collider and one baked colour layer. Unusual crop sizes may be resampled. Increasing the tile count divides existing detail. The source grid goes up to 8193 samples per side.

## Refine the Unity grid {#refinement}

![Per-tile resolution and displacement](/images/ui/refinedTiles.webp)

1. Start with a 513-sample field and choose a **4 × 4** grid. Set **Tile samples** to 1025. Shared borders give 4097 samples per axis. A 2000 m terrain now has a spacing of approximately 0.49 m.
2. Leave **Procedural detail** at zero to interpolate the elevation data. To add synthetic ridges on slopes, try 42. The control appears when the output has at least twice the source intervals. Use the same seed to reproduce it. For a measured DEM, keep this setting at zero.
3. Export and import as described above. The base graph, generic mesh and other engine packages keep their own resolution. The Unity textures use interpolated colour.

![4097 samples across sixteen Unity Terrains](/images/ui/refinedUnity.webp)

The exporter writes one tile at a time. The uncompressed size is for height and RGB samples only. Allow extra memory and disk space when loading all Terrains in Unity. The maximum selectable grid has 32769 samples per axis. Start with a small grid to check the receiving project.

## Connect independently exported regions {#world}

1. Select **Ridges** or **Noise** in the graph. In the **Terrain** tab of Properties enable **World grid**. Enter the column, row and width in metres. Press Enter to confirm each field. These are procedural region indices. Use the real map for geographic coordinates.
2. Export the entire cell to Unity with a 2 × 2 grid. Use the right arrow to step one column east and export again. Keep generator settings, seed, width, resolution and refinement identical. Each cell contains four Terrains.

![World coordinates in the editor](/images/ui/world.webp)

3. Install the package once ([how](#unity-grid)) and import each `unity/terrain.json`. The roots initially overlap. In the Hierarchy select the roots with the stationary anchor last. Choose **Tools → YmirLand → Join Selected World Cells**. Save the scene. To extend the region include all linked roots in the selection.

![Three regions with 12 Unity Terrains](/images/ui/worldUnity.webp)

The importer checks seams before moving roots. One row south follows negative Unity Z. Placement uses integer cell differences. Keep the loaded region near the local origin. Distant regions do not stream automatically. If filters or erosion change the edges, export the whole terrain as one multi-tile grid.

## Ground textures seen from close up {#ground}

The picture of the terrain looks right from far away and blurred under a player's feet. The package can put tiled textures in its place, with normal maps, and pick where each one goes.

![The same place with the picture and with ground textures](/images/ui/groundUnity.webp)

1. Select the grid root in the Hierarchy.
2. Choose **Tools → YmirLand → Ground Textures → Landscape** for nature, or **Town** for a city.
3. Look at the terrain from close up. Not happy with it? Choose **Back to the Picture**.
4. Import the streets, buildings and trees after this step, not before.

| Option | What it paints |
| --- | --- |
| **Landscape** | grass, dry grass, soil, loose stones and snow by the colour of the picture; rock where the ground is steeper than about 40° |
| **Town** | concrete, and grass where the picture is green |

- The **Ymir/Terrain** shader hides the repeat of the textures, projects them from the side on cliffs and lets stones stand out where two layers meet. It works in URP, HDRP and the Built-in pipeline of Unity 6. In URP or HDRP older than 17 the textures use the terrain shader of the pipeline, and the repeat shows.
- The result is a normal Unity terrain: paint over it with the **Paint Texture** tool. The material is `Ground.mat`, in the folder of the terrain.
- A terrain you painted with layers of your own is left alone.
- HDRP draws at most eight layers. This tool uses up to six.

From an editor script: `Ground.Dress(grid, Ground.Kind.Landscape)` and `Ground.Restore(grid)`, in `YmirLand.Editor`.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| **Tools → YmirLand** is missing | the package is not installed, or the project has a compile error | install it from disk and check the Console |
| Lines between tiles | the tiles lost their neighbours | click **Reconnect Terrains** on the grid |
| "The roads already shaped and painted this terrain" | ground textures come before the streets | undo or delete the streets, choose the textures, import the streets again |
| The package disappeared | the extracted folder was moved or deleted | keep it in a fixed place outside `Assets` |

## Related

- [Streets, buildings and trees in Unity](unity-city.md)
- [Large terrains and the graphics card](../terrain/large-terrains.md)
- [Rock: overhanging cliffs](../terrain/rock.md#cliff)
