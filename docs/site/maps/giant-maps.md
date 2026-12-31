# Giant maps: a whole country, step by step

Make a map of a whole country and open it in Unity. The example is all of Japan: 1,648 km of real relief, with its satellite picture and 105,861 km of roads.

## TL;DR

1. In **Real map**, type the coordinates of the country and choose **Large region**.
2. Set **One sample every (m)** to 31 and **Over the relief** to **Highways only**.
3. Click **Import region** and wait: about 1 to 2 hours for Japan.
4. Under **Saved regions**, click **Unity** and extract the ZIP.
5. In Unity, install the package and open **Tools → YmirLand → Terrain Builder**.
6. In **Import**, click **Choose Export…**, pick `unity/terrain.json` and click **Import World**.
7. Save the scene.

[![Mount Fuji, from the map of all Japan in Unity](https://cdn.sims.dev.br/forge/media/ymirland/1.2.0/japan-fuji.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/1.2.0/japan-fuji.mp4)

## Before you start {#before}

| You need | For all of Japan |
| --- | --- |
| Time | about 2 to 3 hours, most of it without you |
| Free disk | about 15 GB |
| Memory for Unity | up to 33 GB with everything open |
| Unity | 6000.0 or later |

With less memory, make a part of the country first. The steps are the same.

## 1. Choose the country {#area}

1. Open YmirLand and click **Real map**, at the top.
2. At the left, open **Coordinates**.
3. Type **North** 45.6, **South** 31, **West** 129.5 and **East** 146. The rectangle now covers Japan.
4. At the right, click **Large region**.

![Japan chosen on the map](/images/ui/giant-area.webp)

For another country, drag the corners of the rectangle. The area is always a square: when the country is narrow, sea or neighbours come along. [Map sizes](sizes.md) compares some countries and islands.

## 2. Choose the detail {#detail}

Still at the right, set:

| Field | For Japan | Why |
| --- | --- | --- |
| **Elevation** | Terrarium · AWS | covers the whole world |
| **Imagery** | Sentinel-2 · EOX | covers the whole world |
| **One sample every (m)** | 31 | the source measured about one every 30 m |
| **Over the relief** | **Highways only** | the streets of a country are too many |

Read the plan under the fields. It shows the download, the disk and the time before anything starts.

- A smaller number in **One sample every (m)** does not show more: at this size the source has no finer relief.
- To go faster, raise **Requests at once**, at the left, to 20. The map servers may refuse some requests: see [Set the download speed](regions.md#speed).

## 3. Download {#download}

1. Click **Import region**.
2. The page says how many road requests there are. Click **Go on**.
3. Wait for all the stages to end.

![Stages of the download](/images/ui/giant-progress.webp)

You can click **Cancel** or close the app. Import again with the same settings, and only what is missing comes.

## 4. Export to Unity {#export}

1. Under **Saved regions**, find the region. Leave **Unity tiles** on **Suggested**: 16 × 16 for Japan.
2. Click **Unity** and wait 10 to 20 minutes.
3. The page shows where the ZIP is: `regions/<name>/exports`, in the app folder.
4. Extract the whole ZIP to a folder that will not move.

## 5. Install the package in Unity {#package}

1. Open your project in Unity.
2. Choose **Window → Package Manager**.
3. Click **+** and choose **Install package from git URL**.
4. Paste the address below and click **Install**.

```text
https://github.com/SimStm/YmirLand.git?path=/engine/unity
```

It needs [Git](https://git-scm.com/downloads). Without it, choose **Install package from disk** and pick `unity/Package/package.json` in the folder you extracted.

## 6. Import the terrain {#terrain}

1. Save an empty scene and choose **Tools → YmirLand → Terrain Builder**.
2. In **Import**, click **Choose Export…** and pick `unity/terrain.json`. The roads of the same export are found by themselves.
3. In **Roads**, choose **None** for now, to see the ground first.
4. Under **When it ends**, choose **One Scene**.
5. Click **Import World**. Unity says how long it takes.

![Import, in the Terrain Builder, with the export of a smaller area](/images/ui/place-import.webp)

When it ends, the grid is in the **Hierarchy** and all of Japan in the **Scene**. Click the grid to see it in the **Inspector**. To fly closer, press `F` over a tile you selected, and hold the right button with `W`, `A`, `S`, `D`.

![All of Japan in the Unity Editor, with the grid in the Inspector](/images/ui/giant-inspector.webp)

## 7. Import the roads {#roads}

1. In the same **Import** section, choose **Simple** in **Roads**.
2. Click **Import What Is Missing**.
3. Save the scene with `Ctrl+S`.

![Roads around Tokyo Bay](/images/ui/giant-roads.webp)

From 50,000 roads on, they are joined by tile, so that the country fits in memory. Joined roads have no spline to edit.

With Arcade Road Builder, a map this large needs a lot of memory. Unity asks before it starts when there is not enough, and [Memory for large maps](../about/arcade-road-builder.md#memory) shows how to import in parts.

## 8. Get it ready to play {#play}

1. In **Textures**, click **Paint All** to put grass, forest, rock and sand on the ground.
2. In **Tiles**, click **Split World into Tiles**. Near tiles then load around the player.
3. Keep **Recentre Distance** at 5000: numbers lose precision far from the origin. See [Far from the origin](../export/unity-streaming.md#origin).
4. To change a place later, open only its tiles: see [Edit a split world](../export/unity-edit-tiles.md).

Painting and splitting were not measured with all of Japan. Try them first in a copy of the scene.

## How long Japan took {#times}

Measured on a PC with 64 GB of memory, with **Requests at once** on 20. The usual 5 take about 2 hours to download.

| Step | Time | Size |
| --- | --- | --- |
| Relief: 3,477 pieces | about 15 min | |
| Picture | 6 min | |
| Roads: 255 requests | 12 min | |
| Joining it all | about 20 min | 2.0 GB on disk |
| Export: 16 × 16 tiles of 4097 samples | 17 min | 1.2 GB |
| Terrain in Unity | 7 min 30 s | 5.4 GB in the project |
| Roads in Unity: 464,384 stretches | 5 min 20 s | 1.2 GB in the project |

The time of the downloads depends on the servers of the day. This region was asked for from the command line, as a rectangle of 1,648 km; the square of the app is a little larger, 1,787 km.

## What it looks like {#gallery}

[![The Japanese Alps](https://cdn.sims.dev.br/forge/media/ymirland/1.2.0/japan-alps.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/1.2.0/japan-alps.mp4)

[![Tokyo Bay](https://cdn.sims.dev.br/forge/media/ymirland/1.2.0/japan-tokyo.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/1.2.0/japan-tokyo.mp4)

One sample every 30 m shows mountains, valleys and coasts, seen from the air. Close to the ground it is soft. For a place to drive in, make [a smaller region](regions.md) with finer relief.

::: warning About these pictures
The Sentinel-2 picture has white bands over the middle of Japan. In these pictures and videos the ground has the seamless photo of the Geospatial Information Authority of Japan (GSI) instead, sharper around Mount Fuji, and the sea has a single colour. Relief: Terrain Tiles on AWS. Roads: Overture Maps Foundation, © OpenStreetMap contributors.
:::

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| **Incomplete** after the download | the server refused some pieces | click **Continue** a little later, or lower **Requests at once** |
| "… samples a side are too many" | the area is too large for that distance | type a larger **One sample every (m)** |
| Unity closes or stops during the import | not enough memory | close other programs, or make a smaller region |
| White bands or clouds on the ground | they are in the satellite picture | choose another **Imagery**, or [your own source](own-sources.md) |
| A lonely sharp peak or hole | the free relief source has a few false heights | in **Terrain Builder → Heights**, select the tile and use **Smooth**, before the roads |
| The roads miss the terrain | the `city.json` is from another export | use both files of the same ZIP |

## Related

- [A real place in Unity, step by step](../real-place/index.md)
- [Map sizes](sizes.md): compare countries and islands
- [Large regions](regions.md): all the settings
- [Terrain Builder](../export/unity-builder.md)
- [Worlds that load by distance](../export/unity-streaming.md)
