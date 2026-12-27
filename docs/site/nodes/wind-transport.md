# Wind transport

Makes loose material slide from west to east, as a steady wind does. For real dunes, use **Wind-blown sand**.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Wind transport` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Raise **Strength** a little at a time.
4. **What you see:** west sides that wear away and east sides that receive the material.

## How to use

![Wind transport: before on the left, after on the right](/images/nodes/sandYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 25 | 0–100 | How long the wind blows. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Sand, wandering rivers and plants](../terrain/sand-rivers-plants.md)
- [All nodes](index.md)
