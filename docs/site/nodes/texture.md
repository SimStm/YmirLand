# Texture

Opens a picture as the colour of the ground.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Texture` and press **Enter**.
2. Click **Open image** and choose a PNG or JPEG.
3. **What you see:** the picture stretched over the whole terrain. Connect it to **B** of **Surface**.

## How to use

![Texture](/images/nodes/textureFile.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Open image** | – | PNG, JPEG | The file. It is saved inside the project. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [How nodes work](../terrain/nodes.md#branches)
- [All nodes](index.md)
