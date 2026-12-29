# Land class mask

Picks one class of the map of the ground, such as trees or water, as a mask.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Land class mask` and press **Enter**.
2. Connect the map of the ground to **A**.
3. Connect **Land classes** and choose the **Class**.
4. **What you see:** white where the ground has that class.

## How to use

![Land class mask: before on the left, after on the right](/images/nodes/landMaskYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (colour) | The map of the ground. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Soft edge** | 0 | 0–100 | How far the edge fades. 0 is a sharp edge. |
| **Class** | Trees | River water, Sand, Soil, Rock, Snow, Grass, Shrubs, Trees, Crops, Built, Wetland | The class that turns white in the mask. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Land classes: water, sand, forest and town](../maps/land-classes.md)
- [All nodes](index.md)
