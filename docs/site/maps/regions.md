# Large regions: islands, cities and countries

Bring an island, a city or a whole country in pieces, with its roads, and take it to Unity at the detail that was measured.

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
5. In **Over the relief**, choose how many roads come: see [Choose the roads](#roads).
6. Check the plan and click **Import region**.

![Plan of a large region](/images/ui/large-region.webp)

The list shows every stage from the start: what waits, what runs with its count and time, what is done and what failed, with the reason.

- **Stopped or failed?** Import again with the same settings. Only the missing pieces are asked for.
- A region has at most 65,537 samples a side. At that size a country of 1,600 km has one sample every 25 m, and Terrarium measured one about every 30 m.
- Relief and pictures stay compressed on disk: see [What a region takes on disk](#disk). The plan compares the size with the free disk.
- **Suggested tiles** aims at tiles of about 1.5 km, a good size for driving, and says when more samples would only smooth.
- The roads come from Overture Maps. The public servers of OpenStreetMap are not for long lists of requests.
- Where the relief source does not reach, such as the open sea, Terrarium fills the piece and the border is faded.

| Example | Settings | Result |
| --- | --- | --- |
| Oahu, 72 km | USGS 3DEP, 20 m, main roads | 4078 × 4078 samples, 1716 km of roads, 6 minutes |
| Honolulu, 20 km | USGS 3DEP, 5 m, every street | 4504 × 4504 samples, 2643 km of streets, 5 minutes |

The time depends on the servers of the day.

## Choose the roads {#roads}

Fewer roads download and import into Unity faster. **Over the relief** goes from nothing to everything:

| Option | What comes | Good for |
| --- | --- | --- |
| **Nothing** | only relief and picture | landscapes |
| **Highways only** | motorways and trunk roads | a country |
| **Highways and main avenues** | also primary roads | a state |
| **Main roads** | also secondary and tertiary roads | an island or a state |
| **Streets, without service ways** | every street, without alleys, driveways and car park aisles | a city |
| **Every street** | service ways too | a city, in full |
| **Streets, buildings, water and land use** | the whole map | up to about 0.8° × 0.8° |

**Narrowest road (m)** leaves narrower roads out. Most roads have no width on the map: it is guessed from the lanes or the kind of road.

## Many road requests {#requests}

Roads are asked for in squares. **Road requests** in the plan says how many. Above 64 the page asks before it starts, with the number of requests and the expected time.

- The roads come from a public server. It may slow down, limit or refuse so many requests.
- **Go on** starts the import. What has arrived is kept, so you can stop and continue later.
- Squares that are only sea are skipped, so an island country takes fewer requests than the plan says.

## Set the download speed {#speed}

With **Large region** chosen, **Download speed** is at the left, under the coordinates.

| Field | Usual | Most | What it does |
| --- | --- | --- | --- |
| **Requests at once** | 5 | 50 | pieces of relief, picture and roads asked for at the same time |
| **Tries for each piece** | 3 | 20 | times a piece is asked for before it counts as failed |

- More requests at once can return more errors. More tries can lead the provider of the satellite data to block your IP for a while.
- Relief came three times faster with 20 at once than with 5, and no faster with 50. Roads never go above 12 at once, because each request needs memory.
- Not in a hurry, or getting errors? Lower **Requests at once**. **Back to the default** brings the usual numbers back.
- The app keeps your choice, and the plan shows the new time.

## The scale of a country {#scale}

The Earth is round, and no flat map keeps every distance. A small region uses the usual web map, exact in the middle. When that would be off by more than 1%, the region gets a flat map of its own, drawn around it, and roads, relief and picture follow it.

The plan warns when distances are still off by 0.5% or more. All of Japan stays below 0.4%.

## What a region takes on disk {#disk}

A region keeps the pictures as the service sent them, and each height as the difference to the ones around it. All of Japan, with one sample every 30 m, downloads up to 10 GB and keeps about 2 GB.

| Part | On disk, for a million samples | Loss |
| --- | --- | --- |
| Heights of the region | about 0.6 MB | none with Terrarium; at most half a millimetre with finer sources |
| Picture of the region | about 0.2 to 0.4 MB | none when the pieces come whole; otherwise JPEG at quality 95 |
| Heights in the Unity package | about 0.5 MB | none beyond the 16 bits of a Unity terrain |
| Pictures in the Unity package | about 0.4 MB | JPEG at quality 95 |

- Mountains take more, plains and sea take less.
- In Unity, tiles that are only open sea have an eighth of the samples a side. Change one with a tool of YmirLand and it gets all its samples back.
- Regions imported before still open and export as they are. Import again to make one smaller.
- A new export needs the Unity package that comes inside it. The new package also reads old exports.

## Take it to Unity {#unity}

1. Under **Saved regions**, leave the tiles on **Suggested** or choose others.
2. Click **Unity**. The ZIP is written to `regions/<name>/exports` in the app folder.
3. Extract it and import it with the Terrain Builder: see [Step 2: import the place into Unity](../real-place/import.md). The roads are in `unity/city.json`.

If you use Arcade Road Builder, a region whose roads need more memory in Unity than this computer has says so, and [Memory for large maps](../about/arcade-road-builder.md#memory) shows how to import in parts.

The [land classes](land-classes.md) go along. When the map has few streets for the built land of the area, the page says so.

A whole country is heavy in the editor: follow [Giant maps](giant-maps.md), step by step. All of Japan at 30 m, 16 × 16 terrains of 4097 samples with the main roads, measured:

| Step | Time | Project size |
| --- | --- | --- |
| Import the grid | 7 min 30 s | 5.4 GB |
| Import 464,384 road stretches, joined into 467 objects | 5 min 20 s | 1.2 GB |

Unity used up to 33 GB of memory with the whole scene open. With less memory, bring a smaller area, a larger **One sample every (m)** or fewer roads.

In Unity, the [Terrain Builder](../export/unity-builder.md) paints the ground, and [scenes that load by distance](../export/unity-streaming.md) keep a very large region light.

The tiles come straight from the measured samples. To change the terrain with nodes, open the region in a project instead: it arrives with up to 1025 samples a side.

## From the command line {#cli}

```
ymirland-cli plan-region --south 21.2 --west -158.32 --north 21.75 --east -157.62 --spacing 20 --elevation usgs3dep
ymirland-cli import-region --south 21.2 --west -158.32 --north 21.75 --east -157.62 --spacing 20 --elevation usgs3dep --name Oahu
ymirland-cli import-region --south 31 --west 129.5 --north 45.6 --east 146 --spacing 50 --content highways --confirmed --name Japan
ymirland-cli list-regions
ymirland-cli export-region oahu-1a2b3c4d5e --tiles 16 --tile-resolution 257
```

`--content` takes `none`, `highways`, `arterials`, `main_roads`, `streets`, `roads` or `everything`, and `--min-road-width` leaves narrow roads out. Above 64 road requests the command stops and says how many there are: add `--confirmed` to go on. `--at-once` and `--tries` set the [download speed](#speed).

The same stages are written to the error output while the command works. An agent connected over MCP by stdio gets them as progress notifications when it asks for them.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| **Incomplete**, with "Bad Gateway" or a timeout | the map server failed on some pieces | click **Continue** a little later, or lower [**Requests at once**](#speed) |
| "… samples a side are too many" | the area is too large for that distance | type a larger distance or draw a smaller area |
| "Many road requests" | streets of a whole state or country | choose fewer roads, or **Go on** and let it work |
| Roads stop with a timeout | the server is slow or limits the requests | click **Continue** later: what arrived is kept |
| A warning about the scale | the area is thousands of kilometres wide, and a flat map has one scale | split it into smaller regions |
| White peaks or a grey sea | clouds in the Sentinel-2 picture | choose another **Imagery** source |

## Related

- [A real place in Unity, step by step](../real-place/index.md)
- [Map sizes: side, area and scale](sizes.md)
- [Giant maps: a whole country, step by step](giant-maps.md)
- [Map sources](sources.md)
- [United States: USGS and NAIP](usa.md)
- [Unity terrain](../export/unity-terrain.md)
