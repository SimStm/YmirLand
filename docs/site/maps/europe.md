# Europe and São Paulo: national relief and photos

Lidar relief for the Netherlands, France and two German states, and aerial photos for the same places and the city of São Paulo.

## TL;DR

1. Put the rectangle on the place.
2. Choose the matching pair: **AHN** with **PDOK Luchtfoto**, **IGN RGE ALTI** with **IGN BD ORTHO**, **DGM1 NRW** with **NRW DOP**, or **DGM1 Bayern** with **Bayern DOP**.
3. Set **Zoom** to 16.
4. Click **Import area**.

## Dutch lidar relief with AHN {#ahn}

In the Netherlands, Terrarium is almost flat noise: the country has little relief, and 30 m data cannot show dikes, quarries or road embankments. AHN (Actueel Hoogtebestand Nederland) is the national lidar terrain model, 0.5 m, CC0, with no key, served by PDOK.

1. In **Real map**, set **Elevation** to **AHN**.
2. Use **Zoom** 16 or 17. At zoom 16 a pixel is about 1.5 m in Maastricht.
3. Get the area.

AHN is a ground model: under buildings and water it has no data. YmirLand fills each gap from the ground around it and smooths the fill, so a footprint leaves no step. Outside the Netherlands the extract stops with "AHN covers the Netherlands only".

Example: Sint-Pietersberg in Maastricht (1.1 km). At zoom 15 Terrarium shows soft hills between 46 and 103 m. AHN at zoom 16 shows the quarry wall, Fort Sint Pieter, the paths and the banks of the Jeker.

## French relief with IGN RGE ALTI {#ign}

In France, set **Elevation** to **IGN RGE ALTI**: the national terrain model from IGN, 1 m in most of the country and 5 m in parts of the mountains, under Licence Ouverte 2.0, with no key, served by the Géoplateforme. Zoom goes up to 17.

The service reprojects its Lambert-93 grid with nearest-neighbour sampling, so rows and columns repeat, and more so where the model is 5 m. YmirLand detects the repeats, rebuilds the grid between the real lines and smooths it at the scale of the enlargement, so slopes come out without terraces. The same correction applies to any GeoTIFF source that repeats lines. Outside France the extract stops with "IGN RGE ALTI covers France only".

Example: the Chamonix valley side under the Mer de Glace (1.1 km, 1,023 to 1,682 m). Terrarium at zoom 15 shows soft slopes; IGN at zoom 16 shows the streets and buildings of the valley floor, a railway embankment and the folds of the slope.

## German relief with DGM1 NRW {#nrw}

In North Rhine-Westphalia, set **Elevation** to **DGM1 NRW**: the state's 1 m lidar terrain model from Geobasis NRW, under the Data Licence Germany Zero 2.0, with no key. Zoom goes up to 17. Germany has no single national service: each state publishes its own DGM1, so this source covers NRW only. Outside it the service refuses the box and the extract stops with "DGM1 NRW covers North Rhine-Westphalia only".

Example: Drachenfels in the Siebengebirge, above the Rhine (1.1 km, 47 to 324 m). Terrarium at zoom 15 shows two soft hills; DGM1 at zoom 16 shows the cliffs, the old quarries, the vineyard terraces, the forest paths and the railway along the river.

## Bavarian relief with DGM1 Bayern {#bavaria}

In Bavaria, set **Elevation** to **DGM1 Bayern**: the state's 1 m lidar terrain model from the Bayerische Vermessungsverwaltung, under CC BY 4.0, with no key. Zoom goes up to 17. The state publishes it as 1 km tiles in UTM zone 32 (EPSG:25832); YmirLand downloads the tiles that cover the area (at most 25, so 25 km²) and samples them at each pixel. Pick a smaller area or a higher zoom if it asks.

Areas on the border are common in the Alps. Where DGM1 has no data (Austria, Czechia, the neighbouring states), YmirLand fills in from Terrarium and blends the two over 16 pixels on the Bavarian side, so the border leaves no cliff; both sources are then credited. An area with no Bavarian tile at all stops with "DGM1 Bavaria covers Bavaria only".

Example: the Zugspitze summit on the Austrian border (1.1 km, 2,170 to 2,962 m). Terrarium at zoom 15 shows a soft massif; DGM1 at zoom 16 shows the ridges, the gullies and the summit at 2,962 m, with the Austrian side from Terrarium.

## Aerial photos in the Netherlands, France, Germany and São Paulo {#aerial}

Where a national lidar source covers the area, a national aerial photo usually does too. Set **Imagery** to:

- **PDOK Luchtfoto** in the Netherlands (Beeldmateriaal Nederland, CC BY 4.0);
- **IGN BD ORTHO** in France (Licence Ouverte 2.0);
- **NRW DOP** in North Rhine-Westphalia (Geobasis NRW, Data Licence Germany Zero 2.0);
- **Bayern DOP** in Bavaria (DOP40, Bayerische Vermessungsverwaltung, CC BY 4.0);
- **GeoSampa** in the city of São Paulo (2020 orthophoto, Prefeitura de São Paulo, CC BY-SA 4.0). The licence is share-alike: if you publish work made from this photo, credit the city and keep the same licence. The city has no matching lidar source here, so the relief stays with a world source.

All are keyless and go up to image zoom 19 (**Image detail** ×8 at zoom 16), with pixels between 0.1 and 0.6 m. YmirLand asks for one Web Mercator image per tile, like NAIP. Outside the coverage the services return a flat image, and the extract stops with "… covers … only". Pairs that match: AHN with PDOK, IGN RGE ALTI with IGN BD ORTHO, DGM1 NRW with NRW DOP, DGM1 Bayern with Bayern DOP.

On a border the services paint the outside pure white or black. Where a tile has such pixels, YmirLand asks the service for a small transparency mask, so snow and white roofs stay, and fills the outside from Sentinel-2 (EOX), which is then credited too. The fill is coarser (10 m), but the area has no blank patch.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| "… covers … only" | the rectangle is outside the region of that source | choose the pair of the right country |
| Part of the photo is less sharp | past the border the picture comes from Sentinel-2 | move the rectangle away from the border |
| Bavaria asks for a smaller area | it downloads at most 25 tiles of 1 km | choose a smaller **Side (m)** |

## Related

- [Map sources](sources.md)
- [Add your own map source](own-sources.md)
