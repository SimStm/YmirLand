# Surface

Joins a height and a colour. It is normally the last node, and the one you export.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Surface` and press **Enter**.
2. Connect the terrain to **A** and the colour to **B**.
3. Connect the terrain to **A** and the colour to **B**, then use it as the final output.
4. **What you see:** the terrain with its colour, in the views and in the export.

## How to use

![Surface: before on the left, after on the right](/images/nodes/surfaceYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain. |
| **B** (colour) | The colour. |
| **Mask** | Optional: where the colour and the displacement act. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 100 | 0–100 | How much of the colour is used. |
| **Offset (% of width)** | 0 | 0–25 | Moves the top sideways to make a cliff that leans over. 0 turns it off. |
| **Direction (°)** | 90 | 0–360° | Direction of the overhang: 0 is north and 90 is east. |
| **Ledge height (%)** | 55 | 0–100 | Height where the shift starts. |
| **Transition (%)** | 25 | 1–100 | Height of the bend between the base and the shifted top. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Files in the export](../export/formats.md)
- [Rock](../terrain/rock.md#cliff)
- [Your first terrain](../guide/first-project.md)
- [All nodes](index.md)
