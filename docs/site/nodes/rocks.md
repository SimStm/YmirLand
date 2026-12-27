# Rocks

Covers the terrain with a regular pattern of blocks. For natural slabs, use **Rock slabs**.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Rocks` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Move **Strength** to set the size of the blocks.
4. **What you see:** raised blocks with grooves between them. Use a mask to keep them on the slopes.

## How to use

![Rocks: before on the left, after on the right](/images/nodes/rocksYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 45 | 0–100 | Number of blocks. High values make them smaller. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Rock](../terrain/rock.md)
- [All nodes](index.md)
