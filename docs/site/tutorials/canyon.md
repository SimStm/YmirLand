# Canyons and gorges

Cut a deep canyon with stepped walls, bands of red rock and dust washed down to the floor.

[![Watch the video](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/canyon-en.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/canyon-en.mp4)

## TL;DR

1. Start with the **Canyon** node and set **Peak elevation** to 450.
2. Add **Rock layers** with **Kind** on **Steps** for the shelves in the walls.
3. Add a light **River erosion** for side gorges.
4. Use a dry palette on the ground and a red one on the steep walls.
5. Add **Colour carried by water** and **Colour weathering**, then join everything in **Surface**.

## What you will make {#result}

![The finished canyon](/images/ui/tutorial-canyon.webp)

## The canyon {#shape}

1. Create a project. Press `Tab` over the graph, type `Canyon 60` and press Enter. Delete **Ridges** and **Thermal**.
2. In the **Terrain** tab, set **Peak elevation** to 450.
3. Add **Rock layers** at 85, with **Kind** on **Steps**, **Thickness** at 65 and **Hardness contrast** at 80. Hard beds stay as walls and soft ones wear back into shelves.
4. Add **River erosion** at 20, with **Kind** on **Open valleys** and **Deposition** at 60. It opens gorges at the sides and leaves debris at the foot of the walls.

| River erosion | What you see |
| --- | --- |
| 0 | clean steps, one main canyon |
| 20 | side gorges, steps still sharp |
| 60 | wide valleys, most steps gone |

## The colours {#colour}

1. Add **Satellite colour** with **Atlas slopes**, a dry brown ramp.
2. Add a second one with **Red outback**, desert red, and join both with **Texture layer**, the height on **C** and **Gentlest slope** at 35.
3. Add **Colour carried by water** at 60, with the colour on **A** and the height on **B**. The red runs down the gullies.
4. Add **Colour weathering** at 60, with the same height on **B**. Worn edges get lighter and cracks get darker.
5. Add **Surface**.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| Long tilted sheets instead of steps | **Kind** is on **Tilted sheets** | set it to **Steps** |
| The steps disappeared | the erosion is strong and comes after them | lower **River erosion**, or put it before **Rock layers** |
| No red on the walls | **Gentlest slope** is too high for this terrain | lower it, or raise **Peak elevation** |

## Related

- [Rock](../terrain/rock.md)
- [Colour](../terrain/colour.md)
- [Mountain terrain](mountains.md)
