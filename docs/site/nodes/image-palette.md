# Image palette

Takes the colours of a picture and spreads them by height.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Image palette` and press **Enter**.
2. Connect the terrain to read to **A** and the picture with the colours to **B**.
3. Connect a **Texture** with the colours you like to **B**.
4. **What you see:** the dark colours of the picture in the valleys and the light ones on the summits.

## How to use

![Image palette: before on the left, after on the right](/images/nodes/paletteYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |
| **B** (colour) | The picture with the colours. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 50 | 0–100 | Low values bring the light colours down. High values keep them on the summits. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Colour](../terrain/colour.md)
- [All nodes](index.md)
