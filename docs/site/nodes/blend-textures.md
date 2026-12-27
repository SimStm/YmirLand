# Blend textures

Mixes two colours with a mask or in equal parts.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Blend textures` and press **Enter**.
2. Connect the first colour to **A** and the second colour to **B**.
3. Connect a mask, or move **Strength** without one.
4. **What you see:** the colour of **B** where the mask is white, and **A** in the rest.

## How to use

![Blend textures: before on the left, after on the right](/images/nodes/blendYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (colour) | The first colour. |
| **B** (colour) | The second colour. |
| **Mask** | Optional: where **B** appears. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 100 | 0–100 | Share of **B**. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Colour](../terrain/colour.md)
- [All nodes](index.md)
