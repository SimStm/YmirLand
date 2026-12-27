# Translate

Slides the terrain to the east or to the west.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Translate` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Move **Strength**: 50 is the centre, less goes west and more goes east.
4. **What you see:** the relief in another place. The edge fills the space that is left.

## How to use

![Translate: before on the left, after on the right](/images/nodes/moveYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 55 | 0–100 | Position from west to east. At 50 nothing moves. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md)
- [All nodes](index.md)
