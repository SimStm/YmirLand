# Map sizes: side, area and scale

What the size on the map means, and how much of it is land. Use it to choose a rectangle and to know how large it will be in Unity.

## TL;DR

1. In **Real map**, put the rectangle around the place.
2. Read its **sides** (68.21 × 68.21 km) and its **area** (4,653 km²). Both count the whole square, sea included.
3. To compare with an island in an encyclopedia, remember that it counts only land: see [the table](#compare).
4. Import. Everything comes at real scale: 1 km on the map is 1 km in Unity.

## Side is not area {#area}

A square of 68 km on each side does not have 68 km². It has 68 × 68, about 4,650 km².

Oahu is the example:

| What | Size |
| --- | --- |
| The rectangle around the island | 68.21 × 68.21 km |
| The area of that square | 4,653 km² |
| The land of Oahu | 1,545 km², one third of the square |

The other two thirds are sea. They come with the map, because a terrain is always a square.

![Oahu chosen on the map, with its sides and area](/images/ui/map-sizes.webp)

## Compare sizes {#compare}

The smallest square that holds each place, without margin:

| Place | Land | Square | Area of the square | Land in the square |
| --- | --- | --- | --- | --- |
| Manhattan | 59 km² | 20 × 20 km | 400 km² | 15% |
| Ibiza | 572 km² | 41 × 41 km | 1,600 km² | 35% |
| Isle of Man | 572 km² | 42 × 42 km | 1,700 km² | 33% |
| Gran Canaria | 1,560 km² | 50 × 50 km | 2,500 km² | 63% |
| Oahu | 1,545 km² | 66 × 66 km | 4,300 km² | 36% |
| Puerto Rico | 8,870 km² | 178 × 178 km | 31,700 km² | 28% |
| Dominican Republic | 48,700 km² | 390 × 390 km | 152,000 km² | 32% |
| Japan | 378,000 km² | 1,648 × 1,648 km | 2,716,000 km² | 14% |

The numbers are rounded. Leave some margin around an island, so its beaches do not touch the border.

## Real scale in Unity {#unity}

One unit of Unity is one metre, so the sides on the map are the sides of the terrain. Oahu takes 68,210 units, and a car at 100 km/h needs about 40 minutes to cross it in a straight line.

- To check it, open **Tools → YmirLand → Terrain Builder** and read the size of the terrain.
- The height is real too, unless you change the vertical exaggeration.

## Why a country gets larger than the rectangle {#countries}

The Earth is round and the map is flat. The page measures the rectangle at its middle. North of the equator, its southern border is a little longer than that.

- For an island or a city the difference is too small to notice.
- For a country, **Large region** makes a flat map that holds the whole rectangle. The plan, at the right, shows the final size. Around Japan the rectangle can say 1,635 km and the plan 1,787 km.
- When the two numbers differ, the plan is the one that goes to Unity.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The area is much larger than the island | the square counts the sea | compare the sides, or see [the table](#compare) |
| The plan says more than the rectangle | the region is wide, and its map is flat | use the number in the plan |
| The rectangle grew after you typed coordinates | what comes is always a square | type the coordinates of the longer side, and centre the other |

## Related

- [Large regions](regions.md)
- [Giant maps](giant-maps.md)
- [Your first map](../guide/first-map.md)
