# Filter stack

Runs several simple filters in one node, in order.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Filter stack` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Choose a filter in **Add filter**, set its strength and move it up or down in the list.
4. **What you see:** the result of the whole list. Raise **Iterations** to run the list again.

## How to use

![Filter stack: before on the left, after on the right](/images/nodes/stackYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 100 | 0–100 | How much of the result replaces the original terrain. |
| **Iterations** | 1 | 0–12 | How many times the whole list runs. |
| **Add filter** | 2 | 0–12 | Up to 12 filters: Thermal, Terraces, Smooth, Warp, Relief, Rotate, Invert and Mirror. The box turns each one off. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Organise a graph](../projects/organise.md)
- [All nodes](index.md)
