# Mountain

One massif in the middle of the terrain.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Mountain` and press **Enter**.
2. Raise **Strength** for a narrower mountain, lower it for a wide one.
3. **What you see:** a single mountain with ridges that come down to a plain.

## How to use

![Mountain](/images/nodes/mountain.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 52 | 0–100 | How narrow the mountain is. Low values spread it over the terrain. |
| **Kind** | Classic (new node: Natural (ridges and valleys)) | Classic, Natural (ridges and valleys) | **Natural** has ridges and connected valleys. **Classic** is a simpler shape, always used in a world grid. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Realistic landscapes](../terrain/landscapes.md)
- [Mountain terrain](../tutorials/mountains.md)
- [All nodes](index.md)
