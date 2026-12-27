# Drainage

Shows where water gathers as it runs down.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Drainage` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Start at 0 for the main channels, then raise **Threshold** to include the slopes that feed them.
4. **What you see:** white lines along the streams.

## How to use

![Drainage: before on the left, after on the right](/images/nodes/flowYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 40 | 0–100 | Low values show only the main channels. High values spread the white over the slopes. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Colour](../terrain/colour.md)
- [All nodes](index.md)
