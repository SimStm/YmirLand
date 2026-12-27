# Terraces

Cuts the terrain into flat steps.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Terraces` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Move **Levels − 2**: the terrain gets that number of levels plus two.
4. **What you see:** flat shelves with sharp edges between them.

## How to use

![Terraces: before on the left, after on the right](/images/nodes/terraces.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Levels − 2** | 8 | 0–100 | Number of steps minus two. 8 makes ten steps. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md#mix)
- [All nodes](index.md)
