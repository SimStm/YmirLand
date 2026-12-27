# Altitude and slope

Selects ground by altitude, by slope and by the direction it faces, all in one node.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Altitude and slope` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Set the lowest and highest altitude and the gentlest and steepest slope.
4. **What you see:** white only where every condition is met, with a natural edge.

## How to use

![Altitude and slope: before on the left, after on the right](/images/nodes/rangeYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |
| **Mask** | Optional: another mask that limits this one. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Ragged edge** | 35 | 0–100 | How irregular the edge of the selection is. |
| **Lowest altitude** | 0 | 0–100 | Leaves out ground lower than this. 0 leaves nothing out. |
| **Highest altitude** | 100 | 0–100 | Leaves out ground higher than this. 100 leaves nothing out. |
| **Gentlest slope** | 0 | 0–100 | Leaves out ground flatter than this. Raise it to keep only slopes. |
| **Steepest slope** | 100 | 0–100 | Leaves out ground steeper than this. Lower it to keep only flat places. |
| **Softness** | 12 | 0–100 | Width of the passage at the edge. |
| **Slope direction** | 0 | 0–360° | Direction the slope looks at: 0 is north and 90 is east. |
| **Spread** | 180 | 1–180° | Angle accepted on each side of that direction. 180 accepts every direction. |
| **Patch size** | 50 | 0–100 | Size of the irregular patches at the edge. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Colour](../terrain/colour.md#surface)
- [All nodes](index.md)
