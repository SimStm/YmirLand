# Rain erosion

Cuts thin gullies where rain water would run. It is instant. For real valleys, use **River erosion**.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Rain erosion` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Raise **Strength** until the gullies show.
4. **What you see:** fine lines down the slopes, deeper where more water meets.

## How to use

![Rain erosion: before on the left, after on the right](/images/nodes/rainYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 35 | 0–100 | Depth of the gullies. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [All nodes](index.md)
