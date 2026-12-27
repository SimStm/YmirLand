# Water depth mask

Gives the depth of the water of a flood as a mask.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Water depth mask` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Use the same settings as the **Flood** node beside it.
4. **What you see:** white where the water is deep. It reaches full white at 12% of the height of the terrain.

## How to use

![Water depth mask: before on the left, after on the right](/images/nodes/depthYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |
| **Mask** | Optional: where the rain falls. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 40 | 0–100 | The same strength as the flood it belongs to. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Rain** | 50 | 0–100 | Water that falls at each step. |
| **Evaporation (%)** | 4 | 0–100 | Water that is lost at each step. High values leave the mud earlier. |
| **Save pass** | – | – | **Save pass** keeps the result so far, so you can change the settings and **Continue** from there. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md#rain)
- [All nodes](index.md)
