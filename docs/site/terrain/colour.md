# Colour

Give the terrain natural colours, put different grounds on slopes and summits, and let water and wear blend them.

## TL;DR

1. Connect a height to **Satellite colour** and pick one of the 40 ramps.
2. Add a second one for the rock.
3. Join them with **Texture layer**: base on **A**, rock on **B**, height on **C**.
4. Move **Gentlest slope** until the rock sits only on steep ground.
5. Connect the result to **B** of **Surface**.

## Colour a terrain from satellite palettes {#surface}

![Satellite colour with its ramps](/images/ui/colour-ramps.webp)

1. Connect a height to **Satellite colour** and choose one of the 40 ramps, grouped by landscape. The colours follow
   altitude, slope, water flow or hollows; connect a mask to make them follow it instead. **Grain** and **Natural
   variation** break up the bands. The ramps were measured on open Sentinel-2 images (EOX, CC BY 4.0).
2. **Texture layer** puts colour B over colour A. Connect the relief to C to choose where by altitude and slope. Blend
   modes work as in an image editor.
3. **Colour weathering** adds dirt in the hollows, worn edges and streaks. **Colour carried by water** drags the colours
   downhill along the streams.
4. **Altitude and slope** makes the same kind of selection as a mask, with the direction the slope faces.

## Transfer a ridge and colour elevations {#colors}

![Palette with editable swatches](/images/ui/swatchYL.webp)

1. In **Transplant relief**, connect the destination terrain to A and a source mountain to B. Source X and Y select the centre of the donor region in B. Destination X and Y place it on A. Positions and radius are percentages of the grid.
2. Transfer subtracts a plane fitted to the source rim. Increase feathering to blend the ridge into the slope. The mask controls influence at the destination.
3. Add **Linear palette**. Pick one of four presets, click colours to edit them and reverse the order to swap valleys and summits. At strength 50, colours are evenly spaced by elevation and interpolated in linear light. Connect the output to B on Surface and height to A.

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
