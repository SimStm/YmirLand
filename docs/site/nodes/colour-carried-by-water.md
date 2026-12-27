# Colour carried by water

Lets water drag the colours downhill along the streams.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Colour carried by water` and press **Enter**.
2. Connect the colour to change to **A** and the terrain the water runs on to **B**.
3. Raise **Reach** for longer trails and **Streams** for more of them.
4. **What you see:** trails of colour that come down from the slopes to the valleys.

## How to use

![Colour carried by water: before on the left, after on the right](/images/nodes/carryYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (colour) | The colour to change. |
| **B** (height) | The terrain the water runs on. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 60 | 0–100 | How much of the carried colour replaces the original. |
| **Reach** | 50 | 0–100 | How far the colour travels. |
| **Streams** | 50 | 0–100 | How many streams carry colour. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Colour](../terrain/colour.md#surface)
- [All nodes](index.md)
