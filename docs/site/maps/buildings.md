# Buildings and streets of a real map

Fill in buildings that are missing from OpenStreetMap, and keep importing when its servers are busy.

## TL;DR

1. In **Real map**, turn on **Include roads and buildings**.
2. Set **Buildings** to **OpenStreetMap + Overture** when the place has few buildings.
3. Leave **Overture Maps** in **If it fails, use**.
4. Click **Import area** and check the count of buildings and streets.

## Fill missing buildings with Overture Maps {#overture}

In many cities OpenStreetMap still lacks buildings. Overture Maps adds buildings traced from photos (Google Open Buildings, Microsoft ML Buildings and others), with no key.

1. In **Real map**, turn on **Include roads and buildings**.
2. Set **Buildings** to **OpenStreetMap + Overture**.
3. Click **Import area**.
4. Turn on **Overlay vectors**. The new buildings are there beside the old ones.

- The buildings of OpenStreetMap stay as they are. If one has no height, number of floors or roof shape and Overture has it, YmirLand fills it in.
- A traced building that is more than 30% under an existing one is left out, so nothing appears twice.
- If Overture does not answer, you keep the buildings of OpenStreetMap.
- An area can have up to 16 tiles at zoom 14, about 7 km across at the equator.

Example: a block of 450 m in Goiânia, Brazil, has no buildings in OpenStreetMap. With Overture it gets 242. The counts of each import are in `metadata.json`, under `overture`.

## Buildings and roads when a server is busy {#overture-source}

The public servers of OpenStreetMap are often busy. YmirLand then reads the same streets and buildings from Overture Maps, with no key.

1. In **Real map**, turn on **Include roads and buildings**.
2. Choose the main source in **Roads and buildings**. The default is **OpenStreetMap · Overpass**.
3. Choose the second one in **If it fails, use**. The default is **Overture Maps**, and **None** turns it off.
4. Click **Import area**.
5. Read the notice under **Area ready**. If the second source was used, it says which one failed.

![Real map after Overpass failed: the notice names the source that was used](/images/ui/vectorSources.webp)

YmirLand remembers the choice on this computer. One import never mixes the two sources, so nothing appears twice.

| | OpenStreetMap | Overture Maps |
| --- | --- | --- |
| Streets | with the number of lanes | without it, so wide avenues can come out narrower |
| Buildings | what people mapped | the same, plus buildings traced from photos |
| First use | nothing to download | downloads about 28 MB, once |
| Licence | ODbL 1.0 | ODbL 1.0 |

### Waiting times {#timeouts}

- With a second source, a busy server is tried again once. A large area waits up to about 90 seconds before the change.
- Without one, each server is tried three times and can take up to 105 seconds.
- With **private.coffee** on, YmirLand also tries a second Overpass server and, for small areas, the OpenStreetMap API.
- An imported area stays in the download cache for 30 days, so importing it again needs no network.

### From the command line {#sources-cli}

```sh
ymirland-cli extract-area --south -23.550 --west -46.680 --north -23.532 --east -46.660 --zoom 14 --vectors --vector-sources="osm overture"
```

The list is the order. One name alone means no second source. In the ZIP, `metadata.json` says which source and server were used (`sources.vectors`, `vector_source`), the Overture release (`overture`) and every attempt that failed (`vector_failures`).

## False hills under tall buildings {#bare-ground}

World relief was measured from above, so a block of towers is a hill in it, and its streets climb slopes that do not exist. With roads and buildings on, **Take buildings out of the relief** (on by default) lowers those hills before the city is built.

1. In **Real map**, turn on **Include roads and buildings**.
2. Leave **Take buildings out of the relief** on.
3. **Import area**. **Area ready** says how far the ground went down at most.

It changes only bumps narrower than about 240 m, near buildings of 18 m or more. It applies to **Copernicus** and to **Terrarium** where its survey saw the roofs (SRTM and EU-DEM). National models of the bare ground, and Terrarium where it uses one, as in the United States, stay as they are.

The result is an estimate. In three central areas of São Paulo, compared with the city's official spot heights, the worst false hill went from 34–66 m to 13–23 m. A narrow real hill covered with towers is lowered too: turn the option off there, or use a national source from [Map sources](sources.md).

From the command line: `--bare-ground false` turns it off. `metadata.json` reports the change under `bare_ground`.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The area came without streets | every server was busy, and no fallback was chosen | set **If it fails, use** to **Overture Maps** and import again |
| Few buildings | OpenStreetMap does not have them there | set **Buildings** to **OpenStreetMap + Overture** |
| A real hill got lower | it is narrow and covered with towers | turn off **Take buildings out of the relief** |

## Related

- [Streets, buildings and trees in Unity](../export/unity-city.md)
- [When a map service is down](fallbacks.md)
