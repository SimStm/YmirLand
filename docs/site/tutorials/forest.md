# Forest, cliffs and waterfalls

Cut rock steps across a river so it falls from one to the next, and let plants cover the ground where they can grow.

[![Watch the video](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/forest-en.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/forest-en.mp4)

## TL;DR

1. Start with natural **Ridges**, 420 m high, and a light **River erosion**.
2. Add **Meandering river** before the rock, so the water already has its path.
3. Add **Rock layers** with **Kind** on **Steps**. Each step the river crosses becomes a waterfall.
4. Add **Plant succession** and paint its **Old forest** map green.
5. Put granite on the steep walls, blue on the river and white where the river is steep.
6. Join everything in **Surface**.

## What you will make {#result}

![The finished forest with rock walls and waterfalls](/images/ui/tutorial-forest.webp)

## The ground and the river {#ground}

1. Create a project, delete **Thermal**, set the **Kind** of **Ridges** to **Natural (ridges and valleys)** and **Peak elevation** to 420.
2. Add **River erosion** at 45, with **Fill valleys** at 60.
3. Add **Meandering river** at 60, with **River width** at 70 and **Depth** at 60.

## The rock steps {#rock}

1. Add **Rock layers** at 85 and set **Kind** to **Steps**.
2. Set **Thickness** to 70, **Hardness contrast** to 70, **Bed tilt** to 4 and **Folds** to 45.

::: info Look for
Walls and shelves on the slopes. Follow the river: it drops wherever it crosses a wall.
:::

## The plants {#plants}

1. Add **Plant succession** at 75. Set **Tree line** to 100, **Moisture** to 85, **Dead zones** to 0 and **Canopy height** to 60.
2. Under **Maps of this simulation**, click **Old forest**.
3. Add two **Satellite colour** nodes: **Mountain meadow** for the open ground and **Tropical hills** for the trees.
4. Join them with **Texture layer**, with the forest map on **Mask**.

## Rock, water and foam {#water}

1. Add **Satellite colour** with **Granite range** and a **Texture layer** that takes the height on **C**, with **Gentlest slope** at 62.
2. Select **Meandering river** and click **River water**. Lay a blue **Linear palette** over the colour with this mask.
3. Lay a white **Linear palette** on top with the same mask, the height on **C**, **Gentlest slope** at 62 and **Softness** at 10. White appears only where the water is steep: the waterfalls.
4. Add **Surface** with the height on **A** and the last colour on **B**.

The waterfalls are part of the relief and of the colour. To see water that moves, add it in the engine, for example with a particle system over the white areas.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| No waterfalls | the river runs along the steps, not across | change the **Seed** or the direction of the layers |
| Trees on the walls | **Canopy height** hides them, or the granite starts too steep | lower **Gentlest slope** of the granite |
| Everything is forest | **Moisture** is high everywhere | lower **Moisture** or raise **Dead zones** |

## Related

- [Rock](../terrain/rock.md)
- [Sand, wandering rivers and plants](../terrain/sand-rivers-plants.md)
- [A river across a valley](river.md)
