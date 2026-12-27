# Satellite colour

Paints the terrain with natural colours measured on satellite images.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Satellite colour` and press **Enter**.
2. Connect the terrain to read to **A**.
3. Choose one of the 40 ramps, then raise **Natural variation**.
4. **What you see:** colours that follow the altitude, with patches as in a real landscape.

## How to use

![Satellite colour: before on the left, after on the right](/images/nodes/rampYL.webp)

Before on the left and after on the right. It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to read. |
| **Mask** | Optional: a mask that the colours follow instead of the terrain. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Natural variation** | 45 | 0–100 | How much patches, hollows and slopes change the colour, so it does not follow the altitude exactly. |
| **Ramp** | – | 40 ramps | The colours, grouped by landscape. |
| **Colours follow** | Altitude | Altitude, Slope, Flow, Hollows and ridges | What the colours follow. A connected mask takes its place. |
| **Ramp start** | 0 | 0–100 | Where the first colour ends. Raise it for more of the lowest colour. |
| **Ramp end** | 100 | 0–100 | Where the last colour begins. Lower it for more of the highest colour. |
| **Grain** | 45 | 0–100 | Small spots that break the bands of colour. |
| **Reverse** | off | on, off | Swaps the first and the last colour. |
| **Hue** | 0 | -100–100 | Turns every colour towards another one. |
| **Saturation** | 0 | -100–100 | Lower is greyer, higher is more vivid. |
| **Lightness** | 0 | -100–100 | Lower is darker, higher is lighter. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Mountain terrain](../tutorials/mountains.md)
- [Colour](../terrain/colour.md#surface)
- [All nodes](index.md)
