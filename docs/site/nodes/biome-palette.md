# Biome palette

Three ready palettes: coast, desert and ice.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Biome palette` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Set **Strength** below 34 for coast, up to 66 for desert, and above that for ice.
4. **What you see:** the whole terrain in the colours of that place.

## How to use

![Biome palette: before on the left, after on the right](/images/nodes/lutYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 45 | 0–100 | Chooses the palette: coast, desert or ice. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Colour](../terrain/colour.md)
- [All nodes](index.md)
