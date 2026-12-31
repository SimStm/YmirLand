# YmirLand Terrain Importer

1. Install once per project. In Window → Package Manager → + choose Install package from git URL and paste https://github.com/SimStm/YmirLand.git?path=/engine/unity (add #v1.2.0 to stay on a version; it needs Git). Without internet, choose Install package from disk and select unity/Package/package.json of an export, kept in a stable place outside Assets. Coming from com.simsdev.ymirland, the name up to 1.1.0, remove it first.
2. Extract the entire export. Keep the unity directory intact.
3. Open the destination scene. Choose Tools → YmirLand → Import Terrain Grid and select unity/terrain.json. Save the scene.
4. Select the grid root to move all tiles together. Keep unit scale and avoid rotating the root. Use Reconnect Terrains on TerrainGrid to refresh neighbors after enabling tiles.

Each import creates a new folder under Assets/SIMSDEV/YmirLand. Undo removes the scene root. The generated assets stay on disk. Keep the package installed so TerrainGrid can reconnect after loading. Each tile uses a single baked colour layer and a TerrainCollider. The source archive retains provider credits. Preserve these when sharing derived content.

Rows start in the north. The importer flips height rows for Unity's positive Z north. World X increases eastward. Origin coordinates are local metres. All tiles share the same elevation encoding. Adjacent height borders are checked before creating assets. Nonstandard crop sizes are resampled onto the nearest supported tile grid.

## Join independent world exports

In YmirLand enable World grid and export a full Ridges or Noise cell. Step one column east or one row south and repeat. Keep seed, operator, amount, roughness, elevation range, width, resolution, refinement and grid layout identical. Each ZIP can contain multiple Unity Terrains.

Import each terrain.json with the same installed package. Roots initially overlap at the local origin. In the Hierarchy select all the grid roots, selecting the desired anchor last. Choose Tools → YmirLand → Join Selected World Cells. The selected region must connect through shared edges. The importer checks the touching heights and grid dimensions before moving the roots. Save the scene. To extend a joined region, include all previously linked roots in the selection.

Cell indices increase east and south. Local Unity Z increases north. The importer subtracts integer cell indices before converting offsets to float. The active root stays in place. Keep the loaded region small and near the local origin. Joined cells are not streamed. Avoid rotating or scaling the grids. Filtered graphs and separate erosion passes can change edge heights. Export them together as a single multi-tile grid if edges differ.

## Ground textures

Select the grid root and choose Tools → YmirLand → Ground Textures → Landscape or Town. Tiled textures with normal maps replace the baked picture: the colours of the picture and the slopes decide where each one goes. Back to the Picture undoes it. Do this before importing roads. The Ymir/Terrain shader needs URP or HDRP 17 or later, or Built-in; other versions use the terrain shader of the pipeline. Terrains with layers of your own are left alone. From scripts: Ground.Dress and Ground.Restore. Credits are in ThirdPartyNotices.md.

### Relief

Ground.mat has Show Relief, off at first: stones and rock get depth near the camera, read from the blue of the mask maps. Depth in Meters is set per layer.

## Terrain Builder

Tools → YmirLand → Terrain Builder has one window for a whole world: import the terrain, roads, buildings and trees of an export in one go, or a heightmap of any program; change heights without opening seams, weld tiles that do not meet, paint textures by land class, colour, height and slope, split the world into tiles, open it again to edit, and check the result. Click tiles on its map to work on some of them. Undo covers heights and paint, kept in Temp/YmirLandUndo until the Editor closes. From scripts: WorldImport, HeightmapImporter, GridHeights, GroundPainter, GroundSet, GridReport, Streaming, StreamedWorld and WorldOutside, in YmirLand.Editor.

An export with land classes brings unity/land.json and one land.png for each tile. The importer keeps them in Land classes.asset, beside the terrain. Source: ESA WorldCover 2021, CC BY 4.0. Keep its credit in your game.

## Tiles that load by distance

Choose Split into Tiles in the Import section of the Terrain Builder, or, for a grid that is in a saved scene, Tools → YmirLand → Split World into Tiles. Each tile becomes a scene, and a TerrainStreamer takes the place of the grid. Players need the scenes in the build; the tool adds them to the list. Roads of Arcade Road Builder go into the tiles as finished pieces, with a version of that asset that has ARBRoadPieces. Imported in parts, they open with the tiles they stand on; one network opens only with the whole world.

The world stays editable beside the tiles, in the folder "<name> Streamed". In the World section of the Terrain Builder, Edit Selected Tiles opens the tiles marked on the map with what stands on them, and Edit Whole World opens everything. Update Tiles makes the tiles that a change reached again. Edit_x_y.unity holds a tile for editing, Tile_x_y.unity is the one of the game, and Source.unity holds what is open now. Worlds split by 1.2.1 or earlier keep working, and are taken apart the first time some of their tiles are opened, with a copy.

Folders inside the grid are shared out among the tiles; objects with components and prefabs stay whole. Bring In puts scenery that stands beside the grid into it. Each folder has a distance up to which its things are shown: TerrainStreamer.groups, or SetDistance from a script.

## Surfaces without a visible repeat

The shader Ymir/Surface works on any mesh in Unity 6 or newer, in URP and HDRP 17 or later and in Built-in. Method hides the repeat of a texture: Cells for grass, dirt and asphalt, Blend for large stones seen from close, Pieces for bricks and slabs. Show Relief gives depth from a height map. The same is in five Shader Graph nodes, in the YmirLand group: Ymir Break Tiling, Ymir Break Tiling Blend, Ymir Break Tiling Pieces, Ymir Fast Parallax and Ymir Turn Normal. Shader tests are in Tests: add br.dev.sims.ymirland.importer to testables in the project manifest to run them.

## Hide where meshes meet

Add the component YmirLand → Ymir Seam to a rock: the line where it touches other meshes or the ground is blended in the finished picture, up to Width metres away. It works with any solid material. Without the component in the scene nothing runs. YmirSeam.Show turns it off for a quality menu, and YmirSeam.Floor leaves contacts under water alone.

For many meshes on a terrain, add one Ymir Ground to the scene and turn on Blend with the Ground in the Ymir/Surface material: the mesh takes on colour, bumps and shine of the terrain where it stands on it. In Shader Graph the same is the node Ymir Ground Contact.

## Add building masses

Enable OSM vectors before extracting a map. Save city.json and use that area as nodes. Export a full Unity grid from the geographic height file or its Surface. Select the imported grid root and choose Tools → YmirLand → Import City Buildings. Pick city.json. The frame identifier must match. Avoid cropping or transforming the footprint. Older exports without an identifier need a fresh extraction.

The importer creates one mesh per rendered footprint, including courtyard walls and flat roofs. Parts replace enclosing outlines. The base sits on the lowest ring vertex. On a steep site the building rises until one storey (3 m) clears the highest ground under it, and a Foundation child closes the gap down to the slope. Modular buildings first fill that gap with up to three storeys, and their door sits on the storey that meets the ground. The generated asset folder includes city.json with its OSM attribution. Preserve that file and the source credits. Undo removes the scene objects and keeps generated assets.

## Surface roads

The first city layer you import (buildings, roads or trees) also levels the terrain under streets: flat across, smooth along, with a bank of 5 m or more on each side. Trails, footways, steps, bridges and tunnels keep the measured relief. Turn it off in Tools → YmirLand → Level Terrain Under Roads before importing. A terrain that already has city layers is left as it is; import the terrain again to level it.

Select the grid root and choose Tools → YmirLand → Import Road Splines. Choose the matching city.json. Unity Splines 2.9.2 supplies editable centerlines. The static pavement uses the source width and samples terrain every 0.75 m or less with 20–29 cm clearance. The importer caps terrain heightmap pixel error at 1 for road visibility. Editing spline knots does not regenerate the mesh. Bridges and tunnels are excluded.

### Arcade Road Builder

If the Arcade Road Builder asset is in the Unity project, Import Road Splines builds its road network instead: real intersections, crosswalks, lanes, bridges and a terrain cut and filled to fit the roads. It is a separate product and is not part of YmirLand; without it the roads above are used. Nothing has to be set up.

1. Import the terrain.
2. Import the roads. The network covers only the selected grid and carries the map credits.
3. Import buildings and trees, which then stand on the shaped ground. Imported before the roads, they stay at the old height and the Console warns you.

Undo removes the network and gives the relief back. To import again without undo, delete the roads of the network first and the network after them. Road tunnels are built too and open holes in the terrain; undo closes them. The streets get sidewalks, lamps, benches, traffic lights and the marks of the country of the map; Street Look picks another country and Sidewalks and Street Objects turns the rest off. Country borders are approximate. More options in Tools → YmirLand, kept until the Editor closes: Use Arcade Road Builder (on) goes back to the YmirLand roads when off, and Footways in Arcade Road Builder (on) also builds footways, paths and steps; a pavement that only follows a street is left out.

Large maps need memory: about 34 GB for 48,000 roads. When that is more than is available, the import asks first, and with a version of the asset that has Import in Parts it opens that window ready to go: the map becomes scenes that are saved and unloaded one by one, and it can stop and continue later.

### Road materials

Place a textures directory beside city.json before importing roads. Use road_asphalt_new for asphalt and unspecified streets, trim_concrete for footways, pedestrian areas and steps, road_gravel for gravel, rock, ice and snow, road_rural_dirt for earth and for trails (path, track, bridleway, via ferrata) without a surface tag and road_cobblestone for stone setts. Each folder accepts albedo.png, normal.png, ao.png and metallic_smoothness.png. The last map stores metallic in red and smoothness in alpha. The color repeats every four metres. Without albedo the importer uses a solid fallback.

### Plant AskrGarden trees

1. Export a tree as FBX from AskrGarden and drag the FBX into Assets in Unity. The example package includes Vegetation/english_oak.fbx.
2. Select the imported grid root. Open **Tools → YmirLand → Import Vegetation** and assign the FBX or a prefab in **AskrGarden model**.
3. Choose **Choose city.json and plant** and select the matching file. Save the scene. The model stays linked to its source asset.

One model is used for all individual tree points. Height defaults to 7 m when missing. A second import creates another group. Undo the first import before replacing it. Forest polygons are not filled automatically. A map with no tree points (above the tree line, a desert, a dense centre) imports without trees and logs a warning. Areas extracted with photo_trees can hold up to 4,000 trees, each a separate object. In URP or HDRP, export the tree from AskrGarden with **Include impostor**, install the AskrGarden Unity package and plant the prefab ending in _Tree that it creates. With AskrGarden 1.5.1 or older, also raise the height where the last mesh gives way to the impostor to about 12% in its LOD Group; newer versions export it that way. The height of a tree is measured on its first LOD.

### Modular facades

1. Select the grid root and choose **Tools → YmirLand → Import Modular Buildings** instead of the massing command. Open city.json.
2. Inspect the children of a building. Each mesh groups modules sharing a finish. A new import creates a separate group.

The modules come with this package, in Kit (seven styles). To use your own, put a folder Kit with the same style folders and names under Assets/SIMSDEV/YmirLand: it wins over the package. An Assets/YmirLandKit made before still works.

Building use and floor count select the style. When the map only says building=yes, size decides: up to 250 m² and four floors is a house, up to 1,500 m² a block of flats, seven floors or more a tower, and larger low buildings stay generic. Those buildings get one of six wall colours (half of the flats keep brick), always the same for the same map. Apartment towers start at seven floors. When levels are absent, the importer estimates them from height. Modules fit the edges and repeat around courtyards. For rectangular buildings without courtyards, gabled, hipped and skillion roofs fit within the total height. Tools → YmirLand → Pitched Roofs on Untagged Houses (off by default) also puts gables on houses up to 250 m² and four floors whose roof the map does not describe. Extract the area again if city.json has no roof_source. Roof rise is capped at 40% of the building height. Other footprints retain flat roofs. Fresh extracts favor an exterior edge facing a surface street within 100 m. Without a suitable street the longest exterior edge is used. This estimate does not verify pedestrian access. To keep dense cities light, window frames and sills appear on the three storeys nearest the street. Higher storeys, and walls less than 3 m from a neighbour, use a simpler window, and a wall that touches a neighbour has none up to that neighbour's roof. Turn on **Tools → YmirLand → Full Facade Detail** before importing to keep the frames everywhere. Each building has two levels of detail: beyond about 150 m the facade gives way to the plain mass with windows drawn on its walls, lit ones included. Raise LOD Bias in the project's Quality settings to switch farther away.

### Building colliders

Tools → YmirLand → Building Colliders, chosen before importing buildings: Near Players (default), Everywhere or None. Near Players switches on the colliders within 150 m of each focus. Add the Physics Focus component to every player, on the server too, or call CityColliders.AddFocus and RemoveFocus. Without a focus the main camera counts. Call CityColliders.RefreshAll right after a spawn or teleport. Set Everywhere on the City Colliders component when bots or shots far from the players have to hit buildings. The colliders are the plain mass of each building and its foundation, without sloped roofs. For a city that is already in the scene, call CityImporter.AddColliders from an editor script.

### Building materials

Keep textures next to city.json when extracting the sample. Each finish uses its matching folder, for example facade_brick_red, window_glass or roof_tiles_clay. The importer reads albedo.png as color, normal.png as a normal map and ao.png and metallic_smoothness.png as linear data. A missing albedo keeps the solid finish. Flat roofs repeat gravel every four metres. Roofs are tinted by the map's roof colour, else by the colour seen in a high-resolution aerial photo; flat roofs with neither get one of six quiet tones, always the same for the same map. Window glass is transparent and glossy (Built-in Standard and URP Lit). Each glazed opening is cut through the wall, with a dark window_interior backing 10 cm behind the glass, so the glass never shows the wall. Doors stay opaque.
