# Exposed rock

Shows bare rock on steep ground, over a ready palette.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Exposed rock` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Raise **Strength** until the cliffs turn to rock.
4. **What you see:** brown rock on the slopes and the palette on flat ground.

## How to use

![Exposed rock: before on the left, after on the right](/images/nodes/slopeRock.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 30 | 0–100 | Strength of the rock colour. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Colour](../terrain/colour.md)
- [All nodes](index.md)
