# Altitude mask

Selects the ground above a height.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Altitude mask` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Move **Threshold** to the height where the mask starts.
4. **What you see:** white on the summits and black in the valleys.

## How to use

![Altitude mask: before on the left, after on the right](/images/nodes/altitudeYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 48 | 0–100 | Height where white starts, from the lowest to the highest point. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md#branches)
- [All nodes](index.md)
