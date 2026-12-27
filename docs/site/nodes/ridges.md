# Ridges

Long mountain chains to start a terrain from.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Ridges` and press **Enter**.
2. Move **Seed offset** until you like where the crests run.
3. **What you see:** crests that bend and split, with valleys between them.

## How to use

![Ridges](/images/nodes/ridges.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Seed offset** | 0 | 0–100 | Another arrangement of the same kind of ridges. It is added to the **Seed** of the terrain. |
| **Kind** | Classic (new node: Natural (ridges and valleys)) | Classic, Natural (ridges and valleys) | **Natural** has ridges and connected valleys. **Classic** is a simpler shape, always used in a world grid. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Forest, cliffs and waterfalls](../tutorials/forest.md)
- [How nodes work](../terrain/nodes.md)
- [All nodes](index.md)
