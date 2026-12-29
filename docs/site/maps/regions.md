# Large regions: islands and whole cities

Bring an area of tens of kilometres in pieces, with its roads, and take it to Unity at the detail that was measured.

## TL;DR

1. In **Real map**, put the rectangle around the area and choose **Large region**.
2. Type the distance between samples in **One sample every (m)** and choose what comes **Over the relief**.
3. Read what it takes: download, disk and time.
4. Click **Import region**.
5. Under **Saved regions**, click **Unity**.

## Import a large region {#import}

**Area** brings up to 16 map tiles at once. **Large region** asks for the same data piece by piece and keeps it on disk, so an island of 70 km fits.

1. In **Real map**, find the place and draw the rectangle around it.
2. Under **Sources and quality**, choose **Elevation** and **Imagery**. In the United States, **USGS 3DEP** is the sharpest relief.
3. Choose **Large region**.
4. In **One sample every (m)**, type the distance you need. The app uses the map zoom that gives this or finer.
5. In **Over the relief**, choose **Main roads** for an island or a state, and **Every street** for a city.
6. Check the plan and click **Import region**.

![Plan of a large region](/images/ui/large-region.webp)

The list shows every stage from the start: what waits, what runs with its count and time, what is done and what failed, with the reason.

- **Stopped or failed?** Import again with the same settings. Only the missing pieces are asked for.
- A region has at most 16,640 samples a side.
- **Suggested tiles** aims at tiles of about 1.5 km, a good size for driving, and says when more samples would only smooth.
- The roads come from Overture Maps. The public servers of OpenStreetMap are not for long lists of requests.
- Where the relief source does not reach, such as the open sea, Terrarium fills the piece and the border is faded.

| Example | Settings | Result |
| --- | --- | --- |
| Oahu, 72 km | USGS 3DEP, 20 m, main roads | 4078 × 4078 samples, 1716 km of roads, 6 minutes |
| Honolulu, 20 km | USGS 3DEP, 5 m, every street | 4504 × 4504 samples, 2643 km of streets, 5 minutes |

The time depends on the servers of the day.

## Take it to Unity {#unity}

1. Under **Saved regions**, leave the tiles on **Suggested** or choose others.
2. Click **Unity**. The ZIP is written to `regions/<name>/exports` in the app folder.
3. Extract it and [import the grid](../export/unity-terrain.md). The roads are in `unity/city.json`: import them with [Import Road Splines](../export/unity-city.md).

The [land classes](land-classes.md) go along. When the map has few streets for the built land of the area, the page says so.

In Unity, the [Terrain Builder](../export/unity-builder.md) paints the ground, and [scenes that load by distance](../export/unity-streaming.md) keep a very large region light.

The tiles come straight from the measured samples. To change the terrain with nodes, open the region in a project instead: it arrives with up to 1025 samples a side.

## From the command line {#cli}

```
ymirland-cli plan-region --south 21.2 --west -158.32 --north 21.75 --east -157.62 --spacing 20 --elevation usgs3dep
ymirland-cli import-region --south 21.2 --west -158.32 --north 21.75 --east -157.62 --spacing 20 --elevation usgs3dep --name Oahu
ymirland-cli list-regions
ymirland-cli export-region oahu-1a2b3c4d5e --tiles 16 --tile-resolution 257
```

The same stages are written to the error output while the command works. An agent connected over MCP by stdio gets them as progress notifications when it asks for them.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| **Incomplete**, with "Bad Gateway" or a timeout | the map server failed on some pieces | click **Continue** a little later |
| "… samples a side are too many" | the area is too large for that distance | type a larger distance or draw a smaller area |
| "… cells of vectors are too many" | streets of a whole country | choose **Main roads** or **Nothing** |
| A warning about the scale | the area spans many degrees from north to south, and a flat map has one scale | split it into smaller regions |
| White peaks or a grey sea | clouds in the Sentinel-2 picture | choose another **Imagery** source |

## Related

- [Map sources](sources.md)
- [United States: USGS and NAIP](usa.md)
- [Unity terrain](../export/unity-terrain.md)
