# Ramp

A simple slope, cone or dome. Use it to tilt a terrain or to build a shape by hand.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Ramp` and press **Enter**.
2. Choose **Shape**. For a slope, set **Rises towards**.
3. **What you see:** a smooth surface. Join it to a terrain with **Combine heights** to tilt it.

## How to use

![Ramp](/images/nodes/gradientYL.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Height** | 60 | 0–100 | Height of the shape, as a share of **Peak elevation**. |
| **Shape** | Slope | Slope, Cone, Dome | A slope to one side, a pointed cone or a round dome. |
| **Rises towards** | 90 | 0–360° | Direction in which a slope rises: 90 is east. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [All nodes](index.md)
