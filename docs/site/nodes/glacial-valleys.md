# Glacial valleys

Carves the terrain as ice does: wide valleys with a round floor.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Glacial valleys` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Choose **Kind**, then raise **Strength** and **Amount of ice**.
4. **What you see:** u-shaped valleys, or ground rounded by a wide sheet of ice.

## How to use

![Glacial valleys: before on the left, after on the right](/images/nodes/iceCutYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 60 | 0–100 | How deep the ice cuts. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Kind** | U-shaped valleys (new node: Wide ice sheet) | U-shaped valleys, Wide ice sheet | **U-shaped valleys** follows the valleys. **Wide ice sheet** covers and rounds everything. |
| **Snow line** | 15 | 0–100 | Height where ice forms. Only for **U-shaped valleys**. |
| **Amount of ice** | 50 | 0–100 | Thickness of the ice. |
| **Stiff ice** | 25 | 0–100 | Stiff ice stays thick where it is. Soft ice spreads. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Mountain terrain](../tutorials/mountains.md)
- [Erosion, rivers, snow and ice](../terrain/erosion.md#rivers)
- [All nodes](index.md)
