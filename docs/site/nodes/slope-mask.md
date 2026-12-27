# Slope mask

Selects steep ground.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Slope mask` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Raise **Threshold** to keep only the steepest places.
4. **What you see:** white on the cliffs and black on flat ground.

## How to use

![Slope mask: before on the left, after on the right](/images/nodes/slopeYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 35 | 0–100 | How steep the ground must be. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Colour](../terrain/colour.md)
- [All nodes](index.md)
