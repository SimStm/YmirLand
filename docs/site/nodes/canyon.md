# Canyon

A river gorge cut through high ground.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Canyon` and press **Enter**.
2. Move **Strength** to change the width of the gorge.
3. **What you see:** a plateau with a winding canyon and side valleys.

## How to use

![Canyon](/images/nodes/canyon.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 35 | 0–100 | Width of the gorge. |
| **Kind** | Classic (new node: Natural (ridges and valleys)) | Classic, Natural (ridges and valleys) | **Natural** has side valleys. **Classic** is a simpler shape, always used in a world grid. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Canyons and gorges](../tutorials/canyon.md)
- [All nodes](index.md)
