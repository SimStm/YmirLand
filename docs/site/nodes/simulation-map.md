# Simulation map

Reads one of the maps a simulation leaves behind, such as flow, snow or sand.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Simulation map` and press **Enter**.
2. Connect one of the simulations that leave maps: **River erosion**, **Snowfield**, **Rockfall**, **Wind-blown sand**, **Meandering river** or **Plant succession** to **A**.
3. Choose **Map**. The easy way to add this node is a click under **Maps of this simulation** in the simulation itself.
4. **What you see:** a mask of what the simulation did. Nothing is computed twice.

## How to use

![Simulation map: before on the left, after on the right](/images/nodes/tapYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | One of the simulations that leave maps: **River erosion**, **Snowfield**, **Rockfall**, **Wind-blown sand**, **Meandering river** or **Plant succession**. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Contrast** | 50 | 0–100 | High values make the faint parts brighter. 50 leaves the map as it was. |
| **Map** | Flow | Flow, Wear, Deposits, Snow, Avalanches, Stones, Gravel, Paths, Scars, Sand, Calm air, Dune crests, River water, Old beds, Oxbow lakes, Flood plain, Sand bars, Old forest, Young trees, Shrubs, Grass, Dead zones | Which map to read. The list depends on the simulation. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Sand, wandering rivers and plants](../terrain/sand-rivers-plants.md)
- [Erosion, rivers, snow and ice](../terrain/erosion.md#rivers)
- [All nodes](index.md)
