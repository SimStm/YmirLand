# Limitations

What YmirLand does not do, so you know before you plan around it. Keep this page honest as the app grows.

## TL;DR

1. YmirLand runs on your computer, and its programs are not signed yet.
2. It makes terrain to look at and play on, not surveys or forecasts.
3. In Unity it builds simple streets and modular buildings.
4. Read the part about the engine you use before planning a project.

## Local only {#local}

The page server listens on `127.0.0.1` only. The MCP server over HTTP listens on `127.0.0.1` by default; to listen on
another address it requires a token (`--token`), and it still has no TLS: put it behind a proxy you trust.

## One window per app folder {#one-window}

Two windows (or a window and a command) that save the same project at the same time do not merge their changes: the
last save wins. Projects are plain files, so keep them in Git or another backup if they matter.

## Other Forge apps {#apps}

YmirLand calls other Forge apps as separate programs. An app that does not answer `manifest` yet (the Forge app
contract) is still found and can be called with raw arguments (`argv`), but its features are not listed
([Other Forge apps](apps/index.md)).

## Terrain {#example}

- A graph holds up to 64 nodes and computes up to 8193 × 8193 heights.
- A height grid has one height per point. Overhangs exist only in the exported meshes, and caves are not possible.
- The simulations are made to look right. They do not predict how a real place will erode.

## Real maps {#maps}

- **Area** covers at most 16 tiles and, with streets and buildings, 0.1° per side. [Large region](maps/regions.md) goes up to 65,537 samples a side; buildings are for up to about 0.8° × 0.8°, and streets need a source that answers.
- No flat map keeps every distance. A wide region gets a map of its own, which keeps all of Japan within 0.4%; an area of thousands of kilometres is off by more, and the app says by how much.
- What is missing from the map is missing in the result. Heights of buildings are often estimated.
- [Land classes](maps/land-classes.md) are from 2021, in squares of 10 m, and do not reach the poles.
- Map services can be slow or stop. [Fallbacks](maps/fallbacks.md) help, but the import needs the internet.

## Unity, Unreal and Houdini {#engines}

- The Unity package builds simple road meshes and modular buildings. It has no lanes, real crossings, bridges, tunnels, traffic or water ([what it builds](export/unity-city.md#what)).
- The ground follows a street only as finely as its samples. On an island at one sample each 13 m, tight bends one above the other can leave short pieces of a street in a slope.
- The Unreal and Houdini paths have local tests but were not checked inside those programs yet.
- For the roads of a whole country, use the simple roads of the YmirLand package. One road network of Arcade Road Builder suits a city: 800 km from its middle, positions have steps of 6 cm.
- [Streaming](export/unity-streaming.md) works on terrains imported with simple roads. A road network of Arcade Road Builder cannot be split into tiles yet, and it was not tested on consoles or phones.

## Programs without a signature {#release}

The downloads are not signed: Windows and macOS ask before the first start ([Install](guide/install.md#installer)). On macOS there is a build for Apple Silicon only, and on Linux only a zip. The app does not update itself.

## Related

- [Troubleshooting](help/troubleshooting.md)
- [Streets, buildings and trees in Unity](export/unity-city.md)
