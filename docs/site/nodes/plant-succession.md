# Plant succession

Grows grass, shrubs, young trees and old forest, each after the other.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Plant succession` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Raise **Plant cover** and **Steps**, then set **Tree line**.
4. **What you see:** ground a little higher under the trees, and one map for each kind of plant.

## How to use

![Plant succession: before on the left, after on the right](/images/nodes/plantsYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where plants can live. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Plant cover** | 65 | 0–100 | How much of the ground gets plants. |
| **Steps** | 12 | 1–48 | Time for the plants to grow. |
| **Tree line** | 75 | 0–100 | Height above which trees do not grow. |
| **Water line** | 0 | 0–100 | Height of the water. Nothing grows below it. |
| **Moisture** | 55 | 0–100 | Water in the ground. Dry ground keeps grass and shrubs. |
| **Clump size** | 50 | 0–100 | Size of the groups of plants. |
| **Dead zones** | 35 | 0–100 | Gaps opened by storms, fire and drought. |
| **Canopy height** | 50 | 0–100 | How much the trees raise the ground. 0 only makes the maps. |
| **Sun from** | 180 | 0–360° | Direction of the sun: 180 is south. Slopes that face it are drier. |
| **Variant** | 0 | 0–999 | Another result with the same settings. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Maps of this simulation

Click a map in Properties to add it as a mask. It uses the same run, so nothing is computed twice.

- **Old forest**
- **Young trees**
- **Shrubs**
- **Grass**
- **Dead zones**

## Related

- [Forest, cliffs and waterfalls](../tutorials/forest.md)
- [Sand, wandering rivers and plants](../terrain/sand-rivers-plants.md#dunes-rivers-plants)
- [All nodes](index.md)
