# Glacial valley

A quick glacier that wears the high valleys. For U-shaped valleys across the terrain, use **Glacial valleys**.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Glacial valley` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Lower **Snowline (%)** so more ice forms.
4. **What you see:** high valleys that are a little wider and smoother.

## How to use

![Glacial valley: before on the left, after on the right](/images/nodes/iceYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where ice forms. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 65 | 0–100 | How much the ice wears the ground. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Snowline (%)** | 55 | 0–100 | Height where ice forms. Lower it for more ice. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [All nodes](index.md)
