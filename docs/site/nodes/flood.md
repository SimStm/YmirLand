# Flood

Rains on the terrain and gives the surface of the water that gathers.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Flood` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Raise **Rain** and **Steps** for more water.
4. **What you see:** water in the valleys and hollows, at its own level in each.

## How to use

![Flood: before on the left, after on the right](/images/nodes/floodYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where the rain falls. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 40 | 0–100 | How much of the rain counts. 0 is no water. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Rain** | 50 | 0–100 | Water that falls at each step. |
| **Evaporation (%)** | 4 | 0–100 | Water that is lost at each step. High values leave the mud earlier. |
| **Save pass** | – | – | **Save pass** keeps the result so far, so you can change the settings and **Continue** from there. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md#rain)
- [All nodes](index.md)
