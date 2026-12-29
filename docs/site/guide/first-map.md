# Your first real map

Turn a real place into terrain: search for an address, choose the area and import it. No account or key is needed.

## TL;DR

1. Click **Real map** at the top of the window.
2. Type a place in the search field, press Enter and click a result.
3. Drag the rectangle, or type its **Side (m)**, to choose the area.
4. Turn on **Include roads and buildings** if you want them.
5. Click **Import area** and wait for **Area ready**.
6. Click **New project** to use the area as nodes.

## Choose the place {#place}

1. Click **Real map**. The world map appears.
2. Type a place, for example `Parque Ibirapuera`, and press Enter. The search only runs when you ask.
3. Click a result. The rectangle moves there.
4. Drag the rectangle to move it and its corners to resize it. **Side (m)** sets an exact size. The panel shows its sides, its area and how much of it is land: see [Map sizes](../maps/sizes.md).

While the pictures of the map arrive, a bar shows how many are there, and the map you had stays underneath. The first look at a place is the slow one: after that the pictures come from the disk. If some did not arrive, click **Try again**.

![The Real map area](/images/ui/real-map.webp)

## Import {#import}

1. Leave the sources as they are for the first time: **Terrarium** relief and **Sentinel-2** imagery cover the world. [Sources](../maps/sources.md) lists sharper ones by country.
2. Turn on **Include roads and buildings** to bring streets, buildings, water and trees.
3. Click **Import area**. The panel shows each stage, and you can cancel.
4. Look at the picture: blue marks buildings and water, gold marks streets, green marks trees and land use. **3D** shows the relief.

![An imported area with streets and buildings over the photo](/images/ui/map-area.webp)

## Use it {#use}

- **New project** turns the area into nodes: a height, a photo and a **Surface**. Every terrain node works on them.
- **Texture + DEM + JSON · ZIP** keeps the original relief, photo, vectors and credits.

## Privacy {#privacy}

The search text goes to Nominatim, the OpenStreetMap address service. The map services see which area you ask for: AWS and EOX for the default relief and photo, Overpass or Overture for streets. AWS also gets the rectangle you choose, to measure its land. Answers, addresses included, stay in `cache/geography` in the [app folder](app-folder.md). Clear them in **Preferences → App folder**.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| "… covers … only", or **does not cover this area** | the source is national and the area is outside it | choose a world source, or see [Sources](../maps/sources.md) |
| Terrain without streets | Overpass and its fallback failed | import again later, or [choose Overture first](../maps/buildings.md) |
| Buildings are missing | nobody mapped them in OpenStreetMap | set **Buildings** to **OpenStreetMap + Overture** ([how](../maps/buildings.md)) |
| Blurred photo | the default photo has 10 m per pixel | use a national photo where one exists ([aerial photos](../maps/europe.md#aerial)) |

## Related

- [A real place as terrain](../tutorials/real-map.md), the video
- [From the map to Unity](../tutorials/map-to-unity.md)
- [When a map service is down](../maps/fallbacks.md)
