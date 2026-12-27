# Volcano

A volcano with a crater on top and gullies down its sides.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Volcano` and press **Enter**.
2. Choose **Kind**, then move **Strength**.
3. **What you see:** a cone that gets steeper towards the summit.

## How to use

![Volcano](/images/nodes/volcano.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 34 | 0–100 | Size of the crater at the top. |
| **Kind** | Classic (new node: Natural (ridges and valleys)) | Classic, Natural (ridges and valleys) | **Natural** has gullies and connected valleys. **Classic** is a simpler shape, always used in a world grid. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Realistic landscapes](../terrain/landscapes.md)
- [All nodes](index.md)
