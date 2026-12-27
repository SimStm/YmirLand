# Texture layer

Puts one colour over another and chooses where by altitude and slope.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Texture layer` and press **Enter**.
2. Connect the colour below to **A** and the colour on top to **B**.
3. Connect the terrain to **C** and raise **Gentlest slope** until the second colour stays only on steep ground.
4. **What you see:** grass below and rock on the cliffs, with a natural edge.

## How to use

![Texture layer: before on the left, after on the right](/images/nodes/layerYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (colour) | The colour below. |
| **B** (colour) | The colour on top. |
| **Mask** | Optional: where the top colour appears. |
| **C** (height) | Optional: the terrain, to choose the place by altitude and slope. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Opacity** | 100 | 0–100 | How strong the top colour is. |
| **Blend** | Normal | Normal, Multiply, Screen, Overlay, Soft light, Lighten, Darken, Colour only | How the two colours join, as the layers of an image editor. **Colour only** keeps the light and dark of the colour below. |
| **Lowest altitude** | 0 | 0–100 | Leaves out ground lower than this. 0 leaves nothing out. |
| **Highest altitude** | 100 | 0–100 | Leaves out ground higher than this. 100 leaves nothing out. |
| **Gentlest slope** | 0 | 0–100 | Leaves out ground flatter than this. Raise it to keep only slopes. |
| **Steepest slope** | 100 | 0–100 | Leaves out ground steeper than this. Lower it to keep only flat places. |
| **Softness** | 12 | 0–100 | Width of the passage at the edge. |
| **Ragged edge** | 35 | 0–100 | How irregular the edge is. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Canyons and gorges](../tutorials/canyon.md)
- [Colour](../terrain/colour.md#surface)
- [All nodes](index.md)
