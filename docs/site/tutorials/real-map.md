# A real place as terrain

Import Telluride, a town between mountains in Colorado, with measured relief, an aerial photo, streets and buildings, and give it a winter with nodes.

[![Watch the video](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/map-en.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/map-en.mp4)

## TL;DR

1. Open **Real map**, type `Telluride, Colorado`, press Enter and click the result.
2. Set **Side (m)** to 4000.
3. Choose **USGS 3DEP** for **Elevation** and **NAIP** for **Imagery**.
4. Turn on **Include roads and buildings**.
5. Click **Import area** and wait for **Area ready**.
6. Click **New project**, add **Snowfield** and lay its colour over the photo.

## What you will make {#result}

![Telluride in the app: relief, aerial photo and nodes](/images/ui/tutorial-map.webp)

## Choose the area and the sources {#area}

1. Click **Real map** at the top, search for the place and click the result.
2. Set **Side (m)** to 4000. The rectangle covers 4 × 4 km. Drag it, or its corners, to change it.
3. Under **Sources and quality**, choose **USGS 3DEP** in **Elevation** and **NAIP** in **Imagery**. Both cover the United States, are in the public domain and need no key. For other countries see [Sources](../maps/sources.md).
4. Turn on **Include roads and buildings**: they come from OpenStreetMap.

**Trees seen in the photo** needs photo pixels of 1 m or less, so it finds nothing in an area this wide. Use it in areas of about 1 km, as in [From the map to Unity](map-to-unity.md).

## Import and check {#import}

1. Click **Import area**. It takes from seconds to a few minutes, depending on the services.
2. Look at the picture. Blue marks buildings and water, gold marks streets, green marks land use.
3. Click **3D** to see the relief at its real scale.

## Work on it {#nodes}

1. Click **New project** and confirm the name. The area becomes nodes: the height, the photo and a **Surface**.
2. Add **Snowfield** on the height, at 60, with **Snow line** at 45. Under its maps, click **Snow**: the mask of where the snow lies.
3. Add **Satellite colour** on the **Snowfield**, at 15, with the ice cap palette.
4. Add a **Texture layer**: the photo in **A**, the snow colour in **B** and the **Snow** mask in **Mask**.
5. In **Surface**, connect **Snowfield** to **A** and the **Texture layer** to **B**.

The credits of the sources stay on the picture, in the project and in every export. Keep them when you publish.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| "USGS 3DEP covers the United States only" | the area is in another country | choose a source for that country, or **Terrarium** |
| No trees | the photo is too coarse for single crowns | choose a smaller area, or a larger **Image detail** |
| The import stopped | a service did not answer | import again; what was already downloaded is kept |

## Related

- [Your first real map](../guide/first-map.md)
- [From the map to Unity](map-to-unity.md)
- [United States](../maps/usa.md)
