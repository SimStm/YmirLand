# Bake

Keeps the result of everything before it, so changes after it are faster.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Bake` and press **Enter**.
2. Connect the height to keep to **A**.
3. Put it after the slow nodes, such as a simulation.
4. **What you see:** the same terrain. The nodes before it run again only when one of them changes.

## How to use

![Bake: before on the left, after on the right](/images/nodes/cacheYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The height to keep. |

## Settings

This node has nothing to set.

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Large terrains and the graphics card](../terrain/large-terrains.md)
- [All nodes](index.md)
