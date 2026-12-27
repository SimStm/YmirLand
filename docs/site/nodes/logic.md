# Logic

Joins two masks with AND, OR or XOR. The result has only black and white.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Logic` and press **Enter**.
2. Connect the first mask to **A** and the second mask to **B**.
3. Set **Threshold** to 0 for AND, 50 for OR or 100 for XOR.
4. **What you see:** aND keeps what both have, OR keeps what either has and XOR keeps what only one has.

## How to use

![Logic: before on the left, after on the right](/images/nodes/logicYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (mask) | The first mask. |
| **B** (mask) | The second mask. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 0 | 0–100 | Below 33 is AND, below 67 is OR, and the rest is XOR. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md)
- [All nodes](index.md)
