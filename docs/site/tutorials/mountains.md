# Mountain terrain

Build a mountain range with branching ridges, valleys cut by rivers, forest, bare granite and snow on the summits.

[![Watch the video](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/mountains-en.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/mountains-en.mp4)

## TL;DR

1. Start with **Ridges** and set its **Kind** to **Natural (ridges and valleys)**.
2. Add **River erosion** to cut the valleys.
3. Add two **Satellite colour** nodes, forest and granite, and join them by slope with **Texture layer**.
4. Add **Snowfield** and use its **Snow** map to paint the summits white.
5. Join height and colour in **Surface**. That is the node you export.

## What you will make {#result}

![The finished mountains, with the graph below](/images/ui/tutorial-mountains.webp)

## The shape {#shape}

1. Create a project. It opens with **Ridges** and **Thermal**. Select **Thermal** and press `Del`.
2. Select **Ridges**. In **Properties**, set **Kind** to **Natural (ridges and valleys)**. The ridges now branch like real ones.
3. In the **Terrain** tab, set **Peak elevation** to 900 and **Seed** to 21.
4. Put the pointer over the graph, press `Tab`, type `River erosion 62` and press Enter. Keep **Kind** on **Open valleys**.

::: info Look for
Valleys that join each other and get wider on the way down, with a clean floor.
:::

## The colours {#colour}

1. Add **Satellite colour** on the eroded terrain and choose the ramp **Tropical hills**.
2. Add a second **Satellite colour** on the same height, with **Granite range**.
3. Add **Texture layer**: forest on **A**, granite on **B**, the eroded height on **C**. Set **Gentlest slope** to 46, so the rock shows only on steep ground.

| Gentlest slope | What you see |
| --- | --- |
| 20 | rock on most slopes, forest only in the valleys |
| 46 | rock on the walls |
| 60 | almost only forest |

## The snow {#snow}

1. Add **Snowfield** on the eroded terrain, at 60, with **Snow line** at 55.
2. Under **Maps of this simulation**, click **Snow**. A mask node appears.
3. Add **Satellite colour** with **Ice cap edge** on the snowfield.
4. Add a **Texture layer**: the earlier colour on **A**, the ice on **B** and the snow map on **Mask**.
5. Add **Surface**, with the snowfield on **A** and this last colour on **B**.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| Snow colour in the wrong place | the mask comes from another node | connect the map made by this **Snowfield** |
| Snow only as colour, no thickness | **Surface** takes the height before the snow | connect **Snowfield** to **A** |
| Soft, melted ridges | the erosion amount is too high for the height | lower it, or raise **Peak elevation** |

## Related

- [Erosion, rivers and snow](../terrain/erosion.md)
- [Colour](../terrain/colour.md)
- [Forest, cliffs and waterfalls](forest.md)
