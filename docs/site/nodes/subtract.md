# Subtract

Digs the shape of one relief into another.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Subtract` and press **Enter**.
2. Connect the terrain to change to **A** and the relief to dig to **B**.
3. Move **Strength** to choose how deep **B** cuts.
4. **What you see:** hollows in **A** where **B** has hills.

## How to use

![Subtract: before on the left, after on the right](/images/nodes/subtract.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **B** (height) | The relief to dig. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 50 | 0–100 | Share of **B** that is taken away. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [All nodes](index.md)
