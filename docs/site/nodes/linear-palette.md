# Linear palette

A palette with your own colours, from the valleys to the summits.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Linear palette` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Click a colour to change it, or start from one of the four palettes.
4. **What you see:** your colours spread by height, with smooth passages.

## How to use

![Linear palette: before on the left, after on the right](/images/nodes/swatchYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 50 | 0–100 | Position of the colours. At 50 they are evenly spaced by height. |
| **Add colour** | 4 | 2–12 | From the valleys to the summits. **Add colour** and **Reverse order** change the list. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Colour](../terrain/colour.md#colors)
- [All nodes](index.md)
