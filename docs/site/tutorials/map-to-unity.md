# From the map to Unity

Take Russian Hill, a real neighbourhood of San Francisco, into a Unity scene: terrain, simple road meshes, modular buildings and trees.

[![Watch the video](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/unity-en.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/unity-en.mp4)

## TL;DR

1. In **Real map**, import 1 km of the place with **Include roads and buildings** on.
2. Click **city.json** to save streets, buildings and trees, then **New project**.
3. In the **Output** tab, set **Unity tiles** to **2 × 2** and press `Ctrl+E`.
4. In Unity, install the package from `unity/Package/package.json` in the ZIP.
5. Use **Tools → YmirLand** in this order: **Import Terrain Grid**, **Import Road Splines**, **Import Modular Buildings**, **Import Vegetation**.
6. Save the scene.

## What you will make {#result}

![Russian Hill in Unity, imported by the YmirLand package](/images/ui/unity-city.webp)

The package builds a map to drive or walk through, not a copy of the real street: the roads are simple meshes that follow the ground, and the buildings are made of modules inside the real footprints.

## In YmirLand {#app}

1. Open **Real map**, search for `Russian Hill, San Francisco` and set **Side (m)** to 1000.
2. Choose **USGS 3DEP** and **NAIP**, with **Image detail** at ×2.
3. Turn on **Include roads and buildings** and **Trees seen in the photo**, and click **Import area**.
4. Click **city.json** and save the file. It carries streets, buildings and trees, with the credits.
5. Click **New project**.
6. In **Properties**, open **Output** and set **Unity tiles** to **2 × 2**.
7. Press `Ctrl+E` and extract the whole ZIP to a folder that will not move.

## In Unity {#unity}

The film uses the menu, one command at a time. The [Terrain Builder](../real-place/import.md) now does the same in one window.

1. Open **Window → Package Manager**, click **+** and choose **Install package from disk**. Select `unity/Package/package.json`. It also installs [from GitHub](../export/unity-terrain.md#install).
2. Choose **Tools → YmirLand → Import Terrain Grid** and open `unity/terrain.json`. The ground appears with the aerial photo.
3. Select the new grid object. Choose **Import Road Splines** and open `city.json`.
4. With the grid selected, choose **Import Modular Buildings** and open the same file.
5. Choose **Import Vegetation**, give it a tree model and open the same file. The trees of the film come from [AskrGarden](https://forge.sims.dev.br/askrgarden/).
6. Save the scene.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| "Building modules not found" | the package was copied without its `Kit` folder | extract the whole ZIP and install the package again |
| "Select the terrain exported from the same geographic area" | `city.json` and the terrain come from different imports | export both from the same import, without a crop |
| Buildings float or sink near streets | they came before the roads | undo, then import roads first |

## Related

- [A real place in Unity, step by step](../real-place/index.md)
- [Streets, buildings and trees in Unity](../export/unity-city.md)
- [Unity terrain](../export/unity-terrain.md)
- [Arcade Road Builder, coming soon](../about/arcade-road-builder.md)
