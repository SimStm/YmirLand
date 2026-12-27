# Height file

Starts from a height map you already have: PNG, JPEG or a geographic elevation file.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Height file` and press **Enter**.
2. Click **Open image** and choose the file.
3. **What you see:** the relief of the file, where white is high and black is low.

## How to use

![Height file](/images/nodes/heightfile.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Open image** | – | PNG, JPEG, TIFF… | The file. It is saved inside the project. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Bring heights and models from other programs](../terrain/import.md)
- [All nodes](index.md)
