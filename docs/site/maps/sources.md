# Map sources

Where the relief, the photo and the streets of a real map come from, how sharp each source is and which places it covers. All sources in the tables work without an account.

## TL;DR

1. Open **Real map** and put the rectangle on the place.
2. Open **Sources and quality**. Sources that do not cover the place say so.
3. Choose the sharpest **Elevation** and **Imagery** that cover it, using the tables below.
4. Keep a fallback in **If it fails, use**.
5. Click **Import area**. The credits are added for you.

## Relief {#relief}

| Source | Covers | Real detail | More |
| --- | --- | --- | --- |
| **Terrarium** (default) | the world | about 30 m, better in some countries | |
| **Copernicus GLO-30 · AWS** | the world | about 30 m, with trees and buildings in the heights | [World](world.md) |
| **USGS 3DEP** | United States | 1 m over most of the country, 10 m elsewhere | [United States](usa.md) |
| **AHN** | Netherlands | 0.5 m | [Europe](europe.md#ahn) |
| **IGN RGE ALTI** | France | 1 m, 5 m in parts of the mountains | [Europe](europe.md#ign) |
| **DGM1 NRW** | North Rhine-Westphalia | 1 m | [Europe](europe.md#nrw) |
| **DGM1 Bayern** | Bavaria | 1 m | [Europe](europe.md#bavaria) |

## Photo {#photo}

| Source | Covers | Size of a pixel |
| --- | --- | --- |
| **Sentinel-2 · EOX** (default) | the world | 10 m |
| **Sentinel-2 · AWS** | the world, recent scenes | 10 m |
| **NAIP** | United States | 0.3 to 1 m |
| **PDOK Luchtfoto**, **IGN BD ORTHO**, **NRW DOP**, **Bayern DOP** | Netherlands, France, North Rhine-Westphalia, Bavaria | 0.1 to 0.6 m |
| **GeoSampa** | city of São Paulo | 0.1 to 0.6 m |

## Streets, buildings and trees {#vectors}

They come from **OpenStreetMap**, with **Overture Maps** in reserve. Overture can also fill in buildings that nobody mapped ([Buildings and streets](buildings.md)).

## Licences {#licences}

Each import writes its sources and credits to `metadata.json` and shows them on the picture. Keep them with your game or map. Google Maps, Mapbox and similar services are not here because their terms forbid storing or exporting the data.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| **does not cover this area** | the source is national | choose another one, or a world source |
| Sharp relief under a blurred photo | the photo is the 10 m one | choose a national photo, and raise **Image detail** |
| A country is missing | nobody added it yet | [add your own source](own-sources.md) |

## Related

- [Your first real map](../guide/first-map.md)
- [When a map service is down](fallbacks.md)
- [Sources with an API key](keys.md)
