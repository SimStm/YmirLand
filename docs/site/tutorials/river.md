# A river across a valley

Make a wide, green valley with a river that bends from side to side, and paint its water.

[![Watch the video](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/river-en.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/river-en.mp4)

## TL;DR

1. Start with natural **Ridges** and a low **Peak elevation**, 180 m.
2. Add **River erosion** with high **Fill valleys** and **Deposition** for a flat floor.
3. Add **Meandering river**. It finds the low ground and carves its bends.
4. Click **River water** under **Maps of this simulation** to get the mask of the water.
5. Paint land and water with **Texture layer** and join everything in **Surface**.

## What you will make {#result}

![The finished valley and its river](/images/ui/tutorial-river.webp)

## The valley {#valley}

1. Create a project, delete **Thermal**, and set the **Kind** of **Ridges** to **Natural (ridges and valleys)**.
2. In the **Terrain** tab, set **Peak elevation** to 180. A river needs gentle ground to wander.
3. Add **River erosion** at 60, with **Deposition** at 70 and **Fill valleys** at 80.

::: info Look for
A valley with a wide, almost level floor. If it is narrow, raise **Fill valleys**.
:::

## The river {#river}

1. Add **Meandering river** at 70. The amount is the time the river had to move.
2. Set **River width** to 60. It also sets the size of the bends.
3. Under **Maps of this simulation**, click **River water**.

| Time to move | What you see |
| --- | --- |
| 20 | a soft line that follows the valley |
| 70 | wide bends, a few old beds |
| 100 | tight loops, some cut off as oxbow lakes |

## The colours {#colour}

1. Add **Satellite colour** on the river node with the ramp **Mountain meadow**.
2. Add **Linear palette** on the same height and choose two blues, for example `#134a63` and `#23718c`.
3. Add **Texture layer**: the meadow on **A**, the blues on **B**, the river map on **Mask**.
4. Add **Surface**, with the river node on **A** and the colour on **B**.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The river is almost straight | the slope is steep there | lower **Peak elevation** or raise **Fill valleys** |
| Blue over the hills | the mask is on another input | connect **River water** to **Mask**, not to **C** |
| The river leaves at the wrong side | it follows the longest low path of this terrain | change the **Seed** |

## Related

- [Sand, wandering rivers and plants](../terrain/sand-rivers-plants.md)
- [Erosion, rivers and snow](../terrain/erosion.md)
- [Forest, cliffs and waterfalls](forest.md)
