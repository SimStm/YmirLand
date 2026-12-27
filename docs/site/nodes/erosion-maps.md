# Erosion maps

Gives the maps of **Hydraulic erosion**: mud in the water, flow, wear or deposits.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Erosion maps` and press **Enter**.
2. Connect the terrain before the erosion, the same one to **A**.
3. Choose the map, then click **Sync erosion and maps** to use the settings of the erosion beside it.
4. **What you see:** a mask of where the water ran, dug or left material.

## How to use

![Erosion maps: before on the left, after on the right](/images/nodes/sedimentYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain before the erosion, the same one. |
| **Mask** | Optional: where the rain falls, the same mask as the erosion. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 55 | 0–100 | The same strength as the erosion it belongs to. |
| **Erosion maps** | Suspended sediment | Suspended sediment, Cumulative flow, Wear, Deposits | Mud in the water, flow, worn ground or deposits. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Broad-scale erosion** | 0 | 0–100 | Adds wide, soft erosion to the fine one. |
| **Rain** | 50 | 0–100 | Water that falls at each step. |
| **Evaporation (%)** | 4 | 0–100 | Water that is lost at each step. High values leave the mud earlier. |
| **Save pass** | – | – | **Save pass** keeps the result so far, so you can change the settings and **Continue** from there. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md#rain)
- [All nodes](index.md)
