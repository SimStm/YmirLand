# Streets, buildings and trees in Unity

Turn a real place into a Unity scene. The YmirLand package builds simple road meshes, modular buildings and trees over the terrain, from the `city.json` of the map.

![Russian Hill in Unity, imported by the YmirLand package](/images/ui/unity-city.webp)

## TL;DR

1. In **Real map**, import a small area with **Include roads and buildings**. Save **city.json** and click **New project**.
2. Export the terrain with **Unity tiles** and [import it in Unity](unity-terrain.md).
3. Select the grid in the Hierarchy.
4. Choose **Tools → YmirLand → Import Road Splines** and open `city.json`.
5. Do the same with **Import Modular Buildings**.
6. Choose **Import Vegetation**, give it a tree model and open `city.json` again.
7. Save the scene.

## What the package builds {#what}

| From the map | In Unity | Not included |
| --- | --- | --- |
| Relief and photo | connected Terrains with a collider | |
| Streets | one simple mesh per stretch, over the terrain, with an editable spline | lanes, markings, real crossings, bridges, tunnels, traffic |
| Buildings | walls, doors, windows and roofs from modules, with a lighter version for far away | interiors, the real look of each facade |
| Trees | your model on each mapped point | the exact species of each tree |
| Water and land use | stay in `city.json` | water surfaces |

Complete roads are the work of another product, [Arcade Road Builder](../about/arcade-road-builder.md), which is coming soon.

## Get the area {#city}

1. Open **Real map**, select a small region and turn on **Include roads and buildings** before importing. Each side must be at most 0.1 degrees. Use **Overlay vectors** to check the image. Blue shows buildings and water, gold shows roads, and green marks land use and trees.
2. Save **city.json** or extract it from the geographic ZIP alongside **osm.json**. If Overpass is unavailable, the raster download still works.
3. Use the area as nodes. Keep the original Surface selected. Export a Unity grid at full extent. Both files carry the same map identifier.
4. Install the package and import the grid. Select its root, choose **Tools → YmirLand → Import City Buildings** and open **city.json**. Save and reopen the scene. Older projects without a map identifier require a fresh extraction.

![An imported area with streets and buildings over the photo](/images/ui/map-area.webp)

Roofs are flat, and courtyards stay open. The importer samples the lowest contour vertex and respects the minimum height of raised parts. Parts replace enclosing outlines. Incomplete parts can leave gaps. Water and land use are available in the data file only.

![The buildings of Russian Hill in Unity](/images/ui/cityUnity.webp)

This command requests real data. Keep the provider credits and OpenStreetMap attribution in city.json.

```sh
python -m ymirland extract-area --south -23.56 --west -46.64 --north -23.54 --east -46.62 --vectors
```

## Streets {#streets}

Select the grid root again and choose **Tools → YmirLand → Import Road Splines**. Pick the same city.json. The package uses Unity Splines 2.9.2. Each segment has an editable spline and a separate static pavement mesh. Between OSM nodes the road follows a centripetal Catmull-Rom curve through every node, so a bend drawn with few nodes comes out round and junctions stay joined. Turns sharper than 50° stay corners. Editing knots does not rebuild the pavement. Bridges and tunnels are skipped. Road import caps terrain pixel error at 1 and adds 20–29 cm clearance. Intersections overlap and have no traffic rules.

![The streets of Russian Hill in Unity, over the photo](/images/ui/roadsUnity.webp)

### Road materials {#road-materials}

Place a textures directory beside city.json before importing roads. Use road_asphalt_new for asphalt and unspecified surfaces, road_gravel for gravel, road_rural_dirt for earth and road_cobblestone for stone setts. Each folder accepts albedo.png, normal.png, ao.png and metallic_smoothness.png. The last map stores metallic in red and smoothness in alpha. The color repeats every four metres. Without albedo the importer uses a solid fallback.

## Modular buildings {#facades}

1. Select the grid root and choose **Tools → YmirLand → Import Modular Buildings**. Open `city.json`.
2. Wait: a dense neighbourhood of 1 km takes a few minutes.
3. Look at the children of a building. Each mesh groups the modules with one finish. Importing again makes a separate group.

The modules come inside the package, in seven styles. To use your own, put a `YmirLandKit` folder with the same style folders and names in `Assets`: it wins over the package.

**Import City Buildings** makes plain boxes with flat roofs instead. It is faster, and enough for a view from far away.

### How the style is chosen {#styles}

- The use of the building and its floors choose the style. Apartment buildings become towers from seven floors.
- Without a number of floors, the importer reads it from the height.
- Without a height too, the footprint decides: one floor under 150 m², two under 400 m², three under 1,200 m², four above. Houses stop at two.

### Roofs {#roofs}

- Gabled, hipped and skillion roofs cover footprints that are close to a rectangle.
- Footprints in L, T and U are split into up to four rectangles, and their roofs meet in valleys.
- A roof takes at most 40% of the height of the building. Other footprints keep a flat roof.

### Doors and windows {#windows}

- The door faces a street up to 100 m away. Without one, it goes to the longest wall.
- Frames and sills are on the three floors nearest the street. Higher floors, and walls less than 3 m from a neighbour, have a simpler window. A wall that touches a neighbour has none.
- **Tools → YmirLand → Full Facade Detail**, turned on before importing, keeps the frames everywhere.
- Beyond about 150 m a building becomes a plain mass with painted windows. Raise **LOD Bias** in the Quality settings to switch farther away.

![Unity · Modular facades](/images/ui/modularOffice.webp)

![Unity · Roof detail](/images/ui/roofDetail.webp)

### Solid buildings {#colliders}

Buildings can stop cars, people and shots. Choose how in **Tools → YmirLand → Building Colliders** before importing:

| Option | Buildings are solid | Good for |
| --- | --- | --- |
| **Near Players** (default) | within 150 m of each player | driving and walking in a large city |
| **Everywhere** | always | small areas, and bots or shots far from the players |
| **None** | never | pictures and views from the air |

With **Near Players** the city follows the main camera until you say who the players are. Add the **Physics Focus** component to the player's prefab, or call it from a script:

```csharp
using YmirLand;

CityColliders.AddFocus(player.transform);        // buildings around it become solid
CityColliders.AddFocus(jet.transform, 400);      // a longer reach, in metres
CityColliders.RemoveFocus(player.transform);
CityColliders.RefreshAll();                      // now, not at the next physics step: after a spawn or teleport
city.Everywhere = true;                          // every building of one city
```

- **Radius** and **Margin** are on the *City Colliders* component of the city. A building stays solid for the margin (40 m) behind you, so it does not switch on and off at the border.
- **Multiplayer:** the server adds a focus for every player, and each client only for its own. A server has no camera, so without a focus nothing becomes solid. Matches in separate physics scenes of one server do not affect each other.
- Anything that has to hit a building far from the players, such as a bot or a long shot, needs its own focus, or **Everywhere**.
- The colliders use the plain mass of the building: window frames and sloped roofs are not part of them.
- A city you already imported: call `CityImporter.AddColliders(city, BuildingColliders.NearPlayers)` from an editor script.

### Building materials {#building-materials}

Keep textures next to city.json when extracting the sample. Each finish uses its matching folder, for example facade_brick_red, window_glass or roof_tiles_clay. The importer reads albedo.png as color, normal.png as a normal map and ao.png and metallic_smoothness.png as linear data. A missing albedo keeps the solid finish. Flat roofs repeat gravel every four metres. Window glass is transparent and glossy (Built-in Standard and URP Lit). Each glazed opening is cut through the wall. A dark window_interior backing sits 5 cm behind the glass, just outside the building shell, so neither the glass nor the lit windows ever show the wall. Doors stay opaque. building:material and roof:material pick the facade and roof finish (brick, concrete, glass, metal or render; tiles, metal or slate), and building:colour and roof:colour tint render, concrete, metal and roofs. Buildings with the same finish and a similar colour share one material. Tools > YmirLand > Lit Windows (Night) lights about a third of the window interiors with a warm glow (shop fronts twice as often). The choice per window is stable, so the same city.json lights the same windows on every import. Scripts set CityImporter.LitWindows to a share between 0 and 1. The glow is emission, so it also bakes into lightmaps.

![Unity · PBR](/images/ui/pbrHouse.webp)

## Trees {#trees}

1. Export a tree as FBX from AskrGarden and drag the FBX into Assets in Unity. The example package includes Vegetation/english_oak.fbx and Vegetation/scots_pine.fbx.
2. Select the imported grid root. Open **Tools → YmirLand → Import Vegetation** and assign the FBX or a prefab in **Fallback model**. Optionally assign one per class in **Broadleaved**, **Needleleaved** and **Palm**.
3. Choose **Choose city.json and plant** and select the matching file. Save the scene. The model stays linked to its source asset.

Each tree takes the model of its leaf class. The class comes from the OSM genus or species, for example Pinus, Picea or Syagrus, and otherwise from leaf_type. Trees without a known class, or of a class with an empty slot, use the fallback model. Without a fallback they are skipped and the Console reports how many. Rows of trees (natural=tree_row) become one tree every 8 m. Generated forest trees follow the wood's leaf_type: a mixed wood alternates both classes and conifers grow 10 to 18 m. Height defaults to 7 m when missing. A second import creates another group. Undo the first import before replacing it. To fill wooded areas, turn on **Include roads and buildings** and choose **Forest spacing** before importing. Try 12 m first. A smaller spacing increases density. Leave it disabled to keep only mapped points.

Mint dots mark generated trees in forest and wood polygons. The grid includes random offsets and repeats for the same crop and settings. Heights from 6 to 12 m are estimates. Buildings, roads, water, polygon holes and nearby mapped trees exclude planting positions. The limit is 500 additional trees per extraction. Select a smaller region if the limit appears.

![A street with trees from AskrGarden in Unity](/images/ui/forestUnity.webp)

![AskrGarden · Unity](/images/ui/oakUnity.webp)

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| "Select the terrain exported from the same geographic area" | the two files come from different imports | export both from the same import, without a crop |
| "No building footprints in this area" | nobody mapped them | import the area again with **OpenStreetMap + Overture** |
| Buildings at the wrong height beside streets | they were imported before the streets | undo, import the streets, then the buildings |
| The car drives through buildings | the city was imported without colliders, or nobody is near for **Near Players** | add **Physics Focus** to the player, or see [Solid buildings](#colliders) |
| The Unity Editor is slow with many trees | each tree is an object | plant a prefab with levels of detail, or a smaller area |

## Related

- [From the map to Unity](../tutorials/map-to-unity.md), the video
- [Unity terrain](unity-terrain.md)
- [Buildings and streets of a real map](../maps/buildings.md)
