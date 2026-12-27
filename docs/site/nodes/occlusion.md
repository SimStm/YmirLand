# Occlusion

Darkens the hollows, where less light from the sky arrives.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Occlusion` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Move **Threshold** to choose the size of the hollows.
4. **What you see:** white on open ground and dark in narrow places.

## How to use

![Occlusion: before on the left, after on the right](/images/nodes/aoYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 40 | 0–100 | Size of the hollows that get dark. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Colour](../terrain/colour.md)
- [All nodes](index.md)
