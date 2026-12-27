# Levels

Changes the range and the curve of the heights, as Levels in an image editor.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Levels` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Move **Gamma**: above 100 the low ground rises, below 100 it gets flatter.
4. **What you see:** wider valleys or fuller mountains, with the same outline.

## How to use

![Levels: before on the left, after on the right](/images/nodes/levelsYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Opacity** | 100 | 0–100 | How much of the change is used. 0 leaves the terrain as it was. |
| **Use the full range** | off | on, off | Uses the lowest and the highest point of the terrain as the input. |
| **Input low** | 0 | 0–100 | Heights below this become the lowest. Hidden with **Use the full range**. |
| **Input high** | 100 | 0–100 | Heights above this become the highest. Hidden with **Use the full range**. |
| **Gamma** | 100 | 10–400 | Curve between low and high. 100 is a straight line. |
| **Output low** | 0 | 0–100 | The lowest height of the result. |
| **Output high** | 100 | 0–100 | The highest height of the result. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [All nodes](index.md)
