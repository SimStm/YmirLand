# Snow

Adds a simple layer of snow above a height. It is instant. For avalanches, melting and wind, use **Snowfield**.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Snow` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Move **Strength** to set the height where snow starts.
4. **What you see:** snow on gentle ground above that height, and less on steep slopes.

## How to use

![Snow: before on the left, after on the right](/images/nodes/snowYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 55 | 0–100 | Height where snow starts, from the lowest to the highest point. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Mountain terrain](../tutorials/mountains.md)
- [All nodes](index.md)
