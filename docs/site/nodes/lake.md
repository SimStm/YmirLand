# Lake

Fills the terrain with water up to one level.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Lake` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Move **Strength** to set the water level.
4. **What you see:** flat water in every place below that level. Colour it with **Satellite colour** or **Water depth**.

## How to use

![Lake: before on the left, after on the right](/images/nodes/waterYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 30 | 0–100 | Water level, from the lowest to the highest point. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Realistic landscapes](../terrain/landscapes.md)
- [Canyons and gorges](../tutorials/canyon.md)
- [All nodes](index.md)
