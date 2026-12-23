# Mountain terrain

Build a mountain range as nature does: rivers cut the slopes, glaciers round the valleys, and forest, bare rock and snow take their places.

[![Watch the video](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/mountains-en.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/mountains-en.mp4)

## TL;DR

1. Start with **Noise** at 5: a few large masses, no detail.
2. Add **River erosion** at 72 to draw the ridges, and **Glacial valleys** at 30 to soften the folds.
3. Add two **Satellite colour** nodes, green and grey rock, and join them by slope with **Texture layer**.
4. Add **Snowfield** and use its **Snow** map to paint the summits white.
5. Join height and colour in **Surface**. That is the node you export.

## What you will make {#result}

![The finished mountains, with the graph below](/images/ui/tutorial-mountains.webp)

## The shape {#shape}

1. Create a project. Press `Tab` over the graph, type `Noise 5` and press Enter. Delete **Ridges** and **Thermal**.
2. In the **Terrain** tab, set **Seed** to 33. Each seed is another range: try a few until you like the peak.
3. Press `Tab`, type `River erosion 72` and press Enter. Keep **Kind** on **Open valleys** and set **Fill valleys** to 30.
4. Add **Glacial valleys** at 30, with **Kind** on **U-shaped valleys**.

::: info Look for
Long ridges that split on the way down, and valleys with a calm floor. If the slopes look like a folded curtain, there is too much relief for the width: lower **Peak elevation**.
:::

## The colours {#colour}

1. Add **Satellite colour** on the glacial valleys, choose **Cerrado plateau** and lower **Lightness** to -22.
2. Add a second **Satellite colour** on the same height, with **Granite range** and **Saturation** at -65: grey rock.
3. Add **Texture layer**: green on **A**, rock on **B**, the height on **C**. Set **Gentlest slope** to 38 and **Softness** to 24, so the rock shows only on steep ground.

| Gentlest slope | What you see |
| --- | --- |
| 20 | rock on most slopes, green only in the valleys |
| 38 | rock on the walls |
| 60 | almost only green |

## The snow {#snow}

1. Add **Snowfield** on the glacial valleys, at 45, with **Snow line** at 58 and **Melting** at 50.
2. Under **Maps of this simulation**, click **Snow**. A mask node appears.
3. Add **Satellite colour** with **Ice cap edge** on the snowfield.
4. Add a **Texture layer**: the earlier colour on **A**, the ice on **B** and the snow map on **Mask**.
5. Add **Surface**, with the snowfield on **A** and this last colour on **B**.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| Slopes full of sharp folds | the terrain is too tall for its width | lower **Peak elevation**, or raise **Glacial valleys** |
| Snow colour in the wrong place | the mask comes from another node | connect the map made by this **Snowfield** |
| Snow only as colour, no thickness | **Surface** takes the height before the snow | connect **Snowfield** to **A** |

## Related

- [Erosion, rivers and snow](../terrain/erosion.md)
- [Colour](../terrain/colour.md)
- [Canyons and gorges](canyon.md)
