# Warp

Bends the terrain in waves, so straight or regular shapes look natural.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Warp` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Raise **Strength** a little at a time.
4. **What you see:** the same mountains, pulled sideways into curves.

## How to use

![Warp: before on the left, after on the right](/images/nodes/warpYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 25 | 0–100 | How far the ground moves, up to 10% of the width. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md)
- [All nodes](index.md)
