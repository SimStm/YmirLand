# Species competition

Colours the terrain with trees and grass that compete for space.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Species competition` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Move **Moisture**: high values give more trees and low values more grass.
4. **What you see:** dark green forest, light green grass and bare ground on the slopes.

## How to use

![Species competition: before on the left, after on the right](/images/nodes/ecologyYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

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
