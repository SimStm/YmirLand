# Rockfall

Breaks stones off the steep faces and lets them roll until they stop.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Rockfall` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Raise **Amount of debris**, then set **Stone size** and **Number of stones**.
4. **What you see:** single stones and piles of gravel below the cliffs.

## How to use

![Rockfall: before on the left, after on the right](/images/nodes/rockfallYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Amount of debris** | 60 | 0–100 | How much rock breaks off. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Angle of repose** | 45 | 0–100 | Faces steeper than this break. Lower it for more broken places. From 0 to 100. |
| **Number of stones** | 50 | 0–100 | Number of stones, up to 120,000. |
| **Stone size** | 45 | 0–100 | Size of the largest stones. One smaller than a sample counts as gravel. |
| **Gravel** | 50 | 0–100 | How much small material piles up. |
| **Bounce** | 40 | 0–100 | Sends the stones further and to the sides. |
| **Variant** | 0 | 0–999 | Another result with the same settings. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Maps of this simulation

Click a map in Properties to add it as a mask. It uses the same run, so nothing is computed twice.

- **Stones**
- **Gravel**
- **Paths**
- **Scars**

## Related

- [Rock](../terrain/rock.md#rockfall)
- [All nodes](index.md)
