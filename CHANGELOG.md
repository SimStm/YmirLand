# Changelog

## 0.1.0 — Unreleased

- [Ground textures](knowledge/changes/2026-12-25/ground-textures/README.md): the Unity package has its own terrain shader and seven ground textures, placed by the colours and slopes of the imported terrain.
- [Street looks](knowledge/changes/2026-12-25/street-looks/README.md): with Arcade Road Builder, imported streets get sidewalks, lamps, traffic lights and the marks of their country.
- [Building colliders](knowledge/changes/2026-12-23/building-colliders/README.md): imported buildings are solid around the players, everywhere or never; scripts and servers say who the players are.
- [False hills under tall buildings](knowledge/changes/2026-12-23/bare-ground/README.md): extracts with buildings lower the hills that towers leave in world relief; `bare_ground` turns it off.
- [Realistic landscapes](knowledge/changes/2026-12-23/realistic-examples/README.md): softer alps, snowy peaks, glacier, river canyon, volcano and badlands as templates, new mountain and canyon tutorials, and pictures of the docs in English only.
- [Documentation by task, tutorial videos and new pictures](knowledge/changes/2026-12-23/docs-tutorials/README.md): 41 pages in English and Portuguese, six timelapse tutorials with subtitles, and the building modules inside the Unity package.
- [Terrain depth](knowledge/changes/2026-12-23/terrain-depth/README.md): rockfall, wind-blown sand, meandering rivers and plant succession; a denser 3D view with bounced light, valley fog and a walking camera; simulations on the graphics card; terrains up to 8193; EXR, 32-bit TIFF and GLB exports.
- Natural landforms, resting slopes and an ice sheet: Mountain, Ridges, Volcano, Canyon and Archipelago can start with connected valleys; Rockslide, Glacial valleys and Rock slabs gain a new kind each; four starting templates erode with Open valleys.
- [Open valleys, deep snow and rock nodes](knowledge/changes/2026-12-22/open-valleys-rock/README.md): River erosion opens clean valleys and fills basins, Snowfield can bury the relief, and Rock layers, Rock slabs, Fractures, Glacial valleys and Ramp are new.
- Scree slopes and filled valleys: Rockslide can leave debris at the angle of repose below sharp crests, and River erosion can level valley floors.
- [Guessed road widths respect the buildings](knowledge/changes/2026-12-22/fitted-roads/README.md) in extracted cities.
- [Roads by Arcade Road Builder when it is installed](knowledge/changes/2026-12-22/arcade-roads/README.md): Import Road Splines builds its network, with intersections and bridges; without the asset nothing changes.
- [Stations, platforms and unbuilt roads are no longer drawn as roads](knowledge/changes/2026-12-22/not-roads/README.md) in extracted cities.
- [One giant building no longer stops a city import](knowledge/changes/2026-12-22/giant-buildings/README.md): above 5,000 window modules a building gets painted windows and the rest of the city imports normally.
- [Distant level of detail for modular buildings in Unity](knowledge/changes/2026-12-22/building-lods/README.md): beyond about 150 m a building is its plain mass with the windows drawn on the walls, lit ones included.
- [Lighter city imports in Unity](knowledge/changes/2026-12-22/lighter-cities/README.md): a dense 2 km district goes from a 25 GB mesh file to 2.4 GB and its buildings take less than half the time to build; hidden faces and walls against a neighbour are not built.
- [Relief and image fallbacks, your own map sources](knowledge/changes/2026-12-22/map-fallbacks-own-sources/README.md): Elevation and Imagery fall back to another keyless source when one is down; recent Sentinel-2 scenes as a new image source; add any public XYZ or WMS service, with its credit.
- [Editor redesign, welcome window and real map area](knowledge/changes/2026-12-22/editor-redesign/README.md): two areas, separate 3D, 2D and node panels, a Graph first layout, views that follow or stay, a Display card, node insertion by name, and a map with a box to drag.
- [Satellite colours, river erosion and snow](knowledge/changes/2026-12-22/surface-erosion-snow/README.md): 40 measured colour ramps, texture layers by altitude and slope, weathering, connected valleys, avalanches, and maps taken from the same simulation.
- [Pictures of the terrain, and Explorer previews](knowledge/changes/2026-12-22/thumbnails-explorer/README.md): each save keeps a 3D and a map picture beside and inside the project file; the Windows installer adds the file type and its thumbnail.
- [Height files from other terrain tools](knowledge/changes/2026-12-22/height-files/README.md): Terragen, Esri ASCII, SRTM, TIFF, raw and 16-bit PNG grids, dropped on the graph.
- [São Paulo aerial photo, roofs without shade](knowledge/changes/2026-12-22/sao-paulo-photos/README.md): GeoSampa's 2020 orthophoto as an image source, roof colours read only from sunlit pixels, large sharp photos fit the graph limit, and `city.json` credits every source.
- [Trees with an impostor keep their height](knowledge/changes/2026-12-21/impostor-trees/README.md): Unity sizes a tree by its first LOD, so AskrGarden prefabs with an impostor are no longer planted 25% too small.
- [Trees seen in the aerial photo](knowledge/changes/2026-12-21/photo-trees/README.md): optional `photo_trees` places a tree on each crown visible in a high-resolution photo, where the map has almost none.
- [Roof colours](knowledge/changes/2026-12-21/roof-colours/README.md): Unity roofs take their colour from the aerial photo where a high-resolution one exists, and varied quiet tones elsewhere.
- [Ordered vector sources with fallbacks](knowledge/changes/2026-12-21/vector-fallbacks/README.md): Roads and buildings has a main source and optional fallbacks; the default is now Overpass with Overture in reserve. `vector_sources` (a list) replaces `vector_source`.
- [Map tiles and project pictures](knowledge/changes/2026-12-21/map-and-thumbnails/README.md): server routes for a world image to choose an area on, and a small picture per project for the recent list.
- [Progress, cancel and source coverage](knowledge/changes/2026-12-21/extract-tasks/README.md): the server reports the stage of an area extract and can cancel it; `area_sources` says which elevation and image sources can cover an area.
- [Direction, lanes, speed and traffic points](knowledge/changes/2026-12-21/road-traffic-data/README.md): `city.json` roads carry one-way direction, lanes per side, speed limit, name and roundabouts; `road_points` lists signals, crossings and signs.
- [Faster entrances, real source credits](knowledge/changes/2026-12-21/entrances-and-credits/README.md): street-facing doors 10 times faster to find on dense areas; the view credits the sources actually used.
- [Overture without Overpass and Copernicus DEM](knowledge/changes/2026-12-21/overture-duckdb-copernicus/README.md): Roads and buildings can come from Overture Maps through DuckDB (first or alone; Overpass stays the default), and Copernicus DEM GLO-30 from AWS is a new keyless Elevation; both cached per area.
- [Facades for untyped buildings, concrete pavements](knowledge/changes/2026-12-21/guessed-facades/README.md): Unity picks a style by size and a stable wall colour when the map only says building=yes; footways and steps are concrete.
- [Trails and buildings on steep sites](knowledge/changes/2026-12-21/steep-sites/README.md): Unity trails use dirt or gravel, buildings stand on foundations instead of sinking into slopes, more road classes have their own default width, and the terrain under streets is levelled (optional).
- [Desktop release pipeline](knowledge/changes/2026-12-21/desktop-release/README.md): PyInstaller `ymirland` + `ymirland-cli`, Inno Setup / .dmg installers, add-to-PATH scripts, `scripts/release.py` and a hand-started release workflow (ported from AskrGarden).
- [Native folder dialog](knowledge/changes/2026-12-21/native-folder-dialog/README.md): Preferences picks the app folder and linked app folders with the system's own dialog (typed path as fallback).
- [Bounded download cache](knowledge/changes/2026-12-21/download-cache/README.md): the geography cache stays under 2 GB (oldest out) and can be seen and cleared in Preferences, the CLI and MCP.
- [Parallel tile downloads](knowledge/changes/2026-12-21/parallel-downloads/README.md): up to 6 tiles at once (Overpass and Nominatim still one at a time); Bavaria with photo ×4 from 80 s to 21 s.
- [UI smoke test](knowledge/changes/2026-12-21/ui-smoke-test/README.md): headless browser test of the shell (menus, dialogs, theme, language, panels, context menus, no page errors) inside pytest.
- [Bavarian aerial photos](knowledge/changes/2026-12-21/bavaria-orthophotos/README.md): Bayern DOP40 without a key; every WMS photo source now fills past its border from Sentinel-2 using the service's transparency mask.
- [DGM1 Bavaria elevation](knowledge/changes/2026-12-21/bavaria-elevation/README.md): keyless 1 m relief for Bavaria from 1 km UTM tiles, Terrarium past the border; GeoTIFF GDAL_NODATA honoured.
- [Keyless national aerial photos](knowledge/changes/2026-12-21/national-orthophotos/README.md): PDOK, IGN BD ORTHO and NRW DOP next to NAIP; retry on TLS errors.

- [DGM1 NRW elevation, and Overture roads measured](knowledge/changes/2026-12-21/nrw-elevation/README.md): keyless 1 m relief for North Rhine-Westphalia; Overture roads left as low priority (97–99.9% OSM).

- [IGN RGE ALTI elevation and one path for keyless lidar sources](knowledge/changes/2026-12-21/ign-elevation/README.md): French relief at 1–5 m, repeated-line correction for reprojected GeoTIFFs.

- [AHN elevation and gap filling for GeoTIFF sources](knowledge/changes/2026-12-21/ahn-elevation/README.md): keyless Dutch lidar relief at 0.5 m, push-pull fill under buildings and water.

- [Area photos export at their own resolution](knowledge/changes/2026-12-21/native-photo-export/README.md): base-color.png and Unity tile colours keep NAIP/MapTiler detail above the terrain size.

- [USGS 3DEP elevation, NAIP imagery and per-source zoom limits](knowledge/changes/2026-12-21/usgs-elevation/README.md): keyless US lidar relief up to zoom 17 and 0.3–1 m aerial photos, JPEG area photos, retry on reset connections.

- [Heights from the footprint for untagged buildings](knowledge/changes/2026-12-21/footprint-heights/README.md).

- [Curved roads and larger real areas](knowledge/changes/2026-12-21/curved-roads/README.md): Catmull-Rom road curves, Overpass budget and back-off for districts, square pixel frames.

- [Facade and roof finishes from material and colour tags](knowledge/changes/2026-12-21/facade-finishes/README.md).

- [Overture Maps buildings merged with OSM](knowledge/changes/2026-12-21/overture-buildings/README.md): keyless PMTiles reader, GERS-based enrichment and gap filling.

- [Roof valleys where split roofs meet](knowledge/changes/2026-12-21/roof-valleys/README.md).

- [Lit windows at night](knowledge/changes/2026-12-21/lit-windows/README.md): a stable, warm emissive share of window interiors in modular buildings.

- [Pitched roofs on near-rectangular and L/T/U footprints (roof_frame, roof_frames)](knowledge/changes/2026-12-21/roof-frame/README.md).

- [Transparent window glass with recessed openings in the city kit](knowledge/changes/2026-12-21/glass/README.md).

- [Tree leaf classes, tree rows and per-class Unity models](knowledge/changes/2026-12-21/tree-species/README.md).

- [API key manager and optional MapTiler, OpenTopography and OpenRouter sources](knowledge/changes/2026-12-21/api-keys/README.md).

- [Real-area city import with the OSM API fallback and matte Unity terrain colour](knowledge/changes/2026-12-21/real-area/README.md).

- [Optional forest planting for OSM extracts and Unity](knowledge/changes/2026-12-21/city/README.md).

- [PBR materials for modular facades and roofs](knowledge/changes/2026-12-21/city/README.md).

- [Street-facing entrances and three roof profiles](knowledge/changes/2026-12-21/city/README.md).

- [Unity modular facade assembly](knowledge/changes/2026-12-21/city/README.md).

- [Plant linked AskrGarden models at mapped tree points](knowledge/changes/2026-12-21/city/README.md).

- [Unity road splines and terrain-following pavement](knowledge/changes/2026-12-21/city/README.md).

- [City v1 vector overlay and Unity building importer](knowledge/changes/2026-12-21/city/README.md).

- [Distance-based preview detail](knowledge/changes/2026-12-21/distance/README.md).

- [Full-grid lighting, erosion maps and alluvial terrain material](knowledge/changes/2026-12-21/lighting/README.md).

- [Gentler default relief, real-area width and editor/Unity parity](knowledge/changes/2026-12-21/terrain-parity/README.md).

- [True-scale 3D preview matching exported metres](knowledge/changes/2026-12-21/true-scale-preview/README.md).

- [Continuous procedural world cells and Unity grid joining](knowledge/changes/2026-12-21/world/README.md).

- [Portable terrain collections and cancellable layer processing](knowledge/changes/2026-12-21/library/README.md).

- [Cliff displacement and full-resolution PLY](knowledge/changes/2026-12-21/cliff/README.md).

- [Tiled 2K to 8K previews and PNG capture](knowledge/changes/2026-12-21/photo/README.md).

- [Save and resume hydraulic simulations](knowledge/changes/2026-12-21/erosion-checkpoints/README.md).

- [Declarative graph extensions, optional panels and SDK v1](knowledge/changes/2026-12-21/extensions/README.md).

- [Streamed Unity grid refinement](knowledge/changes/2026-12-21/streamed-tiles/README.md).

- [Unity terrain grids and MIT importer package](knowledge/changes/2026-12-21/unity-tiles/README.md).

- [Peak memory estimates and isolated export measurements](knowledge/changes/2026-12-21/build-memory/README.md).

- [Glaciers, drifting floes and Polar preset](knowledge/changes/2026-12-21/polar/README.md).

- [Unreal Landscape and Houdini terrain bundles](knowledge/changes/2026-12-21/engine-bridges/README.md).

- [Revision history, queued builds and diagnostics](knowledge/changes/2026-12-21/history/README.md).

- [Groups, portals, repeated stacks, relief transfer and linear palettes](knowledge/changes/2026-12-21/graph-groups/README.md).

- [OBJ import, adaptive mesh export and USDA](knowledge/changes/2026-12-21/terrain-mesh/README.md).

- [Simulation nodes, shared expressions and local grid controls](knowledge/changes/2026-12-21/simulations/README.md).

- React Flow terrain graph, inspector, typed masks and textures, drawing, adjustable previews, regional ZIP builds and [verification notes](knowledge/references/README.md).

- [Initial local editor](knowledge/changes/2026-12-20/initial-app/README.md) with terrain synthesis and geographic extracts.
