# Habitat

Selects flat ground near one altitude, where a kind of plant would live.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Habitat` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Set **Threshold** to the altitude you want.
4. **What you see:** white on gentle ground at that altitude, fading above and below.

## How to use

![Habitat: before on the left, after on the right](/images/nodes/biomeYL.webp)

Before on the left and after on the right. It gives a **mask**. Connect it to the **Mask** input of any node.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Threshold** | 50 | 0–100 | Altitude in the middle of the selection. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Sand, wandering rivers and plants](../terrain/sand-rivers-plants.md)
- [All nodes](index.md)
