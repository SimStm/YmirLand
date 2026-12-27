# Mix

Blends two terrains.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Mix` and press **Enter**.
2. Connect the first terrain to **A** and the second terrain to **B**.
3. Move **B weight %**: 0 is only **A** and 100 is only **B**.
4. **What you see:** heights between the two terrains.

## How to use

![Mix: before on the left, after on the right](/images/nodes/mix.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The first terrain. |
| **B** (height) | The second terrain. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **B weight %** | 50 | 0–100 | Share of **B** in the result. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Canyons and gorges](../tutorials/canyon.md)
- [How nodes work](../terrain/nodes.md#mix)
- [All nodes](index.md)
