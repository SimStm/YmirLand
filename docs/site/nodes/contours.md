# Contours

Draws the lines of equal height of a topographic map over a palette.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Contours` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Raise **Strength** for more lines.
4. **What you see:** dark lines around the mountains, closer together on steep ground.

## How to use

![Contours: before on the left, after on the right](/images/nodes/contourYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 36 | 0–100 | Number of lines. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Display and light](../view/display.md)
- [All nodes](index.md)
