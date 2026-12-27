# Hydraulic erosion

Follows rain, moving water and mud, one step at a time. It gives fine detail, and you can stop and go on.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Hydraulic erosion` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Set 24 **Steps**, then compare **Rain** at 30 and at 80.
4. **What you see:** small channels and mud that settles in the low places.

## How to use

![Hydraulic erosion: before on the left, after on the right](/images/nodes/hydroYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where the rain falls. The water can then run outside it. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 55 | 0–100 | How much ground the water can carry. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Broad-scale erosion** | 0 | 0–100 | Adds wide, soft erosion to the fine one. |
| **Rain** | 50 | 0–100 | Water that falls at each step. |
| **Evaporation (%)** | 4 | 0–100 | Water that is lost at each step. High values leave the mud earlier. |
| **Save pass** | – | – | **Save pass** keeps the result so far, so you can change the settings and **Continue** from there. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md#rain)
- [All nodes](index.md)
