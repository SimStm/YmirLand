# Deposits

Shows where loose material would stop if the slopes slid.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Deposits` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Raise **Threshold** for a longer slide.
4. **What you see:** white at the foot of steep places.

## How to use

![Deposits: before on the left, after on the right](/images/nodes/debrisYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 35 | 0–100 | How long the slopes slide. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [All nodes](index.md)
