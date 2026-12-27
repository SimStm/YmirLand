# Shoreline

Selects a thin line along the coast of a lake or a sea.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Shoreline` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Set **Threshold** to the same value as the water level.
4. **What you see:** a white line that follows the shore, for a beach or foam.

## How to use

![Shoreline: before on the left, after on the right](/images/nodes/shoreYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 30 | 0–100 | Height of the shore, from the lowest to the highest point. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Realistic landscapes](../terrain/landscapes.md)
- [All nodes](index.md)
