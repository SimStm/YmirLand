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
2. Raise **Zoom** to 16 or 17 (Terrarium stops at 15). At zoom 16 a pixel is about 1.9 m in San Francisco; at 17, about 0.9 m. The 16-tile limit still applies, so zoom 17 covers about 600 m.
3. Get the area. YmirLand asks the USGS service for one float GeoTIFF over the tile frame and resamples it to Web Mercator.

The extract credits USGS in `metadata.json`. Gaps in the data (sea next to covered land) take the height of the ground around them. Outside the United States the service has no data, and the extract stops with "USGS 3DEP covers the United States only".

Example: around Twin Peaks (San Francisco, 880 m), Terrarium at zoom 15 gives 3.8 m pixels; USGS 3DEP at zoom 16 gives 1.9 m pixels, with road cuts, terrace edges and ridge crests that Terrarium blurs.

Sharp relief under 10 m Sentinel-2 imagery looks blurred. For the same areas, set **Imagery** to **NAIP**: aerial photos of the United States (0.3 to 1 m, USDA National Agriculture Imagery Program through USGS, public domain, no key). With **Image detail** ×4 at zoom 16, a texture pixel is about 0.5 m. NAIP goes up to image zoom 19. Outside the United States the service returns black images, and the extract stops with "NAIP covers the United States only".

Area photos are saved as JPEG (`texture.jpg` in the ZIP), so ×4 and ×8 details stay under the 6 MB image limit of a graph. When the area goes straight to the terrain (photo over the relief at 100%, no mask), the export keeps the photo at its own resolution in `base-color.png` and in the Unity tile textures, even with a smaller terrain size. Example: 1.4 km with NAIP ×4 and a 1025 terrain gives a 2984 px photo (about 0.5 m per pixel) over a 1.4 m height grid.

## Related

- [A real place as terrain](../tutorials/real-map.md)
- [Map sources](sources.md)
