# When a map service is down

Map services stop now and then. YmirLand can ask another source by itself and tell you which one answered.

## TL;DR

1. In **Real map**, open **Sources and quality**.
2. Under each source, choose what comes next in **If it fails, use**.
3. Click **Import area** as usual.
4. Read the notice under **Area ready** when a fallback was used.

## Keep importing when a map service is down {#fallbacks}

Relief, image and roads each have a main source and fallbacks. A fallback is asked only when the source before it fails.

1. In **Real map**, under **Sources and quality**, choose **Elevation** and **Imagery**. **If it fails, use** below each one is its fallback. The defaults need no key: **Terrarium** then **Copernicus GLO-30**, and **Sentinel-2 · EOX** then **Sentinel-2 · AWS**.
2. **And then** adds one more. **None** turns the fallbacks off: if the main source fails, the import stops and says why. The choice is remembered on this computer.
3. **Import area**. When a fallback was used, **Area ready** says which source failed and which one answered. Point at the notice to read the reason.

Only sources that can cover the area are offered as fallbacks. If the fallback cannot be as detailed as the image you asked for, the image keeps its size and has less detail.

**Sentinel-2 · AWS** can also be the main image. It reads recent Sentinel-2 scenes (2021 onward) instead of the 2016 mosaic: about 10 m per pixel, with a clear sky and a high sun first. One scene can still have a small cloud, and an area may be at most 1.5 degrees wide. Copernicus as a fallback is a surface model: tree crowns and buildings are part of the heights.

From the command line: `ymirland-cli extract-area ... --elevation terrarium --elevation-fallbacks="copernicus" --imagery eox --imagery-fallbacks=""`. An empty list means no fallback. `metadata.json` names the sources used in `sources` and lists what failed in `elevation_failures` and `imagery_failures`.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The import stopped with an error | the fallbacks are on **None** | choose a source in **If it fails, use** |
| The picture has less detail than before | a fallback answered | read the notice under **Area ready** and import again later |

## Related

- [Map sources](sources.md)
- [Buildings and streets](buildings.md)
