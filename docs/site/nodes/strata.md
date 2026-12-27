# Strata

Draws stripes by height, as the layers of a rock wall.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Strata` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Raise **Threshold** for more stripes.
4. **What you see:** black and white bands that go around the mountains. Use them as the mask of a rock colour.

## How to use

![Strata: before on the left, after on the right](/images/nodes/strataYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 40 | 0–100 | Number of stripes. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Rock](../terrain/rock.md)
- [All nodes](index.md)
