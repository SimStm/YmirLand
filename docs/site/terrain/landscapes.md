# Realistic landscapes

Six templates of the library build landscapes as nature does. Open one, or copy its idea into your own graph.

## TL;DR

1. In the library, click **Highlands**, **Snowy peaks**, **Glacier**, **Canyon**, **Volcano** or **Badlands**.
2. In the **Terrain** tab of Properties, change **Seed** until you like the shape.
3. Raise **Resolution** when the shape is right: the ridges get finer, the shape stays.

## What makes it look real {#why}

| Do | Why |
| --- | --- |
| Start from few, large masses: **Noise** at 5 to 15 | the erosion draws the ridges; detail in the base becomes clutter |
| Keep **Peak elevation** near a quarter of the width | taller terrain folds like a curtain |
| Use **River erosion** with **Kind** on **Open valleys**, at 60 to 75 | ridges split on the way down, as real ones do |
| Finish with **Glacial valleys** or **Fill valleys** | valleys get a calm floor, and the folds soften |
| Let the slope choose the colour, with **Texture layer** | rock stays on the walls, green on gentle ground |

::: info Good to know
**Natural (ridges and valleys)**, in the starting shapes, already comes with valleys. It is fine for low hills. For high mountains, start from **Noise** and let **River erosion** do the work.
:::

## Highlands {#highlands}

![Green valleys below a snowy range](/images/ui/land-highlands.webp)

**Mountain** mixed with **Noise**, river erosion with **Fill valleys** at 40, and light glacial valleys. Snow only above two thirds of the height.

## Snowy peaks {#snowy-peaks}

![Sharp peaks covered in snow](/images/ui/land-snow.webp)

The same recipe without the mountain in the base, taller, with **Snow line** at 40. Snow slides off the walls and shows the rock.

## Glacier {#glacier}

![Valleys filled with ice](/images/ui/land-glacier.webp)

**Glacial valleys** at 55 cut wide troughs. In **Snowfield**, **Bury detail** at 65 and a low **Angle of repose** let the ice fill them.

## Canyon {#canyon}

![A canyon with a river at the bottom](/images/ui/land-canyon.webp)

**Rock layers** before the erosion, and **Lake** for the river. [Canyons and gorges](../tutorials/canyon.md) builds one step by step.

## Volcano {#volcano}

![A volcano with a snowy crater and forest at its feet](/images/ui/land-volcano.webp)

**Volcano** with a little **Noise**, so the cone is not perfect. River erosion stays at 38 with **Soft rock** at 80: gullies without deep folds.

## Badlands {#badlands}

![Dry hills cut by gullies](/images/ui/land-badlands.webp)

Strong river erosion on low ground, then **Rock layers** at 45. The peak elevation is only 320.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| Mountains look like a folded curtain | the terrain is too tall for its width | lower **Peak elevation** to about a quarter of the width |
| Everything is covered with small bumps | the base has too much detail | lower **Noise** to between 5 and 15 |

## Related

- [Mountain terrain](../tutorials/mountains.md)
- [Erosion, rivers and snow](erosion.md)
- [Large terrains](large-terrains.md)
