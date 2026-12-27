# Plant colonization

A quick mask of where plants spread, by moisture and slope. For kinds of plants and gaps, use **Plant succession**.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Plant colonization` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Set **Moisture**, then raise **Steps**.
4. **What you see:** white patches on gentle ground above the sea.

## How to use

![Plant colonization: before on the left, after on the right](/images/nodes/forestYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |
| **Mask** | Optional: where plants can live. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Moisture** | 60 | 0–100 | High values help trees and low values help grass. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Sea level (%)** | 18 | 0–100 | Height of the sea, from the lowest to the highest point. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md#rain)
- [All nodes](index.md)
