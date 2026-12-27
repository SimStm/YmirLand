# Combine heights

Joins two heights with one of nine modes, as the layers of an image editor.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Combine heights` and press **Enter**.
2. Connect the first height to **A** and the second height to **B**.
3. Choose **Mode**. **Highest** joins two landforms and **Add** puts detail on a terrain.
4. **What you see:** the two terrains as one. Lower **Opacity** to bring the first one back.

## How to use

![Combine heights: before on the left, after on the right](/images/nodes/mergeYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The first height. |
| **B** (height) | The second height. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Opacity** | 100 | 0–100 | How much of the join is used. 0 leaves **A** as it was. |
| **Mode** | Blend | Blend, Add, Subtract, Multiply, Screen, Highest, Lowest, Difference, Overlay | How the two heights join. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [All nodes](index.md)
