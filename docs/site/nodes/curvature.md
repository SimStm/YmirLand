# Curvature

Separates hollows from ridges, to put dirt in one and light on the other.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Curvature` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Raise **Threshold** for more contrast.
4. **What you see:** white in the hollows, black on the ridges and grey on even ground.

## How to use

![Curvature: before on the left, after on the right](/images/nodes/curvatureYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 50 | 0–100 | Contrast between hollows and ridges. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Colour](../terrain/colour.md)
- [All nodes](index.md)
