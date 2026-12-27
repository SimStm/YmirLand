# Rockslide

Makes steep ground fall and pile up at its foot.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Rockslide` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Choose **Kind**: **Scree slopes** keeps the crests sharp and **Rest at the angle** settles every slope.
4. **What you see:** slopes of loose stones below the cliffs.

## How to use

![Rockslide: before on the left, after on the right](/images/nodes/talusYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 50 | 0–100 | How much material falls. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Kind** | Smooth (new node: Rest at the angle) | Smooth, Scree slopes, Rest at the angle | **Smooth** softens every slope. **Scree slopes** piles stones below cliffs. **Rest at the angle** settles all ground at the angle of repose. |
| **Angle of repose** | 45 | 0–100 | How steep a pile can be, from 0 to 100. Only for the last two kinds. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md#rivers)
- [All nodes](index.md)
