# Snowfield

Covers the terrain with snow that slides, melts and drifts with the wind.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Snowfield` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Move **Snow line** to the height where snow starts, then raise **Amount of snow**.
4. **What you see:** smooth snow on the heights and bare rock on the steepest faces.

## How to use

![Snowfield: before on the left, after on the right](/images/nodes/snowfieldYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Amount of snow** | 50 | 0–100 | Depth of the snow. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Snow line** | 35 | 0–100 | Height where snow starts, from the lowest to the highest point. |
| **Softness** | 25 | 0–100 | Height of the passage from bare ground to full snow. |
| **Angle of repose** | 45 | 0–100 | How steep a slope can be and still hold snow, from 0 to 100. |
| **Avalanches** | 50 | 0–100 | How far the snow slides off steep ground. |
| **Melting** | 20 | 0–100 | How much melts, more on the low ground and on the side that faces the sun. |
| **Sun from** | 180 | 0–360° | Direction of the sun: 180 is south. |
| **Wind** | 25 | 0–100 | How much snow piles up on the sheltered side. |
| **Wind from** | 270 | 0–360° | Direction the wind comes from: 270 is a west wind. |
| **Bury detail** | 0 (new node: 50) | 0–100 | Lets deep snow hide the rocks and gullies below. |
| **Deep snow** | 0 | 0–100 | Up to three times more snow. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Maps of this simulation

Click a map in Properties to add it as a mask. It uses the same run, so nothing is computed twice.

- **Snow**
- **Avalanches**

## Related

- [Mountain terrain](../tutorials/mountains.md)
- [Erosion, rivers, snow and ice](../terrain/erosion.md#rivers)
- [All nodes](index.md)
