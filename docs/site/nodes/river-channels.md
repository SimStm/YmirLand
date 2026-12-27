# River channels

Digs channels along the paths where most water gathers.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `River channels` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Raise **Strength** to reach smaller streams too.
4. **What you see:** channels along the valley floors.

## How to use

![River channels: before on the left, after on the right](/images/nodes/riverYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 25 | 0–100 | Number and depth of the channels. Low values keep only the main ones. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [All nodes](index.md)
