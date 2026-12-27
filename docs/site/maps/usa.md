# United States: USGS and NAIP

The sharpest free data in YmirLand: lidar relief and aerial photos of the whole country, in the public domain and without a key.

## TL;DR

1. Put the rectangle on a place in the United States.
2. Set **Elevation** to **USGS 3DEP** and **Imagery** to **NAIP**.
3. Set **Zoom** to 16 and **Image detail** to ×4 for an area of about 1 km.
4. Click **Import area**.

## Sharpen US relief and imagery with USGS 3DEP and NAIP {#usgs}

The default relief (Terrarium) carries about 30 m of real detail across most of the world, so zooms past 14 mostly add smooth samples. In the United States, the USGS 3D Elevation Program publishes lidar elevation (1 m over most of the country, 10 m elsewhere), with no key and in the public domain.

1. In **Real map**, set **Elevation** to **USGS 3DEP**.
2. Raise **Zoom** to 16, or to 17 for an area of up to about 600 m.
3. Set **Imagery** to **NAIP**, the aerial photos of the USDA. The photo of the world, at 10 m, looks blurred over sharp relief.
4. Set **Image detail** to ×4.
5. Click **Import area**.

| Setting | One pixel in San Francisco |
| --- | --- |
| Terrarium, zoom 15 (its limit) | 3.8 m |
| USGS 3DEP, zoom 16 | 1.9 m |
| USGS 3DEP, zoom 17 | 0.9 m |
| NAIP, zoom 16 with **Image detail** ×4 | 0.5 m |

- Both sources are in the public domain, and YmirLand writes the credits in `metadata.json`.
- Gaps in the relief, such as the sea beside the land, take the height of the ground around them.
- When the area goes straight to the terrain, the export keeps the photo at its own size, even over a smaller terrain. An area of 1.4 km with NAIP ×4 gives a photo of 2984 pixels.

Around Twin Peaks, in San Francisco, 3DEP shows the road cuts, the edges of the terraces and the crests that the source of the world blurs.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| "USGS 3DEP covers the United States only" | the rectangle is outside the country | choose another source in [Map sources](sources.md) |
| The photo is blurred over sharp relief | the imagery is still Sentinel-2 | set **Imagery** to **NAIP** and raise **Image detail** |
| The area is refused at zoom 17 | an import covers at most 16 tiles | choose a side of about 600 m, or zoom 16 |

## Related

- [A real place as terrain](../tutorials/real-map.md)
- [Map sources](sources.md)
