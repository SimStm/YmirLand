# Ice floes

Gives the floating ice of **Glacier and sea** as a mask.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Ice floes` and press **Enter**.
2. Connect the terrain before the glacier, the same one to **A**.
3. Click **Copy settings to polar outputs** in the glacier, so both match.
4. **What you see:** white plates on the sea.

## How to use

![Ice floes: before on the left, after on the right](/images/nodes/floesYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain before the glacier, the same one. |
| **Mask** | Optional: the same mask as the glacier. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 65 | 0–100 | The same strength as the glacier it belongs to. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Sea level (%)** | 30 | 0–100 | Height of the sea, from the lowest to the highest point. |
| **Snowline (%)** | 45 | 0–100 | Height where ice forms. Lower it for more ice. |
| **Sea ice** | 38 | 0–100 | How much of the sea freezes on its own. |
| **Floe size** | 45 | 0–100 | Size of the floating plates. |
| **Drift** | 50 | 0–100 | How far the plates travel. |
| **Current (°)** | 0 | 0–360° | Direction the plates move: 0 is east and 90 is south. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md#polar)
- [All nodes](index.md)
