# Road

Levels the ground along a path, to make a road bed.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Road` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Draw the path on the 2D image, or connect a **Path** node to **Mask**.
4. **What you see:** an even slope along the path, blended with the ground at its sides.

## How to use

![Road: before on the left, after on the right](/images/nodes/roadYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: a path from another node. It replaces the one drawn here. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 50 | 0–100 | Width of the road, when you draw the path on this node. |
| **Draw on the image** | – | – | Drawn with the mouse on the 2D image. **Clear path** removes it. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Roads and sculpting by hand](../terrain/roads-sculpt.md)
- [All nodes](index.md)
