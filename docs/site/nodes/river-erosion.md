# River erosion

Lets rivers cut the terrain until the valleys join. It is the node that makes a landscape look real.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `River erosion` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Keep **Kind** on **Open valleys** and raise **Strength** to about 60.
4. **What you see:** valleys that meet as branches of a tree, and clean ridges between them.

## How to use

![River erosion: before on the left, after on the right](/images/nodes/erodeYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 55 | 0–100 | How strongly the rivers cut. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Kind** | Fine gullies (new node: Open valleys) | Fine gullies, Open valleys | **Open valleys** makes clean plains and wide valleys. **Fine gullies** makes many thin channels. |
| **Large valleys** | 60 | 0–100 | Width of the main valleys. |
| **Fine valleys** | 60 | 0–100 | Strength of the small valleys on the slopes. |
| **Downcutting** | 50 | 0–100 | How deep the rivers go. |
| **Deposition** | 40 | 0–100 | How much material settles on the way. |
| **Fill valleys** | 0 | 0–100 | Spreads the material into flat valley floors. |
| **Soft rock** | 40 | 0–100 | Rounds the slopes. Low values keep hard, sharp rock. |
| **Angle of repose** | 45 | 0–100 | How steep a slope can stay before it slides. It is a scale from 0 to 100, not degrees. |
| **Variant** | 0 | 0–999 | Another result with the same settings. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Maps of this simulation

Click a map in Properties to add it as a mask. It uses the same run, so nothing is computed twice.

- **Flow**
- **Wear**
- **Deposits**

## Related

- [Mountain terrain](../tutorials/mountains.md)
- [Erosion, rivers, snow and ice](../terrain/erosion.md#rivers)
- [All nodes](index.md)
