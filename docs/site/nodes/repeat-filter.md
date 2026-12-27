# Repeat filter

Runs the **Thermal** filter several times in one node.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Repeat filter` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Move **Strength** to choose the number of passes, up to 20.
4. **What you see:** soft slopes, without a chain of equal nodes.

## How to use

![Repeat filter: before on the left, after on the right](/images/nodes/repeatYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 3 | 0–100 | Number of passes. 100 is 20 passes. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md)
- [All nodes](index.md)
