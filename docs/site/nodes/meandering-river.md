# Meandering river

Finds the longest river of the terrain and lets its bends grow, move and break off.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Meandering river` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Set **River width**, then raise **Time to move**.
4. **What you see:** a winding river on a flat plain, with old beds beside it.

## How to use

![Meandering river: before on the left, after on the right](/images/nodes/meanderYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where the banks can give way. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Time to move** | 50 | 0–100 | How long the river moves. High values make wider bends and more old beds. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Number of rivers** | 1 | 1–4 | How many rivers to move, starting with the longest. |
| **River width** | 40 | 0–100 | Width of the river, which also sets the size of its bends. |
| **Depth** | 50 | 0–100 | Depth of the river bed. |
| **Firm hillsides** | 40 | 0–100 | Keeps the river inside its valley. |
| **Variant** | 0 | 0–999 | Another result with the same settings. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Maps of this simulation

Click a map in Properties to add it as a mask. It uses the same run, so nothing is computed twice.

- **River water**
- **Old beds**
- **Oxbow lakes**
- **Flood plain**
- **Sand bars**

## Related

- [A river across a valley](../tutorials/river.md)
- [Sand, wandering rivers and plants](../terrain/sand-rivers-plants.md#dunes-rivers-plants)
- [All nodes](index.md)
