# Add

Puts one relief on top of another.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Add` and press **Enter**.
2. Connect the terrain to change to **A** and the relief to add to **B**.
3. Move **Strength** to choose how much of **B** is added.
4. **What you see:** the shape of **A** with the hills of **B** on it.

## How to use

![Add: before on the left, after on the right](/images/nodes/addHeight.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **B** (height) | The relief to add. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 50 | 0–100 | Share of **B** that is added. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [All nodes](index.md)
