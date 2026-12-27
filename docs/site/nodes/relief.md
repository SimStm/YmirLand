# Relief

Makes the whole relief taller or lower.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Relief` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Move **Strength**: 50 keeps the height, 25 halves it and 100 doubles it.
4. **What you see:** the same shapes with more or less height.

## How to use

![Relief: before on the left, after on the right](/images/nodes/scaleYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 65 | 0–100 | Height of the relief. 50 leaves it as it was. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md)
- [All nodes](index.md)
