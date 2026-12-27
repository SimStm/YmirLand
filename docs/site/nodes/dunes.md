# Dunes

Rows of regular dunes that cover the whole terrain.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Dunes` and press **Enter**.
2. Lower **Peak elevation** in the **Terrain** tab: dunes are low, about 5 to 10% of the distance between two crests.
3. **What you see:** long parallel crests with gentle bends.

## How to use

![Dunes](/images/nodes/dunes.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 48 | 0–100 | How close the dunes are to each other. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Sand, wandering rivers and plants](../terrain/sand-rivers-plants.md)
- [All nodes](index.md)
