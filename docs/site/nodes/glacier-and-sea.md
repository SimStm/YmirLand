# Glacier and sea

Builds a coast with a glacier that reaches the sea and breaks into floating ice.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Glacier and sea` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Set **Sea level (%)**, then lower **Snowline (%)** for more ice.
4. **What you see:** ice on the land, a flat sea and plates of ice on it.

## How to use

![Glacier and sea: before on the left, after on the right](/images/nodes/glacierYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where new ice forms. Pieces can float outside it. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 65 | 0–100 | How much ice forms on the land. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Sea level (%)** | 30 | 0–100 | Height of the sea, from the lowest to the highest point. |
| **Snowline (%)** | 45 | 0–100 | Height where ice forms. Lower it for more ice. |
| **Sea ice** | 38 | 0–100 | How much of the sea freezes on its own. |
| **Floe size** | 45 | 0–100 | Size of the floating plates. |
| **Drift** | 50 | 0–100 | How far the plates travel. |
| **Current (°)** | 0 | 0–360° | Direction the plates move: 0 is east and 90 is south. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md#polar)
- [All nodes](index.md)
