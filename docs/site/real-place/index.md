# A real place in Unity, step by step

Take a real town from the map to a Unity world you can drive through and edit: terrain, roads, buildings and trees, from the first click to **Play**.

## TL;DR

1. [Export the place from YmirLand](export.md). You get a ZIP.
2. [Import it into Unity](import.md) with the Terrain Builder, split into tiles.
3. Optional, with an asset sold separately: [build the roads with Arcade Road Builder](arcade-roads.md).
4. [Edit some tiles](edit.md) and bring the changes into the game.
5. [Set the distances and press Play](play.md).

![Sintra in Unity, with the roads of the YmirLand package](/images/ui/place-air.webp)

## What you will make {#result}

The example is Sintra, in Portugal: 4 × 4 km around the palace in the middle of the town. Follow it once with the same values, then use your own place.

| In the example | How much |
| --- | --- |
| Area | 4 × 4 km, in 16 tiles of 1 km |
| Roads | 2,980 stretches, 256 km |
| Buildings | 5,553 |
| Trees | 374 |

The map changes every day, so your numbers will be a little different.

## What you need {#need}

| What | Required | Notes |
| --- | --- | --- |
| [YmirLand](../guide/install.md) | yes | free, for Windows, macOS or Linux |
| Unity 6000.0 or newer | yes | Built-in, URP or HDRP |
| The YmirLand package for Unity | yes | free. [Step 2](import.md#install) installs it |
| Internet | only to download the map | the export and Unity work without it |
| Tree prefabs | no | any you have. Without them the world has no trees |
| Arcade Road Builder | **no** | a separate product, **sold separately** and [coming soon](../about/arcade-road-builder.md). It is not part of YmirLand |

Everything in this guide works without Arcade Road Builder, except the page with its name. Skip that page if you do not have it: the package builds simple roads by itself.

## Choose your way {#ways}

| | Without the asset | With Arcade Road Builder |
| --- | --- | --- |
| Pages to follow | [1](export.md), [2](import.md), [edit](edit.md), [play](play.md) | [1](export.md), [2](import.md), [roads](arcade-roads.md), [edit](edit.md), [play](play.md) |
| Roads | flat meshes that follow the ground | lanes, intersections, sidewalks, lamps, bridges |
| Edit the roads | the splines of each road | the road tools of the asset |
| Cost | free | sold separately |

Not sure? Start without it. You can make the same world again later with the same export.

## How long it takes {#time}

Measured on one desktop computer, with the values of the example:

| Step | Time |
| --- | --- |
| Download the map | about 90 s |
| Export the ZIP | a few seconds |
| Terrain | 2 s |
| Paint the ground (optional) | 15 s |
| Simple roads | 6 s |
| Buildings: **Simple** / **Modular** | 3 s / 45 to 110 s |
| Split into tiles | 15 to 55 s |
| Arcade Road Builder, in 5 parts (optional) | 30 s |

The time that the window shows before it starts is an estimate, and usually longer than this.

## Words used here {#words}

| Word | Meaning |
| --- | --- |
| **Export** | the ZIP that YmirLand writes for Unity |
| `terrain.json` | the file of the export that you open in Unity |
| `city.json` | roads, buildings and trees. Unity finds it by itself |
| **Tile** | one square of the terrain. In a split world, one scene |
| **Split world** | near tiles load while the game runs, and far ones show as a light mesh |
| **Editable world** | the copy you work on. **Update Tiles** brings it into the game |
| **Terrain Builder** | the window of the package: **Tools → YmirLand → Terrain Builder** |
| **Part** | a group of roads of Arcade Road Builder in a scene of its own |

Names in bold are written as they appear on the screen, in English.

## For AI assistants and scripts {#automation}

The same steps have commands: see [The same steps by command](automate.md). It lists the values, the order and how to check each result.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| You do not know which step you are in | each page starts where the last one ended | read "You are ready when" at the end of each page |
| The place is much larger than the example | larger places need other values | see [For a larger place](export.md#larger) |

## Related

- [Large regions](../maps/regions.md)
- [Worlds that load by distance](../export/unity-streaming.md)
- [Terrain Builder in Unity](../export/unity-builder.md)
- [Arcade Road Builder, coming soon](../about/arcade-road-builder.md)
