# Changelog

## Unreleased

- Unity: the Terrain Builder imports a whole world in one go: terrain, roads, buildings and trees, and splits it into tiles at the end if you want. A cancelled import goes on with what is missing. ([worlds-in-terrain-builder](knowledge/changes/2026-12-31/worlds-in-terrain-builder/README.md))
- Unity: a world split into tiles opens again for editing, whole or only the tiles you select on the map, with the roads of Arcade Road Builder that were imported in parts. The window says which tiles are older than your changes, and **Update Tiles** makes only those again. Worlds split by 1.2.1 or earlier keep working.
- Unity: **Trees** takes as many prefabs as you want, dragged in one go or as a folder. Each has a type (**Broadleaved**, **Needleleaved**, **Palm** or **Any**) and how often it is used among those of its type. ([tree-models](knowledge/changes/2026-12-31/tree-models/README.md))
- Unity: fixed the painted ground of a split world, which lost the colours of the map far away. A world painted before needs **Paint All** and **Update Tiles** once.
- Unity: the time an import should take no longer comes out many times too long after a small map was imported.
- Unity: the Package Manager shows SIMSDEV as the author, with a link to the site. ([unity-package-author](knowledge/changes/2026-12-31/unity-package-author/README.md))
- Documentation: [A real place in Unity, step by step](docs/site/real-place/index.md), from the export to a world you can edit, with or without Arcade Road Builder, which is optional and sold separately. ([step-by-step-guide](knowledge/changes/2026-12-31/step-by-step-guide/README.md))
- Unity: folders of your own are shared out among the tiles, prefabs stay whole, and **Bring In** adds objects that stand beside the terrain.
- Unity: each group of a split world has its own distance, for example buildings up to 3 km and small props up to 200 m, also from a script while the game runs.
- Unity: the menu items **Stream Terrain Grid** and **Open Streamed Grid to Edit** are now **Split World into Tiles** and **Edit Whole World**.
- Documentation: [Edit a split world](docs/site/export/unity-edit-tiles.md), and [the way for a very large terrain with many roads](docs/site/export/unity-streaming.md#large).
- Documentation: [streets, buildings and trees in Unity](docs/site/export/unity-city.md) explains **Trees seen in the photo**. ([photo-trees-docs](knowledge/changes/2026-12-30/photo-trees-docs/README.md))
- Terrains with roads of Arcade Road Builder can be split into tiles that load by distance, also maps in parts. The tiles get the finished roads, solid only near the players, and the game no longer keeps a whole island in memory. It needs a version of the asset that hands over its roads in pieces. ([arcade-streaming](knowledge/changes/2026-12-30/arcade-streaming/README.md))
- Joined roads and the horizon of a streamed terrain no longer keep a second copy in memory for scripts.
- Fixed an error in the Console, "Failed to call static function Reset", when buildings got their colliders.
- With Arcade Road Builder, large maps say how much memory their roads need before it is a problem: under Saved regions and when you export, compared with this computer, and in Unity before the import, which can go on in parts that are saved one by one. ([unity-memory](knowledge/changes/2026-12-30/unity-memory/README.md))

## 1.2.1 — 2026-12-29

- The world map says how large the chosen square is and how much of it is land, measured by satellite before anything is imported: around Oahu, 68.21 × 68.21 km are 4,653 km² with 1,549 km² of land. Also `land-area` on the command line and in MCP. ([map-sizes](knowledge/changes/2026-12-29/map-sizes/README.md))
- Panels have one scale of spaces between texts, controls and groups, so they are easier to read.
- Documentation: [Map sizes](docs/site/maps/sizes.md) compares places from Manhattan to Japan, and the app links to it.
- Typed coordinates that are not a square show the size of the square that comes, not only their width.

## 1.2.0 — 2026-12-29

- Whole countries: a region goes up to 65,537 samples a side, and a wide one gets a flat map of its own, so distances in all of Japan stay within 0.4% (they were off by up to 6.5%). ([whole-countries](knowledge/changes/2026-12-29/whole-countries/README.md))
- Choose the roads of a region: highways only, main avenues, main roads, streets without service ways or all, and the narrowest road that comes.
- Many road requests are a question instead of an error: the page says how many there are and about how long they take, and you go on or cancel.
- Large regions download several times faster, and you choose how many requests go at once (5, up to 50) and how many times each piece is tried (3, up to 20).
- Regions and Unity exports take a fraction of the disk: all of Japan at one sample each 30 m keeps about 2 GB instead of 30. Install the Unity package that comes in the export: older ones do not read the new files. ([small-on-disk](knowledge/changes/2026-12-29/small-on-disk/README.md))
- The world map shows how many of its pictures arrived, keeps the previous ones meanwhile, and offers to try again when some did not come.
- Unity: grids of up to 65,537 samples, and roads that stay precise hundreds of kilometres from the corner of the terrain. From 50,000 roads on they are joined by tile and pavement, without splines, so a whole country fits in memory.
- Documentation: [Giant maps](docs/site/maps/giant-maps.md), a whole country step by step, from the map to Unity, with all of Japan as the example.
- The Unity export of a whole country no longer spends half an hour on the land classes: they are read in one pass, in about two minutes for Japan.
- **The Unity package is now called `br.dev.sims.ymirland.importer`** and installs straight from GitHub, in Window → Package Manager → Install package from git URL. Coming from `com.simsdev.ymirland`: remove it first. Scenes made with it keep working. ([unity-package-name](knowledge/changes/2026-12-29/unity-package-name/README.md))
- Unity: everything the importer makes goes to `Assets/SIMSDEV/YmirLand`, instead of new folders at the top of the project. Folders made before stay where they are.
- Roads and buildings of a dense city are asked for again when the main source is slow, instead of stopping with "Response too large".
- Meshes that meet without a hard line in Unity: **Ymir Seam** blends any rocks that touch, and **Blend with the Ground** in Ymir/Surface lets the look of a terrain climb a mesh that stands on it, in URP, HDRP and Built-in. ([unity-blending](knowledge/changes/2026-12-29/unity-blending/README.md))
- Built-in: meshes with **Ymir/Surface** no longer turn black on some faces when Unity joins them in one draw.
- Terrain in Unity: a layer set to repeat as it is, without turning, is no longer shifted from where Unity places it.

## 1.1.0 — 2026-12-29

- Extracted roads keep the numbers of their routes (I 1, BR-116) from Overture too, beside the street name.
- **Terrain Builder** in Unity: one window to import a terrain or a heightmap of any program, change heights without seams, paint textures by rules and check the result. ([terrain-builder](knowledge/changes/2026-12-29/terrain-builder/README.md))
- Terrain that loads by distance in Unity: one scene for each tile, with its roads and buildings, and a light horizon. ([unity-streaming](knowledge/changes/2026-12-29/unity-streaming/README.md))
- Land classes: water, sand, soil, rock, grass, forest, crops and town come with a real place, as a map to correct and as a file for each Unity tile. ([land-classes](knowledge/changes/2026-12-29/land-classes/README.md))
- Imports in Unity show the stage and the time left, and a grid of 64 tiles takes half the time. The Unity package needs Unity 6 (6000.0) or later. ([import-progress](knowledge/changes/2026-12-29/import-progress/README.md))
- The page says when the map has few streets or trees for what the ground shows, and offers a vertical exaggeration for wide areas.
- Large regions: islands and whole cities come in pieces with their roads, up to 16,640 samples a side, with a list of stages and progress; a stopped import continues where it was. ([large-regions](knowledge/changes/2026-12-29/large-regions/README.md))
- Relief near the sea: with USGS an island keeps the height of its mountains, and the false peaks and holes at the coast are gone from USGS, IGN and Terrarium. ([relief-source](knowledge/changes/2026-12-29/relief-source/README.md))
- Unity tiles of 4097 samples import, up to 16,385 a side tested, with compressed pictures; the app shows the size before the export. ([unity-4097](knowledge/changes/2026-12-29/unity-4097/README.md))
- Surfaces without a visible repeat in Unity: the free package has the **Ymir/Surface** shader and five Shader Graph nodes for any mesh, in URP, HDRP and Built-in, and the ground of a terrain can show relief. ([unity-surfaces](knowledge/changes/2026-12-28/unity-surfaces/README.md))
- URP on OpenGL: the terrain shader compiles for shadows and depth in Unity 6000.0; builds for Linux reported shader errors.
- HDRP: a terrain with more than eight layers and **Draw Instanced** off is no longer covered in pink.
- The Unity package inside an export has its shaders and ground textures again: exports of 1.0.0 left them out, so **Ground Textures** did not work from there. An export is about 24 MB larger.
- Documentation on one model: a highlighted TL;DR, one action per step, and a page with a picture and all the settings for each of the 104 nodes, in English and Portuguese. ([docs-one-model](knowledge/changes/2026-12-27/docs-one-model/README.md))
- Nine old check scripts from early development left the repository; the app and the package did not change. ([scripts-cleanup](knowledge/changes/2026-12-27/scripts-cleanup/README.md))

## 1.0.0 — 2026-12-27

- First public release: installers for Windows and macOS, zips for the three systems and the Unity package, on GitHub and on forge.sims.dev.br. ([public-release](knowledge/changes/2026-12-27/public-release/README.md))
- Release notes and the CHANGELOG are easier to read: no line breaks inside a paragraph, and no internal links in the releases. ([changelog-one-line](knowledge/changes/2026-12-25/changelog-one-line/README.md))
- Ground textures: the Unity package has its own terrain shader and seven ground textures, placed by the colours and slopes of the imported terrain. ([ground-textures](knowledge/changes/2026-12-25/ground-textures/README.md))
- Street looks: with Arcade Road Builder, imported streets get sidewalks, lamps, traffic lights and the marks of their country. ([street-looks](knowledge/changes/2026-12-25/street-looks/README.md))
- Building colliders: imported buildings are solid around the players, everywhere or never; scripts and servers say who the players are. ([building-colliders](knowledge/changes/2026-12-23/building-colliders/README.md))
- False hills under tall buildings: extracts with buildings lower the hills that towers leave in world relief; `bare_ground` turns it off. ([bare-ground](knowledge/changes/2026-12-23/bare-ground/README.md))
- Realistic landscapes: softer alps, snowy peaks, glacier, river canyon, volcano and badlands as templates, new mountain and canyon tutorials, and pictures of the docs in English only. ([realistic-examples](knowledge/changes/2026-12-23/realistic-examples/README.md))
- Documentation by task, tutorial videos and new pictures: 41 pages in English and Portuguese, six timelapse tutorials with subtitles, and the building modules inside the Unity package. ([docs-tutorials](knowledge/changes/2026-12-23/docs-tutorials/README.md))
- Terrain depth: rockfall, wind-blown sand, meandering rivers and plant succession; a denser 3D view with bounced light, valley fog and a walking camera; simulations on the graphics card; terrains up to 8193; EXR, 32-bit TIFF and GLB exports. ([terrain-depth](knowledge/changes/2026-12-23/terrain-depth/README.md))
- Natural landforms, resting slopes and an ice sheet: Mountain, Ridges, Volcano, Canyon and Archipelago can start with connected valleys; Rockslide, Glacial valleys and Rock slabs gain a new kind each; four starting templates erode with Open valleys.
- Open valleys, deep snow and rock nodes: River erosion opens clean valleys and fills basins, Snowfield can bury the relief, and Rock layers, Rock slabs, Fractures, Glacial valleys and Ramp are new. ([open-valleys-rock](knowledge/changes/2026-12-22/open-valleys-rock/README.md))
- Scree slopes and filled valleys: Rockslide can leave debris at the angle of repose below sharp crests, and River erosion can level valley floors.
- Guessed road widths respect the buildings in extracted cities. ([fitted-roads](knowledge/changes/2026-12-22/fitted-roads/README.md))
- Roads by Arcade Road Builder when it is installed: Import Road Splines builds its network, with intersections and bridges; without the asset nothing changes. ([arcade-roads](knowledge/changes/2026-12-22/arcade-roads/README.md))
- Stations, platforms and unbuilt roads are no longer drawn as roads in extracted cities. ([not-roads](knowledge/changes/2026-12-22/not-roads/README.md))
- One giant building no longer stops a city import: above 5,000 window modules a building gets painted windows and the rest of the city imports normally. ([giant-buildings](knowledge/changes/2026-12-22/giant-buildings/README.md))
- Distant level of detail for modular buildings in Unity: beyond about 150 m a building is its plain mass with the windows drawn on the walls, lit ones included. ([building-lods](knowledge/changes/2026-12-22/building-lods/README.md))
- Lighter city imports in Unity: a dense 2 km district goes from a 25 GB mesh file to 2.4 GB and its buildings take less than half the time to build; hidden faces and walls against a neighbour are not built. ([lighter-cities](knowledge/changes/2026-12-22/lighter-cities/README.md))
- Relief and image fallbacks, your own map sources: Elevation and Imagery fall back to another keyless source when one is down; recent Sentinel-2 scenes as a new image source; add any public XYZ or WMS service, with its credit. ([map-fallbacks-own-sources](knowledge/changes/2026-12-22/map-fallbacks-own-sources/README.md))
- Editor redesign, welcome window and real map area: two areas, separate 3D, 2D and node panels, a Graph first layout, views that follow or stay, a Display card, node insertion by name, and a map with a box to drag. ([editor-redesign](knowledge/changes/2026-12-22/editor-redesign/README.md))
- Satellite colours, river erosion and snow: 40 measured colour ramps, texture layers by altitude and slope, weathering, connected valleys, avalanches, and maps taken from the same simulation. ([surface-erosion-snow](knowledge/changes/2026-12-22/surface-erosion-snow/README.md))
- Pictures of the terrain, and Explorer previews: each save keeps a 3D and a map picture beside and inside the project file; the Windows installer adds the file type and its thumbnail. ([thumbnails-explorer](knowledge/changes/2026-12-22/thumbnails-explorer/README.md))
- Height files from other terrain tools: Terragen, Esri ASCII, SRTM, TIFF, raw and 16-bit PNG grids, dropped on the graph. ([height-files](knowledge/changes/2026-12-22/height-files/README.md))
- São Paulo aerial photo, roofs without shade: GeoSampa's 2020 orthophoto as an image source, roof colours read only from sunlit pixels, large sharp photos fit the graph limit, and `city.json` credits every source. ([sao-paulo-photos](knowledge/changes/2026-12-22/sao-paulo-photos/README.md))
- Trees with an impostor keep their height: Unity sizes a tree by its first LOD, so AskrGarden prefabs with an impostor are no longer planted 25% too small. ([impostor-trees](knowledge/changes/2026-12-21/impostor-trees/README.md))
- Trees seen in the aerial photo: optional `photo_trees` places a tree on each crown visible in a high-resolution photo, where the map has almost none. ([photo-trees](knowledge/changes/2026-12-21/photo-trees/README.md))
- Roof colours: Unity roofs take their colour from the aerial photo where a high-resolution one exists, and varied quiet tones elsewhere. ([roof-colours](knowledge/changes/2026-12-21/roof-colours/README.md))
- Ordered vector sources with fallbacks: Roads and buildings has a main source and optional fallbacks; the default is now Overpass with Overture in reserve. `vector_sources` (a list) replaces `vector_source`. ([vector-fallbacks](knowledge/changes/2026-12-21/vector-fallbacks/README.md))
- Map tiles and project pictures: server routes for a world image to choose an area on, and a small picture per project for the recent list. ([map-and-thumbnails](knowledge/changes/2026-12-21/map-and-thumbnails/README.md))
- Progress, cancel and source coverage: the server reports the stage of an area extract and can cancel it; `area_sources` says which elevation and image sources can cover an area. ([extract-tasks](knowledge/changes/2026-12-21/extract-tasks/README.md))
- Direction, lanes, speed and traffic points: `city.json` roads carry one-way direction, lanes per side, speed limit, name and roundabouts; `road_points` lists signals, crossings and signs. ([road-traffic-data](knowledge/changes/2026-12-21/road-traffic-data/README.md))
- Faster entrances, real source credits: street-facing doors 10 times faster to find on dense areas; the view credits the sources actually used. ([entrances-and-credits](knowledge/changes/2026-12-21/entrances-and-credits/README.md))
- Overture without Overpass and Copernicus DEM: Roads and buildings can come from Overture Maps through DuckDB (first or alone; Overpass stays the default), and Copernicus DEM GLO-30 from AWS is a new keyless Elevation; both cached per area. ([overture-duckdb-copernicus](knowledge/changes/2026-12-21/overture-duckdb-copernicus/README.md))
- Facades for untyped buildings, concrete pavements: Unity picks a style by size and a stable wall colour when the map only says building=yes; footways and steps are concrete. ([guessed-facades](knowledge/changes/2026-12-21/guessed-facades/README.md))
- Trails and buildings on steep sites: Unity trails use dirt or gravel, buildings stand on foundations instead of sinking into slopes, more road classes have their own default width, and the terrain under streets is levelled (optional). ([steep-sites](knowledge/changes/2026-12-21/steep-sites/README.md))
- Desktop release pipeline: PyInstaller `ymirland` + `ymirland-cli`, Inno Setup / .dmg installers, add-to-PATH scripts, `scripts/release.py` and a hand-started release workflow (ported from AskrGarden). ([desktop-release](knowledge/changes/2026-12-21/desktop-release/README.md))
- Native folder dialog: Preferences picks the app folder and linked app folders with the system's own dialog (typed path as fallback). ([native-folder-dialog](knowledge/changes/2026-12-21/native-folder-dialog/README.md))
- Bounded download cache: the geography cache stays under 2 GB (oldest out) and can be seen and cleared in Preferences, the CLI and MCP. ([download-cache](knowledge/changes/2026-12-21/download-cache/README.md))
- Parallel tile downloads: up to 6 tiles at once (Overpass and Nominatim still one at a time); Bavaria with photo ×4 from 80 s to 21 s. ([parallel-downloads](knowledge/changes/2026-12-21/parallel-downloads/README.md))
- UI smoke test: headless browser test of the shell (menus, dialogs, theme, language, panels, context menus, no page errors) inside pytest. ([ui-smoke-test](knowledge/changes/2026-12-21/ui-smoke-test/README.md))
- Bavarian aerial photos: Bayern DOP40 without a key; every WMS photo source now fills past its border from Sentinel-2 using the service's transparency mask. ([bavaria-orthophotos](knowledge/changes/2026-12-21/bavaria-orthophotos/README.md))
- DGM1 Bavaria elevation: keyless 1 m relief for Bavaria from 1 km UTM tiles, Terrarium past the border; GeoTIFF GDAL_NODATA honoured. ([bavaria-elevation](knowledge/changes/2026-12-21/bavaria-elevation/README.md))
- Keyless national aerial photos: PDOK, IGN BD ORTHO and NRW DOP next to NAIP; retry on TLS errors. ([national-orthophotos](knowledge/changes/2026-12-21/national-orthophotos/README.md))

- DGM1 NRW elevation, and Overture roads measured: keyless 1 m relief for North Rhine-Westphalia; Overture roads left as low priority (97–99.9% OSM). ([nrw-elevation](knowledge/changes/2026-12-21/nrw-elevation/README.md))

- IGN RGE ALTI elevation and one path for keyless lidar sources: French relief at 1–5 m, repeated-line correction for reprojected GeoTIFFs. ([ign-elevation](knowledge/changes/2026-12-21/ign-elevation/README.md))

- AHN elevation and gap filling for GeoTIFF sources: keyless Dutch lidar relief at 0.5 m, push-pull fill under buildings and water. ([ahn-elevation](knowledge/changes/2026-12-21/ahn-elevation/README.md))

- Area photos export at their own resolution: base-color.png and Unity tile colours keep NAIP/MapTiler detail above the terrain size. ([native-photo-export](knowledge/changes/2026-12-21/native-photo-export/README.md))

- USGS 3DEP elevation, NAIP imagery and per-source zoom limits: keyless US lidar relief up to zoom 17 and 0.3–1 m aerial photos, JPEG area photos, retry on reset connections. ([usgs-elevation](knowledge/changes/2026-12-21/usgs-elevation/README.md))

- Heights from the footprint for untagged buildings. ([footprint-heights](knowledge/changes/2026-12-21/footprint-heights/README.md))

- Curved roads and larger real areas: Catmull-Rom road curves, Overpass budget and back-off for districts, square pixel frames. ([curved-roads](knowledge/changes/2026-12-21/curved-roads/README.md))

- Facade and roof finishes from material and colour tags. ([facade-finishes](knowledge/changes/2026-12-21/facade-finishes/README.md))

- Overture Maps buildings merged with OSM: keyless PMTiles reader, GERS-based enrichment and gap filling. ([overture-buildings](knowledge/changes/2026-12-21/overture-buildings/README.md))

- Roof valleys where split roofs meet. ([roof-valleys](knowledge/changes/2026-12-21/roof-valleys/README.md))

- Lit windows at night: a stable, warm emissive share of window interiors in modular buildings. ([lit-windows](knowledge/changes/2026-12-21/lit-windows/README.md))

- Pitched roofs on near-rectangular and L/T/U footprints (roof_frame, roof_frames). ([roof-frame](knowledge/changes/2026-12-21/roof-frame/README.md))

- Transparent window glass with recessed openings in the city kit. ([glass](knowledge/changes/2026-12-21/glass/README.md))

- Tree leaf classes, tree rows and per-class Unity models. ([tree-species](knowledge/changes/2026-12-21/tree-species/README.md))

- API key manager and optional MapTiler, OpenTopography and OpenRouter sources. ([api-keys](knowledge/changes/2026-12-21/api-keys/README.md))

- Real-area city import with the OSM API fallback and matte Unity terrain colour. ([real-area](knowledge/changes/2026-12-21/real-area/README.md))

- Optional forest planting for OSM extracts and Unity. ([city](knowledge/changes/2026-12-21/city/README.md))

- PBR materials for modular facades and roofs. ([city](knowledge/changes/2026-12-21/city/README.md))

- Street-facing entrances and three roof profiles. ([city](knowledge/changes/2026-12-21/city/README.md))

- Unity modular facade assembly. ([city](knowledge/changes/2026-12-21/city/README.md))

- Plant linked AskrGarden models at mapped tree points. ([city](knowledge/changes/2026-12-21/city/README.md))

- Unity road splines and terrain-following pavement. ([city](knowledge/changes/2026-12-21/city/README.md))

- City v1 vector overlay and Unity building importer. ([city](knowledge/changes/2026-12-21/city/README.md))

- Distance-based preview detail. ([distance](knowledge/changes/2026-12-21/distance/README.md))

- Full-grid lighting, erosion maps and alluvial terrain material. ([lighting](knowledge/changes/2026-12-21/lighting/README.md))

- Gentler default relief, real-area width and editor/Unity parity. ([terrain-parity](knowledge/changes/2026-12-21/terrain-parity/README.md))

- True-scale 3D preview matching exported metres. ([true-scale-preview](knowledge/changes/2026-12-21/true-scale-preview/README.md))

- Continuous procedural world cells and Unity grid joining. ([world](knowledge/changes/2026-12-21/world/README.md))

- Portable terrain collections and cancellable layer processing. ([library](knowledge/changes/2026-12-21/library/README.md))

- Cliff displacement and full-resolution PLY. ([cliff](knowledge/changes/2026-12-21/cliff/README.md))

- Tiled 2K to 8K previews and PNG capture. ([photo](knowledge/changes/2026-12-21/photo/README.md))

- Save and resume hydraulic simulations. ([erosion-checkpoints](knowledge/changes/2026-12-21/erosion-checkpoints/README.md))

- Declarative graph extensions, optional panels and SDK v1. ([extensions](knowledge/changes/2026-12-21/extensions/README.md))

- Streamed Unity grid refinement. ([streamed-tiles](knowledge/changes/2026-12-21/streamed-tiles/README.md))

- Unity terrain grids and MIT importer package. ([unity-tiles](knowledge/changes/2026-12-21/unity-tiles/README.md))

- Peak memory estimates and isolated export measurements. ([build-memory](knowledge/changes/2026-12-21/build-memory/README.md))

- Glaciers, drifting floes and Polar preset. ([polar](knowledge/changes/2026-12-21/polar/README.md))

- Unreal Landscape and Houdini terrain bundles. ([engine-bridges](knowledge/changes/2026-12-21/engine-bridges/README.md))

- Revision history, queued builds and diagnostics. ([history](knowledge/changes/2026-12-21/history/README.md))

- Groups, portals, repeated stacks, relief transfer and linear palettes. ([graph-groups](knowledge/changes/2026-12-21/graph-groups/README.md))

- OBJ import, adaptive mesh export and USDA. ([terrain-mesh](knowledge/changes/2026-12-21/terrain-mesh/README.md))

- Simulation nodes, shared expressions and local grid controls. ([simulations](knowledge/changes/2026-12-21/simulations/README.md))

- React Flow terrain graph, inspector, typed masks and textures, drawing, adjustable previews, regional ZIP builds and [verification notes](knowledge/product/verification.md).

- Initial local editor with terrain synthesis and geographic extracts. ([initial-app](knowledge/changes/2026-12-20/initial-app/README.md))

