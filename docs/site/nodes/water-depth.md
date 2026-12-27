# Water depth

Colours the water by its depth and the land by its height.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Water depth` and press **Enter**.
2. Connect the terrain before the lake, so the bottom can be read to **A**.
3. Set **Strength** to the same value as the water level of **Lake**.
4. **What you see:** light water near the shore and dark blue in the deep.

## How to use

![Water depth: before on the left, after on the right](/images/nodes/wetYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain before the lake, so the bottom can be read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 42 | 0–100 | Water level, from the lowest to the highest point. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Realistic landscapes](../terrain/landscapes.md)
- [Colour](../terrain/colour.md)
- [All nodes](index.md)
