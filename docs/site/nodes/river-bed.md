# River bed

Digs a bed where most of the rain water passes.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `River bed` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Lower **Threshold** to reach smaller streams.
4. **What you see:** shallow beds along the main flows.

## How to use

![River bed: before on the left, after on the right](/images/nodes/streamYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where the rain falls. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 70 | 0–100 | Depth of the bed. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Rain** | 50 | 0–100 | Water that falls at each step. |
| **Evaporation (%)** | 4 | 0–100 | Water that is lost at each step. High values leave the mud earlier. |
| **Threshold** | 20 | 0–100 | How much water a place needs to become a bed. |
| **Save pass** | – | – | **Save pass** keeps the result so far, so you can change the settings and **Continue** from there. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [All nodes](index.md)
