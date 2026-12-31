# Unity terrain

Export the terrain as native Unity Terrains that fit each other, with their colours, colliders and neighbours already set.

## TL;DR

1. In **Properties → Output**, set **Unity tiles** to **2 × 2** or more and press `Ctrl+E`.
2. Extract the whole ZIP to a folder that will not move.
3. In Unity, [install the package](#install), from GitHub or from the export.
4. Choose **Tools → YmirLand → Import Terrain Grid** and open `unity/terrain.json`.
5. Save the scene. You should see the terrain with its colours.

Unity 6 (6000.0) or later is needed. A large grid says how long it will take before it starts, and the bar shows the stage and the time left.

## Install the package {#install}

Install it once per project, in one of two ways.

**From GitHub**, without keeping any file:

1. Install [Git](https://git-scm.com/downloads) and restart Unity.
2. Open **Window → Package Manager**, click **+** and choose **Install package from git URL**.
3. Paste this address and click **Install**:

```text
https://github.com/SimStm/YmirLand.git?path=/engine/unity
```

To stay on one version, add its tag at the end, such as `#v1.2.0`. To update, install from the same address again.

**From the export**, without internet: choose **Install package from disk** and pick `unity/Package/package.json`. Keep that folder where it is.

The package is called `br.dev.sims.ymirland.importer`. Up to 1.1.0 it was `com.simsdev.ymirland`: remove that one before you install this one. Your scenes keep working.

Everything it makes goes to `Assets/SIMSDEV/YmirLand`, one folder for each import.

## Connect multiple Unity Terrains {#unity-grid}

A large terrain works better in Unity as a grid of tiles.

1. Select a height or a surface.
2. In the **Terrain** tab, set the resolution to 513 and the width to 2000 m.
3. In the **Output** tab, set **Unity tiles** to **4 × 4** and use the full area.
4. Press `Ctrl+E` and extract the ZIP. You have 16 tiles of 500 m.
5. In Unity, choose **Tools → YmirLand → Import Terrain Grid** and open `unity/terrain.json`.
6. Save the scene.

![Unity tile settings](/images/ui/unityTiles.webp)

![Connected grid rendered after scene reload](/images/ui/unityGrid.webp)

- Move the root to move all the tiles together. Keep its scale at 1.
- **Reconnect Terrains**, in the **TerrainGrid** component, links the tiles again.
- Each tile has a collider and one layer with the colour.
- Importing again makes another grid and another folder. Undo removes the objects of the scene and keeps the files.
- More tiles split the same detail. They do not add any.

![Same tiles moved apart for inspection](/images/ui/unitySplit.webp)

In this picture the tiles were moved apart by hand. Neighbours share the same heights and colours at the border.

## Refine the Unity grid {#refinement}

1. Set the resolution to 513 and **Unity tiles** to **4 × 4**.
2. Set **Tile samples** to 1025. The whole grid now has 4097 samples per side, one every 0.49 m on a terrain 2000 m wide.
3. Leave **Procedural detail** at 0 to keep the measured heights, only smoother. Use 0 for real places.
4. For an invented terrain, try 42. It adds small ridges on the slopes.
5. Export and import as in the section above.

![Per-tile resolution and displacement](/images/ui/refinedTiles.webp)

![4097 samples across sixteen Unity Terrains](/images/ui/refinedUnity.webp)

- **Procedural detail** appears when the tiles have at least twice the samples of the terrain.
- The same seed gives the same detail.
- Only the Unity tiles get finer. The other files of the ZIP keep the resolution of the project.
- The largest grid has 65,537 samples per side. Test a small one first: Unity needs memory for all the tiles. A grid of 16,385 per side, in 4 × 4 tiles of 4097, took 49 seconds to import and 655 MB in the project.
- A real place larger than a neighbourhood comes with its own detail: see [Large regions](../maps/regions.md).

## Connect independently exported regions {#world}

Make a world larger than one terrain by exporting cells that fit together.

1. Select **Ridges** or **Noise**.
2. In the **Terrain** tab, turn on **World grid**.
3. Type the column, the row and the width in metres. Press **Enter** after each one.
4. Export with **Unity tiles** in **2 × 2**.
5. Click the right arrow to go one column east.
6. Export again, without changing any other setting.
7. In Unity, import the `unity/terrain.json` of each cell. They start on top of each other.
8. In the Hierarchy, select their roots. Click last the one that must stay in place.
9. Choose **Tools → YmirLand → Join Selected World Cells**.
10. Save the scene.

![World coordinates in the editor](/images/ui/world.webp)

![Three regions with 12 Unity Terrains](/images/ui/worldUnity.webp)

- To add a cell later, select the roots that are already joined too.
- The package checks that the borders match before it moves anything. If a filter or an erosion changed the borders, export the whole terrain as one grid instead.
- One row south is negative Z in Unity.
- Joined cells do not load by distance. For that, use one grid and [split it into tiles](unity-streaming.md).

For a real place, use [Real map](../guide/first-map.md): these columns and rows are not coordinates of the Earth.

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
- Stones and rock can have real depth: turn on [relief](unity-surfaces.md#terrain) in the material.

To choose the texture of each kind of ground yourself, use the [Terrain Builder](unity-builder.md#textures).

From an editor script: `Ground.Dress(grid, Ground.Kind.Landscape)` and `Ground.Restore(grid)`, in `YmirLand.Editor`.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| **Tools → YmirLand** is missing | the package is not installed, or the project has a compile error | [install it](#install) and check the Console |
| "Invalid YmirLand terrain.json", or "needs a newer version" | the export is newer than the installed package | install the package of that export, `unity/Package/package.json`, or update the one from GitHub |
| Lines between tiles | the tiles lost their neighbours | click **Reconnect Terrains** on the grid |
| "The roads already shaped and painted this terrain" | ground textures come before the streets | undo or delete the streets, choose the textures, import the streets again |
| "Missing texture in the package", or no **Ymir/Terrain** shader | exports of YmirLand 1.0.0 left the shaders and the ground textures out of the package | install the package of a newer export or of the releases page |
| "GUID conflicts", or the same class twice | the old package, `com.simsdev.ymirland`, is still installed | remove it in the Package Manager |
| "No git executable was found" | Git is missing, or Unity was open when you installed it | install Git and restart Unity and Unity Hub |
| The package disappeared | the extracted folder was moved or deleted | keep it in a fixed place outside `Assets` |

## Related

- [A real place in Unity, step by step](../real-place/index.md)
- [Terrain Builder: heights, textures and checks](unity-builder.md)
- [Hide where meshes meet in Unity](unity-blending.md)
- [Streets, buildings and trees in Unity](unity-city.md)
- [Large terrains and the graphics card](../terrain/large-terrains.md)
- [Rock: overhanging cliffs](../terrain/rock.md#cliff)
