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

The [Terrain Builder](unity-builder.md#import) does steps 3 to 6 in one window, in the right order. The menu does them one at a time.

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

1. In YmirLand, open **Real map** and select a small region, up to 0.1 degrees on each side.
2. Turn on **Include roads and buildings**.
3. To fill the woods with trees, choose **Forest spacing**. 12 m is a good start.
4. Click **Import area**.
5. Turn on **Overlay vectors** and compare the lines with the photo.
6. Save **city.json**.
7. Click **New project** and export the terrain for Unity, without a crop.

![An imported area with streets and buildings over the photo](/images/ui/map-area.webp)

| Colour on the map | What it is |
| --- | --- |
| Blue | buildings and water |
| Gold | streets |
| Green | land use and trees |
| Mint dots | trees added inside woods |

The terrain and `city.json` carry the same map number, so the package can tell when they do not match. A project made before that number existed needs a new import.

From the command line:

```sh
python -m ymirland extract-area --south -23.56 --west -46.64 --north -23.54 --east -46.62 --vectors
```

::: warning Credits
Keep the credits that come in `city.json`, including OpenStreetMap, when you publish the scene.
:::

## Streets {#streets}

1. Select the root of the grid in the Hierarchy.
2. Choose **Tools → YmirLand → Import Road Splines**.
3. Open `city.json`. Each stretch gets a mesh and a spline.

![The streets of Russian Hill in Unity, over the photo](/images/ui/roadsUnity.webp)

- The streets are 20 to 29 cm above the ground, so the terrain does not show through.
- Bends come out round. Turns sharper than 50° stay corners.
- Meshes overlap at crossings, and there are no traffic rules.
- Bridges and tunnels are left out.
- Moving the points of a spline does not rebuild its mesh.
- From 50,000 stretches on, as in a whole country, the streets are joined by tile and pavement and have no splines. One object for each would need more memory than most computers have.

The package installs Unity Splines 2.9.2.

### Road materials {#road-materials}

1. Put a `textures` folder beside `city.json` before you import the streets.
2. Inside it, make one folder for each surface of the table.
3. Put the pictures in each folder: `albedo.png`, `normal.png`, `ao.png` and `metallic_smoothness.png`.
4. Import the streets.

| Folder | Where it is used |
| --- | --- |
| `road_asphalt_new` | asphalt, and streets without a known surface |
| `road_gravel` | gravel |
| `road_rural_dirt` | earth |
| `road_cobblestone` | stone setts |

The texture repeats every 4 m. In `metallic_smoothness.png`, red is metallic and alpha is smoothness. Without `albedo.png`, the street gets a plain colour.

## Modular buildings {#facades}

1. Select the grid root and choose **Tools → YmirLand → Import Modular Buildings**. Open `city.json`.
2. Wait: a dense neighbourhood of 1 km takes a few minutes.
3. Look at the children of a building. Each mesh groups the modules with one finish. Importing again makes a separate group.

The modules come inside the package, in seven styles. To use your own, put a `Kit` folder with the same style folders and names in `Assets/SIMSDEV/YmirLand`: it wins over the package. An `Assets/YmirLandKit` made before still works.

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

1. Put a `textures` folder beside `city.json` before you import the buildings.
2. Inside it, make one folder for each finish, such as `facade_brick_red`, `window_glass` or `roof_tiles_clay`.
3. Put `albedo.png`, `normal.png`, `ao.png` and `metallic_smoothness.png` in each folder.
4. Import the buildings.

![Unity · PBR](/images/ui/pbrHouse.webp)

| Tag in the map | What it changes |
| --- | --- |
| `building:material` | the walls: brick, concrete, glass, metal or render |
| `roof:material` | the roof: tiles, metal or slate |
| `building:colour`, `roof:colour` | the tint of render, concrete, metal and roofs |

Without `albedo.png`, the finish is a plain colour. Buildings with the same finish and a similar colour share one material. Window glass is transparent in the Built-in pipeline and in URP.

### Lit windows at night {#night}

1. Turn on **Tools → YmirLand → Lit Windows (Night)**.
2. Import the buildings. About a third of the windows glow, and shop fronts twice as often.

The same `city.json` always lights the same windows. The light is emission, so it goes into lightmaps too. From a script, set `CityImporter.LitWindows` to a value between 0 and 1.

## Trees {#trees}

1. Export a tree as FBX from [AskrGarden](https://forge.sims.dev.br/askrgarden/) and drag it into `Assets`. Any tree prefab works too.
2. Select the root of the grid.
3. Choose **Tools → YmirLand → Import Vegetation**.
4. Drag your trees into the list, as many as you want.
5. In **Type**, choose which trees of the map take each model, and in **How Often**, how much it is used among those of its type.
6. Click **Choose city.json and plant** and open the file.
7. Save the scene.

![A street with trees from AskrGarden in Unity](/images/ui/forestUnity.webp)

![AskrGarden · Unity](/images/ui/oakUnity.webp)

### Which model each tree gets {#tree-models}

- The genus or the species in the map chooses the class. Without them, the leaf type does.
- A type can have as many models as you want: each tree of the map takes one of them.
- A tree of an unknown type, or of a type without a model, takes a model of the type **Any**. Without one it is left out, and the Console says how many were.
- **Trees**, in the [Terrain Builder](unity-builder.md#import), has the same list and says how many trees of each type the map has.
- A row of trees becomes one tree every 8 m.
- A tree without a height gets 7 m.
- Importing again makes a second group. Undo the first one before you replace it.

### Trees inside woods {#woods}

**Forest spacing**, in **Real map**, adds trees inside the woods of the map. A smaller spacing makes a denser wood. When it is off, you get only the trees somebody mapped.

- They stay away from buildings, streets, water and mapped trees.
- Their heights are estimates: 6 to 12 m, and 10 to 18 m for conifers.
- The same area and settings always give the same trees.
- An import adds up to 500 of them. If you reach the limit, choose a smaller area.

### Trees seen in the photo {#photo-trees}

The map often has few single trees. With an aerial photo, YmirLand can also place a tree on each crown it sees in the picture.

1. In **Real map**, turn on **Include roads and buildings** and pick an aerial photo with pixels up to 1 m, not Sentinel-2.
2. Turn on **Trees seen in the photo**.
3. Click **Import area**, save `city.json` and run **Import Vegetation** in Unity as usual.

The result is an estimate, up to 4,000 trees, widest crowns first. Height comes from the width of the crown, the species is unknown, shrubs and some lawns are taken for trees, and red or bare crowns are missed. Mapped trees win over the photo, and no trunk stays inside a building, water or pavement. Use a tree model that ends in an impostor or is culled, because thousands of detailed trees are slow. From the command line add `--photo-trees` to `extract-area --vectors`; with MCP, set `photo_trees` to true.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| "Select the terrain exported from the same geographic area" | the two files come from different imports | export both from the same import, without a crop |
| "No building footprints in this area" | nobody mapped them | import the area again with **OpenStreetMap + Overture** |
| Buildings at the wrong height beside streets | they were imported before the streets | undo, import the streets, then the buildings |
| The car drives through buildings | the city was imported without colliders, or nobody is near for **Near Players** | add **Physics Focus** to the player, or see [Solid buildings](#colliders) |
| The Unity Editor is slow with many trees | each tree is an object | plant a prefab with levels of detail, or a smaller area |

## Related

- [A real place in Unity, step by step](../real-place/index.md)
- [From the map to Unity](../tutorials/map-to-unity.md), the video
- [Unity terrain](unity-terrain.md)
- [Buildings and streets of a real map](../maps/buildings.md)
