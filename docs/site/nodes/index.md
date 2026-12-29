# All nodes

Every node of the Library, by group. Each one has a page with a picture, what to connect and what each setting does.

## TL;DR

1. Put the pointer over the graph and press `Tab`.
2. Type the name of a node from the tables below and press **Enter**.
3. Click its name here to see what each setting does.

## Shapes and heights {#shapes}

| Node | What it is for |
| --- | --- |
| [Archipelago](archipelago.md) | Several islands separated by low ground, ready for the sea. |
| [Canyon](canyon.md) | A river gorge cut through high ground. |
| [Cells](cells.md) | Divides the ground into cells: peaks, cracks or plates. |
| [Crater](crater.md) | A round crater with a raised rim. |
| [Dunes](dunes.md) | Rows of regular dunes that cover the whole terrain. |
| [Height file](height-file.md) | Starts from a height map you already have: PNG, JPEG or a geographic elevation file. |
| [Mesa](mesa.md) | A flat-topped hill with steep walls. |
| [Mountain](mountain.md) | One massif in the middle of the terrain. |
| [Noise](noise.md) | Irregular hills with no direction. It is the usual start of a natural landscape, before erosion. |
| [OBJ model](obj-model.md) | Turns a 3D model into relief, seen from above. |
| [Ramp](ramp.md) | A simple slope, cone or dome. Use it to tilt a terrain or to build a shape by hand. |
| [Ridges](ridges.md) | Long mountain chains to start a terrain from. |
| [Volcano](volcano.md) | A volcano with a crater on top and gullies down its sides. |

## Modifiers {#modifiers}

| Node | What it is for |
| --- | --- |
| [Add](add.md) | Puts one relief on top of another. |
| [Bake](bake.md) | Keeps the result of everything before it, so changes after it are faster. |
| [Combine heights](combine-heights.md) | Joins two heights with one of nine modes, as the layers of an image editor. |
| [Filter stack](filter-stack.md) | Runs several simple filters in one node, in order. |
| [Fractures](fractures.md) | Opens cracks in the rock and can shift the blocks between them. |
| [Invert](invert.md) | Turns the terrain upside down: summits become basins. |
| [Lake](lake.md) | Fills the terrain with water up to one level. |
| [Levels](levels.md) | Changes the range and the curve of the heights, as Levels in an image editor. |
| [Maximum](maximum.md) | Joins two terrains and keeps the higher ground at each point. |
| [Mirror](mirror.md) | Swaps the east and west sides of the terrain. |
| [Mix](mix.md) | Blends two terrains. |
| [Portal](portal.md) | Sends a height to another part of the graph without a long line. |
| [Rain erosion](rain-erosion.md) | Cuts thin gullies where rain water would run. It is instant. For real valleys, use **River erosion**. |
| [Receive portal](receive-portal.md) | The other end of a **Portal**: gives the height back in another part of the graph. |
| [Relief](relief.md) | Makes the whole relief taller or lower. |
| [Repeat filter](repeat-filter.md) | Runs the **Thermal** filter several times in one node. |
| [River channels](river-channels.md) | Digs channels along the paths where most water gathers. |
| [Road](road.md) | Levels the ground along a path, to make a road bed. |
| [Rock layers](rock-layers.md) | Shows the layers of the rock as steps on the slopes or as long tilted beds. |
| [Rock slabs](rock-slabs.md) | Breaks the slopes into rock slabs that come out of the ground. |
| [Rocks](rocks.md) | Covers the terrain with a regular pattern of blocks. For natural slabs, use **Rock slabs**. |
| [Rotate](rotate.md) | Turns the terrain around its centre. |
| [Sculpt](sculpt.md) | Raises or lowers the ground where you draw. |
| [Smooth](smooth.md) | Blurs the relief and removes small detail. |
| [Snow](snow.md) | Adds a simple layer of snow above a height. It is instant. For avalanches, melting and wind, use **Snowfield**. |
| [Subtract](subtract.md) | Digs the shape of one relief into another. |
| [Switch](switch.md) | Lets one of two terrains through, so you can compare two versions with one slider. |
| [Terraces](terraces.md) | Cuts the terrain into flat steps. |
| [Thermal](thermal.md) | Loosens steep ground so it slides a little and rests lower. It is quick and good for softening a rough start. |
| [Translate](translate.md) | Slides the terrain to the east or to the west. |
| [Transplant relief](transplant-relief.md) | Copies a round piece of one terrain onto another and blends the edge. |
| [Triple mix](triple-mix.md) | Mixes three terrains with one slider. |
| [Warp](warp.md) | Bends the terrain in waves, so straight or regular shapes look natural. |
| [Wind transport](wind-transport.md) | Makes loose material slide from west to east, as a steady wind does. For real dunes, use **Wind-blown sand**. |

## Masks {#masks}

| Node | What it is for |
| --- | --- |
| [Altitude and slope](altitude-and-slope.md) | Selects ground by altitude, by slope and by the direction it faces, all in one node. |
| [Altitude mask](altitude-mask.md) | Selects the ground above a height. |
| [Brush mask](brush-mask.md) | Paints a mask by hand with straight strokes. |
| [Curvature](curvature.md) | Separates hollows from ridges, to put dirt in one and light on the other. |
| [Deposits](deposits.md) | Shows where loose material would stop if the slopes slid. |
| [Drainage](drainage.md) | Shows where water gathers as it runs down. |
| [Habitat](habitat.md) | Selects flat ground near one altitude, where a kind of plant would live. |
| [Invert mask](invert-mask.md) | Swaps black and white in a mask. |
| [Land class mask](land-class-mask.md) | Picks one class of the map of the ground, such as trees or water, as a mask. |
| [Logic](logic.md) | Joins two masks with AND, OR or XOR. The result has only black and white. |
| [Mask file](mask-file.md) | Opens a black-and-white picture as a mask. |
| [Multiply masks](multiply-masks.md) | Keeps only the places that are white in two masks. |
| [Occlusion](occlusion.md) | Darkens the hollows, where less light from the sky arrives. |
| [Path](path.md) | Draws a smooth curve as a mask, for a road or a river. |
| [Shoreline](shoreline.md) | Selects a thin line along the coast of a lake or a sea. |
| [Simulation map](simulation-map.md) | Reads one of the maps a simulation leaves behind, such as flow, snow or sand. |
| [Slope mask](slope-mask.md) | Selects steep ground. |
| [Strata](strata.md) | Draws stripes by height, as the layers of a rock wall. |

## Textures and output {#textures}

| Node | What it is for |
| --- | --- |
| [Alluvial material](alluvial-material.md) | Colours a terrain with wet channels and pale deposits, from the maps of an erosion. |
| [Biome palette](biome-palette.md) | Three ready palettes: coast, desert and ice. |
| [Blend textures](blend-textures.md) | Mixes two colours with a mask or in equal parts. |
| [Color grade](color-grade.md) | Changes the contrast of a colour. |
| [Colour carried by water](colour-carried-by-water.md) | Lets water drag the colours downhill along the streams. |
| [Colour weathering](colour-weathering.md) | Ages a colour with dirt in the hollows, worn edges and streaks. |
| [Contours](contours.md) | Draws the lines of equal height of a topographic map over a palette. |
| [Exposed rock](exposed-rock.md) | Shows bare rock on steep ground, over a ready palette. |
| [Gradient](gradient.md) | A ready palette from deep green to snow, by height. It is a quick look, with nothing to choose. |
| [Image palette](image-palette.md) | Takes the colours of a picture and spreads them by height. |
| [Land classes](land-classes.md) | Holds the map of what covers the ground, one colour for each class, and corrects it. |
| [Linear palette](linear-palette.md) | A palette with your own colours, from the valleys to the summits. |
| [Normals](normals.md) | Makes a normal map: the direction of the ground as colour, for materials in an engine. |
| [Satellite colour](satellite-colour.md) | Paints the terrain with natural colours measured on satellite images. |
| [Surface](surface.md) | Joins a height and a colour. It is normally the last node, and the one you export. |
| [Texture](texture.md) | Opens a picture as the colour of the ground. |
| [Texture layer](texture-layer.md) | Puts one colour over another and chooses where by altitude and slope. |
| [Water depth](water-depth.md) | Colours the water by its depth and the land by its height. |
| [Weathering](weathering.md) | Shows bare earth along the paths of the water, over a ready palette. |

## Simulations {#simulations}

| Node | What it is for |
| --- | --- |
| [Cumulative discharge](cumulative-discharge.md) | Adds up all the water that passed through each place during the rain. |
| [Erosion maps](erosion-maps.md) | Gives the maps of **Hydraulic erosion**: mud in the water, flow, wear or deposits. |
| [Flood](flood.md) | Rains on the terrain and gives the surface of the water that gathers. |
| [Glacial valley](glacial-valley.md) | A quick glacier that wears the high valleys. For U-shaped valleys across the terrain, use **Glacial valleys**. |
| [Glacial valleys](glacial-valleys.md) | Carves the terrain as ice does: wide valleys with a round floor. |
| [Glacier and sea](glacier-and-sea.md) | Builds a coast with a glacier that reaches the sea and breaks into floating ice. |
| [Hydraulic erosion](hydraulic-erosion.md) | Follows rain, moving water and mud, one step at a time. It gives fine detail, and you can stop and go on. |
| [Ice floes](ice-floes.md) | Gives the floating ice of **Glacier and sea** as a mask. |
| [Meandering river](meandering-river.md) | Finds the longest river of the terrain and lets its bends grow, move and break off. |
| [Pigment transport](pigment-transport.md) | Lets rain water carry the colours of a texture and mix them on the way. |
| [Plant colonization](plant-colonization.md) | A quick mask of where plants spread, by moisture and slope. For kinds of plants and gaps, use **Plant succession**. |
| [Plant succession](plant-succession.md) | Grows grass, shrubs, young trees and old forest, each after the other. |
| [Polar palette](polar-palette.md) | Colours the land, the sea and the ice of **Glacier and sea**. |
| [River bed](river-bed.md) | Digs a bed where most of the rain water passes. |
| [River erosion](river-erosion.md) | Lets rivers cut the terrain until the valleys join. It is the node that makes a landscape look real. |
| [Rockfall](rockfall.md) | Breaks stones off the steep faces and lets them roll until they stop. |
| [Rockslide](rockslide.md) | Makes steep ground fall and pile up at its foot. |
| [Snow depth](snow-depth.md) | Gives the depth of the snow of the simple **Snow** node as a mask. |
| [Snowfield](snowfield.md) | Covers the terrain with snow that slides, melts and drifts with the wind. |
| [Species competition](species-competition.md) | Colours the terrain with trees and grass that compete for space. |
| [Water depth mask](water-depth-mask.md) | Gives the depth of the water of a flood as a mask. |
| [Wind-blown sand](wind-blown-sand.md) | Lets the wind carry sand and build dunes. |

## Related

- [How nodes work](../terrain/nodes.md)
- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [Colour](../terrain/colour.md)
