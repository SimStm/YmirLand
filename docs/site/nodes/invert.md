# Invert

Turns the terrain upside down: summits become basins.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Invert` and press **Enter**.
2. Connect the terrain to change to **A**.
3. There is nothing to set. Use **Mask** to invert only a part.
4. **What you see:** valleys where the mountains were, within the same range of heights.

## How to use

![Invert: before on the left, after on the right](/images/nodes/invert.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

This node has nothing to set.

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md)
- [All nodes](index.md)
