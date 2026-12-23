# Buildings and streets of a real map

Fill in buildings that are missing from OpenStreetMap, and keep importing when its servers are busy.

## TL;DR

1. In **Real map**, turn on **Include roads and buildings**.
2. Set **Buildings** to **OpenStreetMap + Overture** when the place has few buildings.
3. Leave **Overture Maps** in **If it fails, use**.
4. Click **Import area** and check the count of buildings and streets.

## Fill missing buildings with Overture Maps {#overture}

In many cities OpenStreetMap still lacks buildings. Overture Maps publishes the OSM buildings plus footprints traced from imagery (Google Open Buildings, Microsoft ML Buildings and others), with no key.

1. In **Real map**, turn on **Include roads and buildings** and set **Buildings** to **OpenStreetMap + Overture**.
2. Get the area. YmirLand reads only the Overture tiles the area needs, from the latest release.
3. OSM buildings stay as they are. When Overture has a height, floor count or roof shape for one of them and OSM does not, the tag is filled in. Buildings missing from OSM are added with the id `overture:<GERS id>` and a `source` tag naming the dataset. A footprint more than 30% under an OSM building is skipped, so no building appears twice.

`metadata.json` reports the counts under `overture` (`added`, `enriched`, `skipped`, `release`) and adds the Overture credit. The buildings theme is ODbL 1.0, like OpenStreetMap. If Overture cannot be reached, the extract keeps the OSM buildings and records `overture.unavailable`. Areas are limited to 16 tiles at zoom 14 (any area up to about 7 km across at the equator; tiles shrink toward the poles).

Example: a 450 m block in Goiânia (Brazil) has no buildings in OSM. With Overture it gets 242, and the Unity importer builds them as modular buildings.

## Buildings and roads without Overpass {#overture-source}

The public Overpass servers are often busy (502, 504, or a web page instead of data). Overture Maps publishes the OpenStreetMap features, plus building footprints traced from imagery, as files that YmirLand reads with DuckDB, with no key.

![Real map after Overpass failed: the notice names the source that was used](/images/ui/vectorSources.webp)

1. In **Real map**, turn on **Include roads and buildings**. **Roads and buildings** is the main source and **If it fails, use** is its fallback. The default is **OpenStreetMap · Overpass** with **Overture Maps** in reserve.
2. To change it:
   - set **If it fails, use** to **None** to use only the main source; if it fails, the area comes without roads and buildings;
   - set **Roads and buildings** to **Overture Maps** to ask Overture first; the two sources trade places.
3. **Import area**. If a fallback was used, a notice under **Area ready** says which source failed and which one answered. The choice is remembered on this computer.

OpenStreetMap itself tries more than one server: Overpass, then, with **private.coffee** on, the second Overpass server and, for small areas, the OSM API. With a fallback chosen, a busy server is retried once instead of three times, so the fallback starts sooner, and Overpass gets at most 60 seconds of silence per server and about 90 seconds in all for a large area. Without a fallback each server may take up to 105 seconds.

The first Overture import downloads DuckDB's `httpfs` extension (about 28 MB, once) into the app folder.

From the command line: `ymirland-cli extract-area --south -23.550 --west -46.680 --north -23.532 --east -46.660 --zoom 14 --vectors --vector-sources="osm overture"`. The list is the order; one id alone means no fallback.

`city.json` has the same shape with both sources: buildings and `building:part`, roads with names, bridges, tunnels, layers and surfaces, water, land use, forests and mapped trees. Overture ids are `overture:<GERS id>`. `metadata.json` says which source was used (`sources.vectors`, and the server in `vector_source`), the Overture release and counts (`overture`), and every attempt that failed (`vector_failures`). One result never mixes the two, so no road or building appears twice.

**What Overture does not have:** road lane counts. A road without its own width gets the width of its class, so wide avenues can come out narrower than with OpenStreetMap. In a 2 km area of São Paulo this changed the width of 10% of the road length; buildings, heights, parts, names, bridges and trees matched, and Overture had 6% more buildings.

The release is found automatically. Each area is kept in the download cache for 30 days, and importing it again needs no network. The data is ODbL 1.0, like OpenStreetMap.

## False hills under tall buildings {#bare-ground}

World relief was measured from above, so a block of towers is a hill in it, and its streets climb slopes that do not exist. With roads and buildings on, **Take buildings out of the relief** (on by default) lowers those hills before the city is built.

1. In **Real map**, turn on **Include roads and buildings**.
2. Leave **Take buildings out of the relief** on.
3. **Import area**. **Area ready** says how far the ground went down at most.

It changes only bumps narrower than about 240 m, near buildings of 18 m or more. It applies to **Copernicus** and to **Terrarium** where its survey saw the roofs (SRTM and EU-DEM). National models of the bare ground, and Terrarium where it uses one, as in the United States, stay as they are.

The result is an estimate. In three central areas of São Paulo, compared with the city's official spot heights, the worst false hill went from 34–66 m to 13–23 m. A narrow real hill covered with towers is lowered too: turn the option off there, or use a national source from [Map sources](sources.md).

From the command line: `--bare-ground false` turns it off. `metadata.json` reports the change under `bare_ground`.

## Related

- [Streets, buildings and trees in Unity](../export/unity-city.md)
- [When a map service is down](fallbacks.md)
