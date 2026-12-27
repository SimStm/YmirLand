# Sculpt

Raises or lowers the ground where you draw.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Sculpt` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Set **Strength** above 50 to raise or below 50 to lower, choose **Brush width** and draw on the 2D image.
4. **What you see:** a ridge or a trench along your line.

## How to use

![Sculpt: before on the left, after on the right](/images/nodes/brushYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 40 | 0–100 | Above 50 raises the ground, below 50 digs. At 50 nothing changes. |
| **Brush width** | 40 | 1–100 | Width of the line. |
| **Draw on the image** | – | – | Drawn with the mouse on the 2D image. **Clear path** removes it. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Roads and sculpting by hand](../terrain/roads-sculpt.md)
- [All nodes](index.md)
