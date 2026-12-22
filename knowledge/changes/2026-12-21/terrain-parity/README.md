# Gentler default relief and editor/Unity parity

Default procedural relief is gentler and the editor shows what the engines receive.

- `persistence(roughness)` = 0.30 + 0.0025 × roughness (0.45 at the default 60). Below 0.5, slopes ease at finer scales, as in natural terrain. Before, 0.6 made every finer octave steeper.
- Octaves stop once a feature would span fewer than four samples, so there are no single-sample spikes. Ridges and Noise world cells start at two lattice cells per cell width (about 1 km features at 2048 m), not four.
- Default peak elevation is 600 m, not 1600 m. In a 2048 m world cell, median slope goes from about 81° to 37°.
- A real-map area records its true width (`width_m`, from Web Mercator pixel size at the centre latitude) on its height-file node. `ground_width` makes the preview and every export use it. The selection is squared in Web Mercator before the request, so it is square in metres and is not stretched.
- Overpass requests now include `building:part`, `leisure`, `railway`, `bridge`, `man_made` and `barrier` (`overpass_query`).
- Height previews receive the export's base colour (`albedo`, the same `colorYL` transform as base-color.png and the Unity tiles), and the default preview quality is 513 samples.

Check: `python -m pytest`, then `python scripts/world_grid.py` (fixture without procedural detail), Unity batch `WorldGridCheck.Run` and `WorldGridCheck.Compare` (now lit like the preview), `node scripts/docs_screenshots.mjs --world`. See out/visual/worldCompare.png. Heights and colours match. Remaining differences come from each renderer's shading.
