# Switch

Lets one of two terrains through, so you can compare two versions with one slider.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Switch` and press **Enter**.
2. Connect the first terrain to **A** and the second terrain to **B**.
3. Set **Strength** below 50 for **A**, or to 50 and above for **B**.
4. **What you see:** only the chosen terrain. The other one is not computed.

## How to use

![Switch: before on the left, after on the right](/images/nodes/switchYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The first terrain. |
| **B** (height) | The second terrain. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 0 | 0–100 | Below 50 uses **A**. From 50 up uses **B**. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Organise a graph](../projects/organise.md)
- [All nodes](index.md)
