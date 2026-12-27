# Thermal

Loosens steep ground so it slides a little and rests lower. It is quick and good for softening a rough start.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Thermal` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Raise **Erosion** in small steps, from 4 up.
4. **What you see:** sharp peaks and creases become softer.

## How to use

![Thermal: before on the left, after on the right](/images/nodes/thermal.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Erosion** | 4 | 0–30 | How many times the ground slides. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md#first)
- [All nodes](index.md)
