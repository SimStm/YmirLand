# Canyons and gorges

Cut a deep canyon with rock layers in its walls, side gorges and a river at the bottom.

[![Watch the video](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/canyon-en.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/canyon-en.mp4)

## TL;DR

1. Start with the **Canyon** node at 30, set **Peak elevation** to 480 and **Mix** in a little **Noise**.
2. Add **Rock layers** with **Kind** on **Steps** for the shelves in the walls.
3. Add **River erosion** at 60 for the side gorges, and **Lake** at 14 for the river.
4. Use a pale palette on the plateau and a redder one on the steep walls.
5. Paint the water by altitude and join everything in **Surface**.

## What you will make {#result}

![The finished canyon](/images/ui/tutorial-canyon.webp)

## The canyon {#shape}

1. Create a project. Press `Tab` over the graph, type `Canyon 30` and press Enter. Delete **Ridges** and **Thermal**.
2. In the **Terrain** tab, set **Peak elevation** to 480.
3. Add **Noise** at 30, then **Mix** at 25 with the canyon on **A** and the noise on **B**. The plateau is no longer flat, so water finds its way to the canyon.
4. Add **Rock layers** at 100, with **Kind** on **Steps**, **Thickness** at 60 and **Hardness contrast** at 95. Hard beds stay as walls and soft ones wear back into shelves.
5. Add **River erosion** at 60, with **Kind** on **Open valleys**, **Soft rock** at 10 and **Angle of repose** at 100. It opens gorges at the sides and keeps the walls steep.
6. Add **Lake** at 14 on the eroded rock. The level fills the bottom and becomes the river.

| River erosion | What you see |
| --- | --- |
| 20 | clean steps, one main canyon |
| 60 | side gorges, layers near the bottom |
| 90 | wide valleys, most layers gone |

## The colours {#colour}

1. Add **Satellite colour** on the eroded rock with **Stone desert** and **Saturation** at -30, for the plateau.
2. Add a second one with **Atlas slopes**, redder, and join both with **Texture layer**: the height on **C**, **Gentlest slope** at 20 and **Softness** at 18.
3. Add **Colour weathering** at 60, with the same height on **B**. Worn edges get lighter and cracks get darker.
4. For the water, add **Satellite colour** with **Boreal woods** and **Lightness** at -25. Then a **Texture layer**: water on **A**, rock on **B**, the eroded height on **C**, **Lowest altitude** at 14, **Softness** at 1 and **Ragged edge** at 0.
5. Add **Surface**, with the lake on **A** and this colour on **B**.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| Long tilted sheets instead of steps | **Kind** is on **Tilted sheets** | set it to **Steps** |
| The river breaks into ponds | the level is below the high parts of the floor | raise **Lake**, and **Lowest altitude** by the same number |
| Water colour on the banks | the two levels differ | use the same number in **Lake** and **Lowest altitude** |

## Related

- [Rock](../terrain/rock.md)
- [Colour](../terrain/colour.md)
- [Mountain terrain](mountains.md)
