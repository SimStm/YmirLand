# Noise

Irregular hills with no direction. It is the usual start of a natural landscape, before erosion.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Noise` and press **Enter**.
2. Set **Roughness** in the **Terrain** tab, then move **Strength**.
3. **What you see:** rough ground everywhere. Add **River erosion** next, so it gets valleys.

## How to use

![Noise](/images/nodes/noise.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 40 | 0–100 | Size of the hills. High values make more and smaller ones. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Realistic landscapes](../terrain/landscapes.md)
- [Mountain terrain](../tutorials/mountains.md)
- [All nodes](index.md)
