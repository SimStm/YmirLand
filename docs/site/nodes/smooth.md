# Smooth

Blurs the relief and removes small detail.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Smooth` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Raise **Strength** until the detail you do not want is gone.
4. **What you see:** rounded hills. Use a mask to smooth only the valleys.

## How to use

![Smooth: before on the left, after on the right](/images/nodes/smoothYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 30 | 0–100 | Size of the detail that is removed. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md)
- [All nodes](index.md)
