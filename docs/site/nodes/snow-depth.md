# Snow depth

Gives the depth of the snow of the simple **Snow** node as a mask.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Snow depth` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Set **Strength** to the same value as the **Snow** node.
4. **What you see:** lighter where the snow is deeper. For **Snowfield**, use its own **Snow** map.

## How to use

![Snow depth: before on the left, after on the right](/images/nodes/snowDepthYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 55 | 0–100 | Height where snow starts, the same as in **Snow**. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [All nodes](index.md)
