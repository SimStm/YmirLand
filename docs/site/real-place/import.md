# Step 2: import the place into Unity

Bring the export into Unity with one window: terrain, roads, buildings and trees, split into tiles that load by distance.

## TL;DR

1. Install the package from `https://github.com/SimStm/YmirLand.git?path=/engine/unity`.
2. Save an empty scene.
3. Choose **Tools → YmirLand → Terrain Builder**, click **Choose Export…** and pick `unity/terrain.json`.
4. Choose the roads and the buildings, and drag tree prefabs into **Trees**.
5. Under **When it ends**, choose **Split into Tiles**.
6. Click **Import World**.

## Install the package {#install}

Once per project. The package is free.

1. Install [Git](https://git-scm.com/downloads) and restart Unity.
2. Choose **Window → Package Manager**.
3. Click **+** and choose **Install package from git URL…**.
4. Paste this address and click **Install**:

```text
https://github.com/SimStm/YmirLand.git?path=/engine/unity
```

![The package in the Package Manager](/images/ui/place-package.webp)

Without Git or internet, choose **Install package from disk…** and pick `unity/Package/package.json` in the folder of the export.

## Prepare the scene {#scene}

1. Choose **File → New Scene** and pick a scene with a camera and a light.
2. Save it in a folder of its own, for example `Assets/Sintra/Sintra.unity`. The tiles go beside it.

## Choose the export {#choose}

1. Choose **Tools → YmirLand → Terrain Builder**.
2. Open **Import** and click **Choose Export…**.
3. Pick `unity/terrain.json` in the folder you extracted. Roads, buildings and trees of the same export are found by themselves.

## Choose what to build {#options}

Go through the numbered boxes, from top to bottom.

![Import, with the choices of the example](/images/ui/place-import.webp)

| Box | Choose | Notes |
| --- | --- | --- |
| **1. Terrain** | nothing | it says how many tiles there are |
| **2. Roads** | **Simple** | flat meshes over the ground. **Arcade Road Builder** is a separate asset: see [Roads with Arcade Road Builder](arcade-roads.md) |
| **2. Roads**, **Level the Ground** | on | makes the ground flat across the streets |
| **3. Buildings** | **Modular** | walls with windows, doors and roofs. **Simple** is lighter, for areas larger than a town |
| **3. Buildings**, **Colliders** | **Near Players** | buildings are solid only around the player |
| **4. Trees** | your prefabs | see [Add the trees](#trees) |
| **5. When it ends** | **Split into Tiles** | near tiles load while the game runs. **One Scene** keeps all in one scene |

Leave **Load Distance** and **Far Detail** at `0`: the package chooses them.

## Add the trees {#trees}

The map says where each tree is, how tall, and its type when somebody wrote it down. You choose the models.

1. Drag your tree prefabs onto **Drag tree prefabs here**, as many as you want. A folder works too.
2. Look at **Type** in each row. It is read from the name of the prefab, and you can change it.
3. In **How Often**, set how much each model is used among those of the same type.

![The list of trees, with several models of each type](/images/ui/place-trees.webp)

| **Type** | Which trees of the map take the model |
| --- | --- |
| **Broadleaved** | trees with broad leaves, such as oak and birch |
| **Needleleaved** | conifers, such as pine and spruce |
| **Palm** | palms |
| **Any** | trees whose type has no model of its own, or is not in the map |

- Keep at least one model of the type **Any**. Many trees have no type in the map, and without it they are left out.
- Two models of one type at 100% and 50% come out as 67% and 33%: the number beside the slider is the real share.
- The size of each tree comes from the map, whatever the size of the prefab.
- The same map with the same list always gives the same trees.
- No prefabs? Leave the list empty, or export some for free from [AskrGarden](https://forge.sims.dev.br/askrgarden/).

## Import {#import}

1. Click **Import World**.
2. If it asks about the time, click the button to go on.
3. Wait. The bar says which step is running. **Cancel** stops and keeps the steps that are done.
4. When it ends, save the scene.

**World** now says **Split into 16 tiles**. The scene is almost empty on purpose: the tiles are in `Assets/Sintra/YmirLand Terrain Streamed` and load when the game runs.

![A street of the example, with simple roads](/images/ui/place-street.webp)

## Optional: paint the ground {#paint}

By default the ground shows the satellite picture, which is blurred from close by. You can put grass, forest floor and rock on it. Do it **before the roads**, because the work is on the whole ground.

1. In **Import**, choose **None** for **Roads** and for **Buildings**, leave **Trees** empty, and choose **One Scene**.
2. Click **Import World**. Only the terrain comes.
3. Open **Textures** and click **Paint All**.
4. Go back to **Import** and choose the roads, the buildings, the trees and **Split into Tiles**.
5. Click **Import What Is Missing**.

![Textures, with the result on the map](/images/ui/place-painted.webp)

From far away the ground still has the colours of the picture. To change the textures, see [Terrain Builder](../export/unity-builder.md).

## You are ready when {#ready}

- **World** says **Split into 16 tiles** and, in green, **The tiles are up to date**;
- pressing **Play** shows the town.

Next: [Edit the world](edit.md), or [Set the distances and play](play.md).

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| **Install package from git URL** fails | Git is not installed, or Unity was open when you installed it | install Git and restart Unity |
| "Save the scene first" | the tiles go to a folder beside the scene | save the scene and click again |
| **Arcade Road Builder** is grey | the asset is not in the project. It is sold separately | choose **Simple** |
| "No city.json of this area was found" | the file was moved, or the export has no roads | extract the ZIP again, or click **Choose city.json…** |
| "… trees will be left out" | no model has their type | add a model of the type **Any** |
| The scene is empty after the import | the world is in tiles | press **Play**, or click **Edit Whole World** |
| Trees or houses above or below the ground | they came before the roads | delete them and click **Import What Is Missing** |

## Related

- [A real place in Unity, step by step](index.md)
- [Terrain Builder in Unity](../export/unity-builder.md)
- [Streets, buildings and trees in Unity](../export/unity-city.md)
- [Worlds that load by distance](../export/unity-streaming.md)
