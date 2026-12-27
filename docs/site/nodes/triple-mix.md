# Triple mix

Mixes three terrains with one slider.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Triple mix` and press **Enter**.
2. Connect the first terrain to **A**, the second terrain to **B** and the third terrain to **C**.
3. Move **Strength**: low values show the average of **A** and **B**, high values show **C**.
4. **What you see:** a terrain that carries part of the three shapes.

## How to use

![Triple mix: before on the left, after on the right](/images/nodes/combineYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The first terrain. |
| **B** (height) | The second terrain. |
| **C** (height) | The third terrain. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 45 | 0–100 | Share of **C** in the result. The rest is the average of **A** and **B**. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md)
- [All nodes](index.md)
