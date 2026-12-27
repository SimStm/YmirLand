# Rotate

Turns the terrain around its centre.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Rotate` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Move **Strength**: 25 is a quarter turn and 50 is half a turn.
4. **What you see:** the same relief facing another way. Corners that come out empty get the lowest height.

## How to use

![Rotate: before on the left, after on the right](/images/nodes/rotateYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 25 | 0–100 | Share of a full turn. 100 is 360°. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md)
- [All nodes](index.md)
