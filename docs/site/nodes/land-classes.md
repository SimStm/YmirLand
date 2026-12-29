# Land classes

Holds the map of what covers the ground, one colour for each class, and corrects it.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Land classes` and press **Enter**.
2. Connect the picture of the map to **A**.
3. Comes with a real area. To correct a place, paint a **Mask**, connect it, and choose what the class there becomes in **Change to**.
4. **What you see:** the corrected map. An export with Unity tiles takes it along, one file per tile, even when nothing is connected to it.

## How to use

![Land classes: before on the left, after on the right](/images/nodes/landYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (colour) | The picture of the map. |
| **Mask** | Optional: where the change happens. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Clean specks** | 0 | 0–100 | Takes the most common class around each point: specks go and borders get smooth. 0 changes nothing. |
| **Class to change** | Any | Any, River water, Sand, Soil, Rock, Snow, Grass, Shrubs, Trees, Crops, Built, Wetland | Only this class changes. **Any** changes all of them. |
| **Change to** | Keep | Keep, River water, Sand, Soil, Rock, Snow, Grass, Shrubs, Trees, Crops, Built, Wetland | What the class becomes. **Keep** leaves the map as it is. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Land classes: water, sand, forest and town](../maps/land-classes.md)
- [All nodes](index.md)
