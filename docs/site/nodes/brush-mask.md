# Brush mask

Paints a mask by hand with straight strokes.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Brush mask` and press **Enter**.
2. Set **Threshold** for the width of the brush and draw on the 2D image.
3. **What you see:** a white stroke where you drew. **Clear path** starts again.

## How to use

![Brush mask](/images/nodes/maskPaint.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **mask**. Connect it to the **Mask** input of any node.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 25 | 0–100 | Width of the brush. |
| **Draw on the image** | – | – | Drawn with the mouse on the 2D image. **Clear path** removes it. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Roads and sculpting by hand](../terrain/roads-sculpt.md)
- [All nodes](index.md)
