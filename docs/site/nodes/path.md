# Path

Draws a smooth curve as a mask, for a road or a river.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Path` and press **Enter**.
2. Draw the points on the 2D image and set **Threshold** for the width.
3. **What you see:** a white curve that passes through the points. Connect it to the mask of **Road**.

## How to use

![Path](/images/nodes/pathYL.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **mask**. Connect it to the **Mask** input of any node.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 20 | 0–100 | Width of the path. |
| **Draw on the image** | – | – | Drawn with the mouse on the 2D image. **Clear path** removes it. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Roads and sculpting by hand](../terrain/roads-sculpt.md)
- [All nodes](index.md)
