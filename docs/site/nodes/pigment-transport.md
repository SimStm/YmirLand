# Pigment transport

Lets rain water carry the colours of a texture and mix them on the way.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Pigment transport` and press **Enter**.
2. Connect the terrain the water runs on to **A** and the colour that the water carries to **B**.
3. Connect a colour to **B**, then raise **Rain** and **Steps**.
4. **What you see:** colours that spread downhill where the ground got wet.

## How to use

![Pigment transport: before on the left, after on the right](/images/nodes/pigmentYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain the water runs on. |
| **B** (colour) | The colour that the water carries. |
| **Mask** | Optional: where the rain falls. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 65 | 0–100 | How much of the carried colour is used. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Rain** | 50 | 0–100 | Water that falls at each step. |
| **Evaporation (%)** | 4 | 0–100 | Water that is lost at each step. High values leave the mud earlier. |
| **Save pass** | – | – | **Save pass** keeps the result so far, so you can change the settings and **Continue** from there. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Colour](../terrain/colour.md)
- [All nodes](index.md)
