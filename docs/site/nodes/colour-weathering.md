# Colour weathering

Ages a colour with dirt in the hollows, worn edges and streaks.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Colour weathering` and press **Enter**.
2. Connect the colour to change to **A** and the terrain with the hollows and edges to **B**.
3. Raise **Strength**, then balance **Dirt in hollows**, **Worn edges** and **Streaks**.
4. **What you see:** a colour that shows the shape of the ground, less flat than before.

## How to use

![Colour weathering: before on the left, after on the right](/images/nodes/weatherYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (colour) | The colour to change. |
| **B** (height) | The terrain with the hollows and edges. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 60 | 0–100 | Strength of the three effects together. |
| **Dirt in hollows** | 50 | 0–100 | Dirt in the low, closed places. |
| **Worn edges** | 35 | 0–100 | Lighter colour on the exposed edges. |
| **Streaks** | 40 | 0–100 | Dark trails where water runs down. |
| **Dirt tone** | 50 | 0–100 | Dark or light dirt. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Canyons and gorges](../tutorials/canyon.md)
- [Colour](../terrain/colour.md#surface)
- [All nodes](index.md)
