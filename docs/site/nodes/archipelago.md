# Archipelago

Several islands separated by low ground, ready for the sea.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Archipelago` and press **Enter**.
2. Raise **Strength** for smaller islands and more sea.
3. **What you see:** mountains that stand apart. Add **Lake** or **Glacier and sea** to fill the space between them.

## How to use

![Archipelago](/images/nodes/islands.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 35 | 0–100 | How little land there is. High values leave small islands far apart. |
| **Kind** | Classic (new node: Natural (ridges and valleys)) | Classic, Natural (ridges and valleys) | **Natural** has ridges and connected valleys. **Classic** is a simpler shape, always used in a world grid. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [Realistic landscapes](../terrain/landscapes.md)
- [All nodes](index.md)
