# Transplant relief

Copies a round piece of one terrain onto another and blends the edge.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Transplant relief` and press **Enter**.
2. Connect the terrain that receives the piece to **A** and the terrain the piece comes from to **B**.
3. Set **Source X** and **Source Y** on the piece you want, then **Destination X** and **Destination Y** on the place for it.
4. **What you see:** the mountain of **B** standing on the terrain of **A**.

## How to use

![Transplant relief: before on the left, after on the right](/images/nodes/transferYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain that receives the piece. |
| **B** (height) | The terrain the piece comes from. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 100 | 0–100 | How much of the copied relief is added. |
| **Source X** | 50 | 0–100 | Centre of the piece in **B**, from west to east. |
| **Source Y** | 50 | 0–100 | Centre of the piece in **B**, from north to south. |
| **Destination X** | 68 | 0–100 | Centre of the place in **A**, from west to east. |
| **Destination Y** | 50 | 0–100 | Centre of the place in **A**, from north to south. |
| **Radius** | 24 | 1–100 | Size of the piece, as a share of the width. |
| **Edge feather** | 45 | 0–100 | Width of the blend at the edge. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Colour](../terrain/colour.md#colors)
- [All nodes](index.md)
