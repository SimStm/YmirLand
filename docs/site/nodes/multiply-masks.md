# Multiply masks

Keeps only the places that are white in two masks.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Multiply masks` and press **Enter**.
2. Connect the mask to change to **A** and the mask that limits the first one to **B**.
3. Leave **Threshold** at 100 for the full effect.
4. **What you see:** a smaller mask, such as the slopes that are also high.

## How to use

![Multiply masks: before on the left, after on the right](/images/nodes/maskMix.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (mask) | The mask to change. |
| **B** (mask) | The mask that limits the first one. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 100 | 0–100 | How much **B** limits **A**. 0 is only **A**. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md)
- [All nodes](index.md)
