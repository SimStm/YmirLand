# Alluvial material

Colours a terrain with wet channels and pale deposits, from the maps of an erosion.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Alluvial material` and press **Enter**.
2. Connect the terrain to read to **A** and the flow map to **B**.
3. Connect an **Erosion maps** node set to flow and another set to deposits.
4. **What you see:** dark channels, sandy fans and rock on the slopes.

## How to use

![Alluvial material: before on the left, after on the right](/images/nodes/mineralYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |
| **B** (mask) | The flow map. |
| **Mask** | Optional: the map of deposits. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 85 | 0–100 | Strength of the channels and deposits. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Display and light](../view/display.md)
- [All nodes](index.md)
