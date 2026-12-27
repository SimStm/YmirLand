# Mask file

Opens a black-and-white picture as a mask.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Mask file` and press **Enter**.
2. Click **Open image** and choose a PNG or JPEG.
3. **What you see:** the picture over the terrain: white acts, black does not.

## How to use

![Mask file](/images/nodes/maskFile.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **mask**. Connect it to the **Mask** input of any node.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Open image** | – | PNG, JPEG | The file. It is saved inside the project. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md#branches)
- [All nodes](index.md)
