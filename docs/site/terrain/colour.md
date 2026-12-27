# Colour

Give the terrain natural colours, put different grounds on slopes and summits, and let water and wear blend them.

## TL;DR

1. Connect a height to **Satellite colour** and pick one of the 40 ramps.
2. Add a second one for the rock.
3. Join them with **Texture layer**: base on **A**, rock on **B**, height on **C**.
4. Move **Gentlest slope** until the rock sits only on steep ground.
5. Connect the result to **B** of **Surface**.

## Colour a terrain from satellite palettes {#surface}

1. Add **Satellite colour** and connect a height to it.
2. Choose one of the 40 ramps, grouped by landscape.
3. In **Colours follow**, choose altitude, slope, water flow or hollows. A connected mask takes their place.
4. Raise **Grain** and **Natural variation** to break up the bands.
5. Connect it to **B** of **Surface**.

![Satellite colour with its ramps](/images/ui/colour-ramps.webp)

The ramps were measured on open Sentinel-2 images (EOX, CC BY 4.0).

## Put another ground on the slopes {#layer}

1. Add **Texture layer**.
2. Connect the base colour to **A** and the second colour to **B**.
3. Connect the height to **C**.
4. Move **Gentlest slope** until the second colour stays on steep ground.
5. Move the lowest and highest altitude to limit it to a part of the mountain.

To use the same choice as a mask, add [Altitude and slope](../nodes/altitude-and-slope.md).

## Make the colours look worn {#worn}

1. Add **Colour weathering** after the colours. It puts dirt in the hollows, worn edges and streaks.
2. Add **Colour carried by water** after it. It drags the colours downhill along the streams.
3. Connect the last one to **B** of **Surface**.

## Colour by altitude with your own palette {#colors}

1. Add **Linear palette** and connect a height.
2. Pick one of the four presets.
3. Click a colour to change it.
4. Reverse the order to swap the colours of valleys and summits.
5. Connect it to **B** of **Surface**, with the height on **A**.

![Palette with editable swatches](/images/ui/swatchYL.webp)

At an amount of 50, the colours are evenly spaced from the lowest to the highest point.

## Copy a ridge to another place {#transplant}

1. Add **Transplant relief**.
2. Connect the terrain that receives the ridge to **A**, and the mountain that gives it to **B**.
3. Move **Source X** and **Source Y** to the ridge you want.
4. Move **Destination X** and **Destination Y** to where it goes.
5. Set the **Radius**.
6. Raise **Edge feather** until the border disappears into the slope.

Positions and radius are percentages of the terrain.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The export has no colour | the final output is a height | connect the colour to **Surface** and use it as the final output |
| Colour changes in straight bands | the ramp follows only the altitude | raise **Grain** and **Natural variation** |
| The second colour covers everything | **Texture layer** has no height on **C** and no mask | connect one of them |

## Related

- [Mountain terrain](../tutorials/mountains.md)
- [Display and light](../view/display.md)
- [Real maps: sources](../maps/sources.md), for aerial photos
