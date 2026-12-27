# OBJ model

Turns a 3D model into relief, seen from above.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `OBJ model` and press **Enter**.
2. Click **Open OBJ**, then choose **Up axis** and **File unit**.
3. **What you see:** the model as part of the ground. Overhangs and holes disappear, because a height map holds one height per point.

## How to use

![OBJ model](/images/nodes/modelYL.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Open OBJ** | – | OBJ | The model. It is saved inside the project. |
| **Up axis** | Y | Y, Z | The axis that points up in the file. Blender uses Z. |
| **File unit** | m | m, cm, mm, ft | The unit the model was made in. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Bring heights and models from other programs](../terrain/import.md)
- [All nodes](index.md)
