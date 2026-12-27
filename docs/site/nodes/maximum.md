# Maximum

Joins two terrains and keeps the higher ground at each point.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Maximum` and press **Enter**.
2. Connect the terrain to change to **A** and the terrain to join to **B**.
3. Leave **Strength** at 100 for a full join.
4. **What you see:** both shapes in one terrain, without one sinking the other.

## How to use

![Maximum: before on the left, after on the right](/images/nodes/maximum.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **B** (height) | The terrain to join. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 100 | 0–100 | 0 is only **A**. 100 is the higher of the two. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [All nodes](index.md)
