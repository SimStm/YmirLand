# Normals

Makes a normal map: the direction of the ground as colour, for materials in an engine.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Normals` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Raise **Strength** for stronger relief.
4. **What you see:** a blue and violet picture. It is data for a material, not a colour for the ground.

## How to use

![Normals: before on the left, after on the right](/images/nodes/normalYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 50 | 0–100 | Strength of the relief in the map. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Files in the export](../export/formats.md)
- [All nodes](index.md)
