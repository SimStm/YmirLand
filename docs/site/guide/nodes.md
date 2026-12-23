# Terrain nodes

Each node produces height, a mask or a texture. The **selected node** drives the views and opens in **Properties**. The node with the flag is the **final output**, which the export writes; [change it](#quick) from the right-click menu. Use the slider to explore and enter a number to reproduce an adjustment.

![Terraces and ridges connected to Mix](/images/ui/nodes.png)

## 1. Compare erosion on one ridge {#first}

1. Open a new project. Set seed to 42, peak to 1600, roughness to 60 and resolution to 513.
2. Click **Ridges** and orbit to inspect the outline. Select **Thermal** and raise erosion from 4 to 20. Steep peaks shed material onto nearby slopes.
3. Switch between nodes to compare. The first output retains the original. Return to Thermal and restore 4.

## 2. Mix terraces and ridges {#mix}

1. With **Thermal** selected, find **Terraces** in the library and click to insert. Use 8 to divide the height range into ten intervals.
2. Add **Mix**. Drag the Terraces output to **A** and Ridges to **B**. You can also pick sources in Properties.
3. Try B weights of 0, 50 and 100. Look for steps, average heights and the original ridges. One output can feed several inputs. The editor rejects cycles and incompatible types.
4. Drag nodes to organize them. Right-click to duplicate or disconnect. Double-click a height link to insert a thermal filter. Ctrl+Z undoes an edit.

## 3. Texture only the summits {#branches}

1. Select Ridges, add **Altitude mask** and set its threshold to 65. Inspect the white areas in 2D.
2. Add **Texture** and load a PNG or JPEG in Properties. Use **Mask file** to bring your own mask.
3. Add **Surface**. Connect Ridges to A, Texture to B and Altitude mask to Mask. At full strength the image appears in white areas. **Invert mask** swaps summits for valleys.
4. For real terrain, import a map region and send it to the graph. This replaces the graph with elevation, imagery and a surface. Save first to keep both versions. Retain the geographic ZIP with credits and vectors.

## 4. Draw a road {#draw}

1. Add **Path** and draw in 2D. Drag control points to adjust the curves.
2. Connect Ridges to A on **Road** and Path to Mask. Inspect the flattened strip in 3D. The grade follows a plane fitted to the path.
3. For freehand edits, connect **Sculpt** to your ridges and draw in 2D. Choose a brush width. Strength above 50 raises terrain, below 50 digs. Each node stores one stroke. Chain another to keep the previous stroke.

## 5. Choose quality and export {#help}

- **Resolution** controls terrain computation. **On-screen quality**, in **Display** on the view, controls the displayed mesh from 65 to 4097 samples per side, capped by resolution. Start at 129 and switch to 513 to inspect roads. Try lighting, shadows and wireframe.
- Graphs support 64 nodes and up to 8193 samples per side ([large terrains](#large-terrains)). The initial draft can change when computation finishes.
- Ctrl+S saves your project. Check that the flag is on the output you want and use Ctrl+E to export a ZIP. Height outputs include terrain and materials. Masks and textures export the corresponding raster. Draft builds use 257. Height region crops retain the original density.

## 6. Erode a slope with rain {#rain}

![Hydraulic erosion with rain and evaporation](/images/ui/hydroYL.png)

1. Connect **Mountain** to input A on **Hydraulic erosion**. Set 12 steps, rain 50 and evaporation 4%. Compare with 24 steps. Moving water picks up soil and deposits some of it downstream.
2. Connect **Brush mask** to Mask for a local spring. This controls rainfall location. Water can cross the painted boundary. Terrain edges are closed.
3. Connect **Cumulative discharge** and **Suspended sediment** to the original mountain in separate branches. Match settings and masks. Use **Flood** for the water surface. The depth mask saturates at 12% of vertical range.
4. In **Species competition**, vary moisture and sea level. The seed controls initial distribution. This produces a texture. **Plant colonization** outputs a coverage mask. Steps are model units without a physical time scale.

## 7. Reuse an expression {#variables}

Under **Variables and resolution**, enter base = roughness / 2. Set **Amount formula** to base + 5. At roughness 60 this gives 35. Clear the expression to restore the slider. Use one definition per line, decimal points and the operators +, -, * and /. The names seed, relief and roughness are reserved.

Choose 129 × 129 on the erosion node and 513 × 513 on the terrain. The filter receives a smaller grid and bilinear interpolation returns the output to the project grid. Recheck at final resolution because detail and transport scale change.

## 8. Import and export meshes {#meshes}

1. Drop an OBJ onto the graph or choose **OBJ model** and open the file in Properties. Choose Y or Z up and the file unit. Use triangles or convex polygons. The UI accepts up to 5 MB, 100,000 vertices and 120,000 triangles.
2. Projection takes the highest face at each sample. Caves, vertical walls and OBJ materials are lost. The longest horizontal dimension fills the terrain square. Set the export width to that distance in metres to retain scale.
3. Select a height output. Choose 5 m under **Mesh error target** and press Ctrl+E. Uniform grids use up to 129 samples per axis. Adaptive mode adds rows and columns up to the target or the limit of 200 per axis.
4. Extract terrain.obj or terrain.usda from the ZIP. Both use Y up, metres and UV coordinates. The mesh.max_error_m field in manifest.json measures maximum vertical deviation at terrain samples. If target_met is false, review the warning and use height.npy to preserve the exported grid.

## 9. Organize a mountain and repeat filters {#stack}

![Filter stack with two steps](/images/ui/stackYL.png)

1. Select Mountain and enter Fjord/Ridge under **Group / subgroup**. Open Groups in the Explorer to select members. Clear the text to remove a member without deleting its node.
2. Add **Portal**, name the output and click **Create receiver**. Change the receiver group to Fjord/Coast. **Go to source** returns to the sender. This link carries height and survives renaming.
3. From the receiver add **Filter stack**. Use the arrows to swap Terraces and Smooth. Smoothing last rounds the steps. Terracing last restores crisp edges.
4. Each checkbox enables one step. **Iterations** runs the entire sequence zero to twelve times. Zero returns the original input. Overall strength and the mask blend the final output. Use up to twelve filters per stack.

## 10. Transfer a ridge and colour elevations {#colors}

![Palette with editable swatches](/images/ui/swatchYL.png)

1. In **Transplant relief**, connect the destination terrain to A and a source mountain to B. Source X and Y select the centre of the donor region in B. Destination X and Y place it on A. Positions and radius are percentages of the grid.
2. Transfer subtracts a plane fitted to the source rim. Increase feathering to blend the ridge into the slope. The mask controls influence at the destination.
3. Add **Linear palette**. Pick one of four presets, click colours to edit them and reverse the order to swap valleys and summits. At strength 50, colours are evenly spaced by elevation and interpolated in linear light. Connect the output to B on Surface and height to A.

## 11. Compare and restore revisions {#history}

1. Save your project, change a node and save again. Open **History → Versions**. Each changed save keeps the previous document under .ymirland-history in the project folder.
2. Select a date to compare the seed and nodes by position. **Restore in editor** brings back the graph, terrain and notes. Ctrl+Z undoes the restore. Press Ctrl+S to write your choice to disk.
3. Move the entire folder with the project. Snapshots contain embedded images but external files remain references. History consumes disk space and has no automatic cleanup.

## 12. Queue builds {#queue}

1. Under **History → Builds**, click **Save and queue**. Change the selected node or profile and add another job. Each entry holds a copy of the document and settings at that moment.
2. Remove a pending job with ×. Click **Run queue** and keep the editor open. Jobs run in order and the queue stops on the first error. Failed entries remain available for retry or cancellation. To change parameters, cancel the job and add a new copy.
3. Open a build JSON report to inspect timings, options and diagnostics. On failure, check the stage and message. Memory in successful reports measures retained graph arrays.

## 13. Export a Landscape {#landscape}

![Select both engine formats in Properties](/images/ui/engines.png)

1. Start with **Highlands**. Select the final surface. In the **Output** tab of Properties choose **Unreal Landscape** or **Unreal + Houdini** under **3D target**. Set the full terrain width in metres before cropping.
2. Set the elevation range to cover every peak and valley. At ±2048 m the step is 6.25 cm. Keep the same range for later updates. Export and extract the whole ZIP.
3. From the unreal directory run `python landscape.py ../LandscapeImport`. Use an empty destination for the first run. In Landscape mode import **LandscapeImport/height.r16**. The root R16 has a different encoding.
4. Follow **unreal/README.md** for section counts, placement, scale and the three material layers. After changing terrain, run the script again on the same destination and reimport in the editor. Back up painted layers first. A change of grid or transform requires a new destination.

## 14. Return a painted mask from Houdini {#houdini}

1. Export **Houdini** or both targets. Extract the whole ZIP. Keep **height.npy** beside the houdini directory.
2. Set YML_BUNDLE to the extraction directory and paste the snippet from **houdini/README.md** into an empty Python SOP. Use **create** to make four volumes. For an existing aligned heightfield, use **update** with matching resolution and spacing. Recook after replacing the files.
3. Paint a mask over a recognizable peak. Use the **write_mask** example in the Houdini Python shell. In YmirLand add **Mask file**, load the new PNG and connect it to a mask input. Verify the peak before blending. Mask transfer uses 8 bits.

Both workflows are experimental. The adapters have local tests. Validation in the native editors is pending.

## 15. Build a polar island {#polar}

![Polar terrain and the two branches of its graph](/images/ui/polarPreset.png)

1. Save the current graph before choosing **Polar** in the library. A mountain feeds **Glacier and sea** for elevation and **Polar palette** for colour. Select the final surface to see them together.
2. Select the glacier. Lower the snow line to increase accumulation. Set sea ice to zero to isolate calving. If the glacier ends above the coast, raise the sea or lower the snow line. A source mask limits new ice. Fragments can travel beyond the mask.
3. Increase steps and drift, then compare a current of 0° (east) with 90° (south). Choose **Copy settings to polar outputs** to align nodes with the same terrain and mask inputs. This copies the sliders once. Select the surface again.
4. Add **Ice floes** and connect the same original mountain to A. Copy settings from the glacier again. Select the new mask for export or use it to mix two textures.

The simulation uses up to 257 × 257 cells. Higher output resolutions interpolate the result. Rigid fragments can stop against each other or the coast. Steps are artistic controls without a fixed duration.

## 16. Compare export memory {#build-memory}

1. Open the **Output** tab in Properties. **Estimated peak** includes the active graph, the export process and the package. Try a draft, a smaller area or a different 3D target. A crop still evaluates the full source grid.
2. Save a job to the queue. Its estimate stays with the saved settings. Run it and open **History → Builds** to compare the blue estimate and green measurement. Both bars use the same scale within each report.
3. Download the JSON for the byte counts. A negative error_percent means the estimate was too low. **Retained graph** describes arrays held after evaluation. The worker peak also includes temporary arrays and mesh generation.

![Peak memory in three build reports](/images/ui/finished.png)

The estimate is approximate. Leave headroom for the browser, server, GPU and other programs. The measurement covers one fresh export process. Older reports and some platforms may lack a measurement.

## 17. Connect multiple Unity Terrains {#unity-grid}

![Unity tile settings](/images/ui/unityTiles.png)

1. Select a height or surface output. Pick 513 samples and 2000 m width. Set **Unity tiles** to **4 × 4** and use the full area. Export the ZIP and extract it. Each of the 16 tiles covers 500 m with 129 samples per side. Adjacent tiles share the last sample.
2. Install the importer once in the Unity Package Manager. Choose **Install package from disk** and select **unity/Package/package.json**. Keep the package folder at a stable location outside Assets.
3. In the destination scene choose **Tools → YmirLand → Import Terrain Grid** and select **unity/terrain.json**. Save the scene. Move the grid root to reposition all tiles together. Keep scale at one.
4. Inspect the TerrainGrid component. **Reconnect Terrains** restores the links. A new import creates another asset folder and grid. Undo removes the scene objects while retaining the assets.

![Connected grid rendered after scene reload](/images/ui/unityGrid.png)

![Same tiles moved apart for inspection](/images/ui/unitySplit.png)

The second view temporarily moves the tiles apart for inspection. Heights and colours use the same borders. Each Terrain has a collider and one baked colour layer. Unusual crop sizes may be resampled. Increasing the tile count divides existing detail. The source grid still tops out at 2049 samples per axis.

## 18. Refine the Unity grid {#refinement}

![Per-tile resolution and displacement](/images/ui/refinedTiles.png)

1. Start with a 513-sample field and choose a **4 × 4** grid. Set **Tile samples** to 1025. Shared borders give 4097 samples per axis. A 2000 m terrain now has a spacing of approximately 0.49 m.
2. Leave **Procedural detail** at zero to interpolate the elevation data. To add synthetic ridges on slopes, try 42. The control appears when the output has at least twice the source intervals. Use the same seed to reproduce it. For a measured DEM, keep this setting at zero.
3. Export and import as in the previous section. The base graph, generic mesh and other engine packages keep their own resolution. The Unity textures use interpolated colour.

![4097 samples across sixteen Unity Terrains](/images/ui/refinedUnity.png)

The exporter writes one tile at a time. The uncompressed size is for height and RGB samples only. Allow extra memory and disk space when loading all Terrains in Unity. The maximum selectable grid has 32769 samples per axis. Start with a small grid to check the receiving project.

## 19. Reuse a branch as an extension {#extensions}

1. Save your project before trying the Highlands preset. Select the mountain and open **Library → Extensions → Example**. In Fjord Strata, choose the mountain as the height input, adjust Terraces and click **Insert nodes**. Four connected nodes appear in their own group.
2. Select the new surface and open **Create from selection**. Name the new extension Nordlys. Click **Create and install**. The external mountain becomes an input. Choose a different height to apply the same recipe to another branch.
3. Use the download icon to keep a JSON copy. Load it with **Open JSON** on another machine. The editor checks API v1 compatibility and port types. Up to 16 panels can be stored locally in this browser.

![Generated extension controls](/images/ui/extensionAuthor.png)

Turn off **Enable panel** to hide its controls. The trash icon removes the installed recipe. Inserted nodes remain editable and the project can be reopened without the extension. New slider values apply on the next insertion.

## 20. Resume hydraulic erosion {#checkpoints}

1. Connect the height output of **Mountain** to **Hydraulic erosion**. Select the erosion node and use 12 steps with rain at 50. Click **Save pass** and save the project.
2. Reopen the project. The preview shows the bed after 12 steps. Set rain to zero and raise evaporation. Click **Continue** to see how the remaining water and sediment move.

![Saved state after 12 steps](/images/ui/erosionSaved.png)

3. In **12 + 12**, the first number counts saved steps and the second counts editable steps. **Revert to saved** drops the preview. **Save pass** incorporates it. **Reset** clears the node history and runs from the input with current settings.

![Continuing with another 12 steps](/images/ui/erosionResume.png)

This also works with sediment, flooding, depth, runoff, channels and pigment. Each node holds up to 12 passes or 240 steps. The project holds 480 saved steps. The local cache speeds up resuming. Changing input, mask, texture or resolution replays the passes on the new grid. Export also replays the passes. Save the project to take the history to another machine.

## 21. Inspect the terrain in 8K {#photo}

1. Frame the terrain in 3D and adjust lighting. **Snapshot** saves the viewport. For a square image, click **2K – 8K**. Opening the preview stops the turntable.
2. Choose **8K** and watch the 64 tiles fill in. If memory is tight, click **Cancel** or choose **2K**. An 8192 × 8192 RGBA image takes 256 MiB before compression. The browser needs extra memory for the scene, display and PNG encoding.

![8K preview](/images/ui/photo8k.png)

3. Click **1:1** and scroll to inspect a slope. **Fit** restores the complete picture. **Save PNG** preserves transparency around the terrain and includes a credit strip for attributed geographic data.

![Actual size inspection](/images/ui/photoDetail.png)

Photo resolution controls image pixels. To add geometric detail, also increase terrain resolution and preview mesh density before opening the photo. In a local mountains test, summed browser working sets rose from 909 MiB before the test to a sampled peak of 2024 MiB during the 8K stage. This sum can count shared pages more than once and excludes dedicated GPU memory.

## 22. Shape an overhanging cliff {#cliff}

1. Save before choosing **Cliff · 2.7D** in the library. The preset replaces the graph. Mesa height enters port A on **Surface** and the texture enters B.
2. Select **Surface**. Try an offset of 16%. On terrain 2,000 m wide the summit moves up to 320 m. Direction starts at north at 0° and turns east at 90°. The optional mask limits both displacement and color blending.

![Cliff connections](/images/ui/cliff.png)

3. Click **Side view** in 3D. Raise ledge height to shift only the summit. Reduce transition to concentrate the bend. Inspect the mesh for intersections. Set offset to zero to disable displacement.

![Overhang silhouette](/images/ui/cliffSide.png)

Export with **Surface** selected. The ZIP includes the full grid with UVs in `terrain-full.ply`, simplified OBJ and USD meshes and XYZ points. Check `mesh.target_met` in `manifest.json` before using the adaptive mesh. Displacement applies at the 3D output. Heightmaps, terrain normal maps and native Unity Terrains retain the original relief. Import the OBJ as a mesh to show the overhang in Unity.

## 23. Share a terrain collection {#library}

1. Choose Cliff in the **Library** and adjust the Surface node. Open **My terrains**, enter Jotunheim and click **Store current terrain**. The local collection is independent of the open project.
2. Click **JSON** to download every preset. The file includes graphs, parameters, embedded masks and models, simulation history and credits. Review the contents before sharing. Collections support 32 presets up to 24 MiB in total.

![Local terrain collection](/images/ui/library.png)

3. In another installation, click **Import** and open the JSON. A duplicate name rejects the entire import. Use **Refresh** if the collection changed in another window.
4. Search for Jotunheim and click **Apply to project**. Both graph and settings change together. Notes stay in the current project. Use **Undo** to go back. Removing a preset leaves previously applied terrains intact.

![Cliff restored from a collection](/images/ui/libraryApplied.png)

Houdini exports include a Python helper for background preset processing. The preset covers the entire terrain even for cropped packages. See the README in the houdini folder to start, poll or cancel a job and load its layers into the compositor.

## 24. Connect independently exported regions {#world}

1. Select **Ridges** or **Noise** in the graph. In the **Terrain** tab of Properties enable **World grid**. Enter the column, row and width in metres. Press Enter to confirm each field. These are procedural region indices. Use the real map for geographic coordinates.
2. Export the entire cell to Unity with a 2 × 2 grid. Use the right arrow to step one column east and export again. Keep generator settings, seed, width, resolution and refinement identical. Each cell contains four Terrains.

![World coordinates in the editor](/images/ui/world.png)

3. Install the package from section 17 once and import each `unity/terrain.json`. The roots initially overlap. In the Hierarchy select the roots with the stationary anchor last. Choose **Tools → YmirLand → Join Selected World Cells**. Save the scene. To extend the region include all linked roots in the selection.

![Three regions with 12 Unity Terrains](/images/ui/worldUnity.png)

The importer checks seams before moving roots. One row south follows negative Unity Z. Placement uses integer cell differences. Keep the loaded region near the local origin. Distant regions do not stream automatically. If filters or erosion change the edges, export the whole terrain as one multi-tile grid.

## 25. Light the full grid and paint erosion {#lighting}

Choose **Alluvial material** in the library. Select the surface and, in **Display**, lower the on-screen quality to 129. Toggle full-grid lighting to compare the same geometry. Adjust sky occlusion to bring out gullies. Lighting changes shading only. Overhanging surfaces use mesh lighting.

![Full-grid normals and sky occlusion](/images/ui/lightGrid.png)

1. Follow the mountain into hydraulic erosion. The two erosion maps take the same **original** height input. Match their rain, evaporation, strength and iterations to the erosion node.
2. Select an erosion map. Flow sums outgoing water, wear sums material picked up and deposits sum material put down. Suspended sediment is the amount still in the water at the end. Each mask is normalized separately. Flow uses logarithmic compression.
3. Connect eroded height to A of Alluvial material, flow to B and deposits to the optional mask. Steeper slopes expose rock. Strength controls the dark wet tint and sandy deposits. Try disconnecting the deposit mask.
4. Feed the same eroded height and material to Surface. Export a 4 × 4 Unity grid. Base color is baked into each tile. The importer does not apply the separate normal and occlusion maps automatically. Scene lighting affects the result.

![Alluvial graph](/images/ui/alluvial.png)

![Unity grid after reload](/images/ui/alluvialUnity.png)

### Carve broad valleys

Select hydraulic erosion. Raise **Broad-scale erosion** to 85. A quarter-resolution pass adds only the elevation change before the full-resolution pass. Zero preserves the original single pass. Choose **Sync erosion and maps** to copy the simulation settings, resolution and strength expression to matching branches sharing the same height and rain mask. Saved phases are excluded. Select Surface again to see the material.

![Broad-scale control and matching branches](/images/ui/hydroSync.png)

## 26. Adapt the preview to camera distance {#distance}

1. Choose Mountains, set the mesh to 513 × 513 and enable **Distance-based detail**, both in **Display** on the view.
2. Zoom toward the peak. The triangle counter shows the current count and percentage of the full mesh. The editor keeps more triangles near rough slopes than on flat ground.
3. Lower the pixel tolerance to protect small features. Raise it to simplify more aggressively. This is an estimate based on camera distance and elevation error. All patches keep their shared edges.

![Distant mesh](/images/ui/lodFar.png)

![Closer mesh](/images/ui/lodNear.png)

The toggle starts off. It changes the preview only. Overhangs keep a fixed mesh. Quick photos capture the current viewport, while 2K–8K photos use the full selected mesh. Exports use the terrain build settings.

## 27. Take map buildings into Unity {#city}

1. Open **Real map**, select a small region and enable **OSM vectors** before extraction. Each side must be at most 0.1 degrees. Use **Overlay vectors** to check the image. Blue shows buildings and water, gold shows roads, and green marks land use and trees.
2. Save **city.json** or extract it from the geographic ZIP alongside **osm.json**. If Overpass is unavailable, the raster download still works.
3. Use the area as nodes. Keep the original Surface selected. Export a Unity grid at full extent. Both files carry the same map identifier.
4. Install the package and import the grid. Select its root, choose **Tools → YmirLand → Import City Buildings** and open **city.json**. Save and reopen the scene. Older projects without a map identifier require a fresh extraction.

![Offline map fixture with 44 buildings](/images/ui/city.png)

The Unity test adds a 45th building with a courtyard. Roofs are flat. The importer samples the lowest contour vertex and respects the minimum height of raised parts. Parts replace enclosing outlines. Incomplete parts can leave gaps. Water and land use are available in the data file only.

![Unity massing test with an open courtyard](/images/ui/cityUnity.png)

This command requests real data. Keep the provider credits and OpenStreetMap attribution in city.json.

```sh
python -m ymirland extract-area --south -23.56 --west -46.64 --north -23.54 --east -46.62 --vectors
```

### Surface roads

Select the grid root again and choose **Tools → YmirLand → Import Road Splines**. Pick the same city.json. The package uses Unity Splines 2.9.2. Each segment has an editable spline and a separate static pavement mesh. Between OSM nodes the road follows a centripetal Catmull-Rom curve through every node, so a bend drawn with few nodes comes out round and junctions stay joined. Turns sharper than 50° stay corners. Editing knots does not rebuild the pavement. Bridges and tunnels are skipped. Road import caps terrain pixel error at 1 and adds 20–29 cm clearance. Intersections overlap and have no traffic rules.

![Synthetic road network in Unity](/images/ui/roadsUnity.png)

### Arcade Road Builder

If the Arcade Road Builder asset is in the Unity project, **Import Road Splines** builds its road network instead: real intersections, crosswalks, lanes, bridges and a terrain cut and filled to fit the roads. It is a separate product and is not part of YmirLand; without it the roads above are used. Nothing has to be set up.

1. Import the terrain.
2. Import the roads. The network covers only the selected grid and carries the map credits.
3. Import buildings and trees, which then stand on the shaped ground. Imported before the roads, they stay at the old height and the Console warns you.

Undo removes the network and gives the relief back. To import again without undo, delete the roads of the network first and the network after them. Road tunnels are built too and open holes in the terrain; undo closes them. Two options in **Tools → YmirLand**, kept until the Editor closes: **Use Arcade Road Builder** (on) goes back to the YmirLand roads when off, and **Footways in Arcade Road Builder** (on) also builds footways, paths and steps; a pavement that only follows a street is left out.

### Road materials

Place a textures directory beside city.json before importing roads. Use road_asphalt_new for asphalt and unspecified surfaces, road_gravel for gravel, road_rural_dirt for earth and road_cobblestone for stone setts. Each folder accepts albedo.png, normal.png, ao.png and metallic_smoothness.png. The last map stores metallic in red and smoothness in alpha. The color repeats every four metres. Without albedo the importer uses a solid fallback.

### Plant AskrGarden trees

1. Export a tree as FBX from AskrGarden and drag the FBX into Assets in Unity. The example package includes Vegetation/english_oak.fbx and Vegetation/scots_pine.fbx.
2. Select the imported grid root. Open **Tools → YmirLand → Import Vegetation** and assign the FBX or a prefab in **Fallback model**. Optionally assign one per class in **Broadleaved**, **Needleleaved** and **Palm**.
3. Choose **Choose city.json and plant** and select the matching file. Save the scene. The model stays linked to its source asset.

Each tree takes the model of its leaf class. The class comes from the OSM genus or species, for example Pinus, Picea or Syagrus, and otherwise from leaf_type. Trees without a known class, or of a class with an empty slot, use the fallback model. Without a fallback they are skipped and the Console reports how many. Rows of trees (natural=tree_row) become one tree every 8 m. Generated forest trees follow the wood's leaf_type: a mixed wood alternates both classes and conifers grow 10 to 18 m. Height defaults to 7 m when missing. A second import creates another group. Undo the first import before replacing it. To fill wooded areas, enable **OSM vectors** and choose **Forest spacing** before extraction. Try 12 m first. A smaller spacing increases density. Leave it disabled to keep only mapped points.

Mint dots mark generated trees in forest and wood polygons. The grid includes random offsets and repeats for the same crop and settings. Heights from 6 to 12 m are estimates. Buildings, roads, water, polygon holes and nearby mapped trees exclude planting positions. The limit is 500 additional trees per extraction. Select a smaller region if the limit appears.

![Forest planting in a synthetic Unity scene](/images/ui/forestUnity.png)

![AskrGarden · Unity](/images/ui/oakUnity.png)

### Modular facades

1. Extract the sample and copy YmirLandKit into Assets. Keep the seven style folders intact.
2. Select the grid root and choose **Tools → YmirLand → Import Modular Buildings** instead of the massing command. Open city.json.
3. Inspect the children of a building. Each mesh groups modules sharing a finish. A new import creates a separate group.

Building use and floor count select the style. Apartment towers start at seven floors. When levels are absent, the importer estimates them from height. Generic buildings with neither height nor levels (common in footprints traced from imagery) get floors from their footprint: one under 150 m², two under 400 m², three under 1,200 m², otherwise four; houses stop at two. Modules fit the edges and repeat around courtyards. For buildings without courtyards whose footprint fills at least 85% of its rotated bounding rectangle, gabled, hipped and skillion roofs cover that rectangle within the total height. Small notches and bays therefore sit under the eaves. Orthogonal L, T and U footprints are split into up to four rectangles (sides of 3 m or more), each with its own roof. A wing's roof runs into the roof it joins, so the two meet in valleys instead of a notch. Roof rise is capped at 40% of the building height. Other footprints retain flat roofs. Fresh extracts favor an exterior edge facing a surface street within 100 m. Without a suitable street the longest exterior edge is used. This estimate does not verify pedestrian access. To keep dense cities light, window frames and sills appear on the three storeys nearest the street. Higher storeys, and walls less than 3 m from a neighbour, use a simpler window, and a wall that touches a neighbour has none up to that neighbour's roof. Turn on **Tools → YmirLand → Full Facade Detail** before importing to keep the frames everywhere. Each building has two levels of detail: beyond about 150 m the facade gives way to the plain mass with windows drawn on its walls, lit ones included. Raise LOD Bias in the project's Quality settings to switch farther away.

![Unity · YmirLandKit](/images/ui/modularOffice.png)

![Unity · YmirLand](/images/ui/roofDetail.png)

### Building materials

Keep textures next to city.json when extracting the sample. Each finish uses its matching folder, for example facade_brick_red, window_glass or roof_tiles_clay. The importer reads albedo.png as color, normal.png as a normal map and ao.png and metallic_smoothness.png as linear data. A missing albedo keeps the solid finish. Flat roofs repeat gravel every four metres. Window glass is transparent and glossy (Built-in Standard and URP Lit). Each glazed opening is cut through the wall. A dark window_interior backing sits 5 cm behind the glass, just outside the building shell, so neither the glass nor the lit windows ever show the wall. Doors stay opaque. building:material and roof:material pick the facade and roof finish (brick, concrete, glass, metal or render; tiles, metal or slate), and building:colour and roof:colour tint render, concrete, metal and roofs. Buildings with the same finish and a similar colour share one material. Tools > YmirLand > Lit Windows (Night) lights about a third of the window interiors with a warm glow (shop fronts twice as often). The choice per window is stable, so the same city.json lights the same windows on every import. Scripts set CityImporter.LitWindows to a share between 0 and 1. The glow is emission, so it also bakes into lightmaps.

![Unity · PBR](/images/ui/pbrHouse.png)

## 28. Use optional sources with an API key {#keys}

The real-map extract works without any key: Terrarium elevation, Sentinel-2 imagery and OpenStreetMap vectors. Optional providers add sharper data when you have an account with them.

1. Open **Preferences → API keys**. Each row shows what the provider adds (elevation, imagery or textures), whether a key is saved and the last test.
2. Paste the key and choose **Test and save**. YmirLand asks the provider first; a refused key is not saved. **Test** repeats the check later and **Remove** forgets the key.
3. In **Real map**, pick **Elevation** (MapTiler or OpenTopography COP30) and **Imagery** (MapTiler Satellite). **Image detail** ×2 to ×8 fetches imagery from deeper zooms, so the texture is sharper than the height grid. Up to 64 image tiles per extract.

![Preferences, API keys tab](/images/ui/prefs-keys.png)

The key is sealed for your Windows user (DPAPI) in `config/keys.json` inside the app folder and is never shown back, not even to the CLI or MCP tools: they see the last four characters. A variable such as `YMIRLAND_KEY_MAPTILER` wins over the saved key and is never written. Each extract lists its sources in `metadata.json` (`sources`, `credits`). Keyed providers have their own terms: read them before you publish a game or a map that uses their data. The MapTiler Cloud terms (read on 2026-12-22) forbid exporting map content without a written agreement and limit the free plan to non-commercial use.

With an OpenRouter key, `ymirland-cli generate-texture road_cobblestone --subject "grey granite setts, wet"` (or the MCP tool `generate_texture`) asks an image model for the material, makes it tileable and writes `textures/road_cobblestone/albedo.png` and `normal.png` in the app folder. Copy that folder next to city.json and the Unity importer uses it. Each call is billed to your OpenRouter account.

## 29. Fill missing buildings with Overture Maps {#overture}

In many cities OpenStreetMap still lacks buildings. Overture Maps publishes the OSM buildings plus footprints traced from imagery (Google Open Buildings, Microsoft ML Buildings and others), with no key.

1. In **Real map**, turn on **Vectors** and set **Buildings** to **OpenStreetMap + Overture**.
2. Get the area. YmirLand reads only the Overture tiles the area needs, from the latest release.
3. OSM buildings stay as they are. When Overture has a height, floor count or roof shape for one of them and OSM does not, the tag is filled in. Buildings missing from OSM are added with the id `overture:<GERS id>` and a `source` tag naming the dataset. A footprint more than 30% under an OSM building is skipped, so no building appears twice.

`metadata.json` reports the counts under `overture` (`added`, `enriched`, `skipped`, `release`) and adds the Overture credit. The buildings theme is ODbL 1.0, like OpenStreetMap. If Overture cannot be reached, the extract keeps the OSM buildings and records `overture.unavailable`. Areas are limited to 16 tiles at zoom 14 (any area up to about 7 km across at the equator; tiles shrink toward the poles).

Example: a 450 m block in Goiânia (Brazil) has no buildings in OSM. With Overture it gets 242, and the Unity importer builds them as modular buildings.

## 30. Sharpen US relief and imagery with USGS 3DEP and NAIP {#usgs}

The default relief (Terrarium) carries about 30 m of real detail across most of the world, so zooms past 14 mostly add smooth samples. In the United States, the USGS 3D Elevation Program publishes lidar elevation (1 m over most of the country, 10 m elsewhere), with no key and in the public domain.

1. In **Real map**, set **Elevation** to **USGS 3DEP**.
2. Raise **Zoom** to 16 or 17 (Terrarium stops at 15). At zoom 16 a pixel is about 1.9 m in San Francisco; at 17, about 0.9 m. The 16-tile limit still applies, so zoom 17 covers about 600 m.
3. Get the area. YmirLand asks the USGS service for one float GeoTIFF over the tile frame and resamples it to Web Mercator.

The extract credits USGS in `metadata.json`. Gaps in the data (sea next to covered land) take the height of the ground around them. Outside the United States the service has no data, and the extract stops with "USGS 3DEP covers the United States only".

Example: around Twin Peaks (San Francisco, 880 m), Terrarium at zoom 15 gives 3.8 m pixels; USGS 3DEP at zoom 16 gives 1.9 m pixels, with road cuts, terrace edges and ridge crests that Terrarium blurs.

Sharp relief under 10 m Sentinel-2 imagery looks blurred. For the same areas, set **Imagery** to **NAIP**: aerial photos of the United States (0.3 to 1 m, USDA National Agriculture Imagery Program through USGS, public domain, no key). With **Image detail** ×4 at zoom 16, a texture pixel is about 0.5 m. NAIP goes up to image zoom 19. Outside the United States the service returns black images, and the extract stops with "NAIP covers the United States only".

Area photos are saved as JPEG (`texture.jpg` in the ZIP), so ×4 and ×8 details stay under the 6 MB image limit of a graph. When the area goes straight to the terrain (photo over the relief at 100%, no mask), the export keeps the photo at its own resolution in `base-color.png` and in the Unity tile textures, even with a smaller terrain size. Example: 1.4 km with NAIP ×4 and a 1025 terrain gives a 2984 px photo (about 0.5 m per pixel) over a 1.4 m height grid.

## 31. Dutch lidar relief with AHN {#ahn}

In the Netherlands, Terrarium is almost flat noise: the country has little relief, and 30 m data cannot show dikes, quarries or road embankments. AHN (Actueel Hoogtebestand Nederland) is the national lidar terrain model, 0.5 m, CC0, with no key, served by PDOK.

1. In **Real map**, set **Elevation** to **AHN**.
2. Use **Zoom** 16 or 17. At zoom 16 a pixel is about 1.5 m in Maastricht.
3. Get the area.

AHN is a ground model: under buildings and water it has no data. YmirLand fills each gap from the ground around it and smooths the fill, so a footprint leaves no step. Outside the Netherlands the extract stops with "AHN covers the Netherlands only".

Example: Sint-Pietersberg in Maastricht (1.1 km). At zoom 15 Terrarium shows soft hills between 46 and 103 m. AHN at zoom 16 shows the quarry wall, Fort Sint Pieter, the paths and the banks of the Jeker.

## 32. French relief with IGN RGE ALTI {#ign}

In France, set **Elevation** to **IGN RGE ALTI**: the national terrain model from IGN, 1 m in most of the country and 5 m in parts of the mountains, under Licence Ouverte 2.0, with no key, served by the Géoplateforme. Zoom goes up to 17.

The service reprojects its Lambert-93 grid with nearest-neighbour sampling, so rows and columns repeat, and more so where the model is 5 m. YmirLand detects the repeats, rebuilds the grid between the real lines and smooths it at the scale of the enlargement, so slopes come out without terraces. The same correction applies to any GeoTIFF source that repeats lines. Outside France the extract stops with "IGN RGE ALTI covers France only".

Example: the Chamonix valley side under the Mer de Glace (1.1 km, 1,023 to 1,682 m). Terrarium at zoom 15 shows soft slopes; IGN at zoom 16 shows the streets and buildings of the valley floor, a railway embankment and the folds of the slope.

## 33. German relief with DGM1 NRW {#nrw}

In North Rhine-Westphalia, set **Elevation** to **DGM1 NRW**: the state's 1 m lidar terrain model from Geobasis NRW, under the Data Licence Germany Zero 2.0, with no key. Zoom goes up to 17. Germany has no single national service: each state publishes its own DGM1, so this source covers NRW only. Outside it the service refuses the box and the extract stops with "DGM1 NRW covers North Rhine-Westphalia only".

Example: Drachenfels in the Siebengebirge, above the Rhine (1.1 km, 47 to 324 m). Terrarium at zoom 15 shows two soft hills; DGM1 at zoom 16 shows the cliffs, the old quarries, the vineyard terraces, the forest paths and the railway along the river.

## 34. Aerial photos in the Netherlands, France, Germany and São Paulo {#aerial}

Where a national lidar source covers the area, a national aerial photo usually does too. Set **Imagery** to:

- **PDOK Luchtfoto** in the Netherlands (Beeldmateriaal Nederland, CC BY 4.0);
- **IGN BD ORTHO** in France (Licence Ouverte 2.0);
- **NRW DOP** in North Rhine-Westphalia (Geobasis NRW, Data Licence Germany Zero 2.0);
- **Bayern DOP** in Bavaria (DOP40, Bayerische Vermessungsverwaltung, CC BY 4.0);
- **GeoSampa** in the city of São Paulo (2020 orthophoto, Prefeitura de São Paulo, CC BY-SA 4.0). The licence is share-alike: if you publish work made from this photo, credit the city and keep the same licence. The city has no matching lidar source here, so the relief stays with a world source.

All are keyless and go up to image zoom 19 (**Image detail** ×8 at zoom 16), with pixels between 0.1 and 0.6 m. YmirLand asks for one Web Mercator image per tile, like NAIP. Outside the coverage the services return a flat image, and the extract stops with "… covers … only". A pair that matches the earlier sections: AHN with PDOK, IGN RGE ALTI with IGN BD ORTHO, DGM1 NRW with NRW DOP, DGM1 Bayern with Bayern DOP.

On a border the services paint the outside pure white or black. Where a tile has such pixels, YmirLand asks the service for a small transparency mask, so snow and white roofs stay, and fills the outside from Sentinel-2 (EOX), which is then credited too. The fill is coarser (10 m), but the area has no blank patch.

## 35. Bavarian relief with DGM1 Bayern {#bavaria}

In Bavaria, set **Elevation** to **DGM1 Bayern**: the state's 1 m lidar terrain model from the Bayerische Vermessungsverwaltung, under CC BY 4.0, with no key. Zoom goes up to 17. The state publishes it as 1 km tiles in UTM zone 32 (EPSG:25832); YmirLand downloads the tiles that cover the area (at most 25, so 25 km²) and samples them at each pixel. Pick a smaller area or a higher zoom if it asks.

Areas on the border are common in the Alps. Where DGM1 has no data (Austria, Czechia, the neighbouring states), YmirLand fills in from Terrarium and blends the two over 16 pixels on the Bavarian side, so the border leaves no cliff; both sources are then credited. An area with no Bavarian tile at all stops with "DGM1 Bavaria covers Bavaria only".

Example: the Zugspitze summit on the Austrian border (1.1 km, 2,170 to 2,962 m). Terrarium at zoom 15 shows a soft massif; DGM1 at zoom 16 shows the ridges, the gullies and the summit at 2,962 m, with the Austrian side from Terrarium.

## 36. Buildings and roads without Overpass {#overture-source}

The public Overpass servers are often busy (502, 504, or a web page instead of data). Overture Maps publishes the OpenStreetMap features, plus building footprints traced from imagery, as files that YmirLand reads with DuckDB, with no key.

![Real map after Overpass failed: the notice names the source that was used](/images/ui/vectorSources.png)

1. In **Real map**, turn on **Vectors**. **Roads and buildings** is the main source and **If it fails, use** is its fallback. The default is **OpenStreetMap · Overpass** with **Overture Maps** in reserve.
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

## 37. World relief from Copernicus DEM {#copernicus}

Copernicus DEM GLO-30 covers the world at about 30 m, from the public AWS bucket, with no key.

1. In **Real map**, set **Elevation** to **Copernicus GLO-30 · AWS**. The tile zoom goes up to 14.
2. **Import area**. Only the parts of the files that the area needs are downloaded, and they are cached.

It is a **surface** model: tree crowns and buildings are part of the heights. In a city or a forest, the ground is lower than what you get. The ocean is 0 m. A few countries (Armenia and Azerbaijan among them) are not released at 30 m; YmirLand uses the 90 m model there.

Terrarium stays the default. In the same São Paulo area the two agree closely (correlation 0.96); Copernicus is 5.7 m lower on average and reads 733 to 822 m, against 739 to 835 m.

The licence asks for this notice, which YmirLand adds to the metadata and shows on the view: "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved". The organisations in charge of the Copernicus programme do not incur any liability for its use.

## 38. Insert and connect nodes faster {#quick}

1. With the pointer over the graph, press **Tab** or click **+**. Type a name or its initials and, if you like, the
   amount: `re 70` inserts **River erosion** at 70. **Enter** inserts it at the pointer, connected to the selected node.

![Insert node by name](/images/ui/quick-insert.png)

2. An input that still needs a source is marked on the node. **Connect for me** links the free inputs to the nearest
   node of the right type.
3. The **final output** is the node with the flag; it is what the export writes. The selected node only drives the
   views. Right-click a node and choose **Use as final output** to move the flag.
4. **Export too** adds the maps of other nodes to the ZIP, in the `layers` folder.

## 39. Colour a terrain from satellite palettes {#surface}

![Satellite colour with its ramps](/images/ui/colour-ramps.png)

1. Connect a height to **Satellite colour** and choose one of the 40 ramps, grouped by landscape. The colours follow
   altitude, slope, water flow or hollows; connect a mask to make them follow it instead. **Grain** and **Natural
   variation** break up the bands. The ramps were measured on open Sentinel-2 images (EOX, CC BY 4.0).
2. **Texture layer** puts colour B over colour A. Connect the relief to C to choose where by altitude and slope. Blend
   modes work as in an image editor.
3. **Colour weathering** adds dirt in the hollows, worn edges and streaks. **Colour carried by water** drags the colours
   downhill along the streams.
4. **Altitude and slope** makes the same kind of selection as a mask, with the direction the slope faces.

## 40. Erode with rivers and cover with snow {#rivers}

1. **River erosion** cuts connected valleys. **Kind** chooses **Open valleys**, with clean plains and filled basins, or
   **Fine gullies**. **Large valleys** and **Fine valleys** set the scale, **Downcutting** how
   deep the rivers go, **Deposition** how much settles, and **Angle of repose** how steep the banks stay. Change
   **Variant** for another drainage with the same settings. **Fill valleys** spreads the sediment over the valley floors
   as nearly level ground. For debris below cliffs, add **Rockslide** and set **Kind** to **Scree slopes**: the crests
   stay sharp and the material rests at the **Angle of repose**. **Rest at the angle** settles every slope at that
   angle and fills the creases with fine debris.
2. **Snowfield** adds snow above the **Snow line**. **Avalanches** moves it off steep slopes, **Melting** takes more from
   the side facing the sun, and **Wind** piles it up in the lee. **Bury detail** lets a thick pack hide the relief, and
   **Deep snow** adds up to three times as much.
3. Both have **Maps of this simulation** in Properties: flow, wear and deposits, or snow and avalanches. One click
   inserts the map as a mask that uses the same run, so nothing is computed twice.
4. **Levels** changes the range and curve of a height, **Combine heights** joins two with nine modes, and **Cells**
   makes peaks, cracks or plates.
5. For rock, **Rock layers** cuts tilted steps, **Rock slabs** breaks blocks through the slopes (raise **Cover the
   terrain** to break all of it into ledges), and **Fractures** opens cracks. **Glacial valleys** carves as ice does:
   **U-shaped valleys** or a **Wide ice sheet**. **Ramp** makes a slope, a cone or a dome to start from.
6. **Mountain**, **Ridges**, **Volcano**, **Canyon** and **Archipelago** have a **Kind**. **Natural (ridges and valleys)**
   raises the ground while rivers cut it, so the shape starts with connected valleys. **Classic** is the earlier shape;
   saved projects keep it, and tiled worlds always use it.

These nodes are numerical models tuned for looks. They do not predict a real place.

## 41. Bring heights from other terrain tools {#height-files}

Drop a height file on the graph, or insert **Height file** and choose it in Properties.

| File | Notes |
| --- | --- |
| `.ter` | Terragen terrain, with its heights and width |
| `.asc` | Esri ASCII grid; gaps are filled from the ground around them |
| `.hgt` | SRTM tile; name it like `S23W044.hgt` for the right width |
| `.tif`, `.tiff` | 16-bit or 32-bit float |
| `.exr` | first channel of a flat file, without compression or with ZIP |
| `.r16`, `.raw`, `.r32` | square grid with no header, little-endian |
| `.png` | 16-bit grey |

When the file says its heights and width in metres, YmirLand fills them in; otherwise black to white
spans the terrain height set in the **Terrain** tab. A grid that is not square keeps only its middle. Up to 40 MB in the app and 256 MB with
`ymirland-cli read-height-file --file Hills.ter`.

These are the open formats most terrain tools export. Project files of other tools (their nodes and settings) are not
read.

## 42. Keep importing when a map service is down {#fallbacks}

Relief, image and roads each have a main source and fallbacks. A fallback is asked only when the source before it fails.

1. In **Real map**, under **Sources and quality**, choose **Elevation** and **Imagery**. **If it fails, use** below each one is its fallback. The defaults need no key: **Terrarium** then **Copernicus GLO-30**, and **Sentinel-2 · EOX** then **Sentinel-2 · AWS**.
2. **And then** adds one more. **None** turns the fallbacks off: if the main source fails, the import stops and says why. The choice is remembered on this computer.
3. **Import area**. When a fallback was used, **Area ready** says which source failed and which one answered. Point at the notice to read the reason.

Only sources that can cover the area are offered as fallbacks. If the fallback cannot be as detailed as the image you asked for, the image keeps its size and has less detail.

**Sentinel-2 · AWS** can also be the main image. It reads recent Sentinel-2 scenes (2021 onward) instead of the 2016 mosaic: about 10 m per pixel, with a clear sky and a high sun first. One scene can still have a small cloud, and an area may be at most 1.5 degrees wide. Copernicus as a fallback is a surface model: tree crowns and buildings are part of the heights.

From the command line: `ymirland-cli extract-area ... --elevation terrarium --elevation-fallbacks="copernicus" --imagery eox --imagery-fallbacks=""`. An empty list means no fallback. `metadata.json` names the sources used in `sources` and lists what failed in `elevation_failures` and `imagery_failures`.

## 43. Add your own map source {#own-sources}

Many cities and agencies publish photos and relief that YmirLand does not list. Add their service once and use it like the others.

![Your map sources, with a service that answered](/images/ui/own-sources.png)

1. Put the box over a place the service covers. The test uses the centre of the box.
2. In **Real map**, choose **Your map sources…**.
3. Fill in **Name**, what it **Gives** (imagery or elevation) and the **Service**:
   - **Tiles (XYZ)**: an address with `{z}`, `{x}` and `{y}`, or `{-y}` when rows count from the south;
   - **WMS**: the address of the service and the name of the **Layer**, as listed in its GetCapabilities document.
4. For elevation, tiles hold metres as colours: choose **Terrarium** or **Terrain-RGB**. A WMS must send a GeoTIFF with heights in metres.
5. If the service needs a key, write `{key}` in the address where it goes and fill in **Key**.
6. Write the **credit line** its licence asks for, confirm that its terms let you download and export the data, and choose **Test and save**. Nothing is saved when the service does not answer.

The new source is selected at once, and it can also be a fallback. Where it has no tiles, Sentinel-2 or Terrarium fills in. Past its **deepest zoom**, its tiles are enlarged.

**The rights are yours to check.** Many commercial services (Google Maps, Mapbox, HERE and others) forbid storing or exporting their data, even with a paid key. Your credit line and the date you confirmed the terms are saved with every area made from the source.

The key is sealed like the other API keys, only travels over HTTPS and is never shown again. Addresses on your computer or local network are refused, redirects included, and a system proxy is not used.

From the command line: `ymirland-cli add-source "My city" --kind imagery --service wms --url https://example.org/wms --layer ortho --credit "City of Example, CC BY 4.0" --rights --lat -23.5 --lon -46.6`, then `--imagery custom:my-city`. `list-sources`, `test-source` and `remove-source` manage them. MCP clients can use a source but not add one: a person has to confirm the terms.

## 44. Break the rock and let it fall {#rockfall}

1. Add **Rock layers** after a landform. **Tilted sheets** draws long beds across the whole terrain, flat ground too, with a few faults; **Steps** follows the altitude, as before. **Relief strength** goes past the natural size: at 100 the layers reshape the terrain.
2. In **Fractures**, **Shifted blocks** makes each piece between the cracks sink and lean on its own.
3. Add **Rockfall** last. Pieces break off faces steeper than the **angle of repose**, roll down and stop. Small ones pile up as gravel; large ones stay as single stones.
   - **Number of stones** goes up to 120,000 pieces, each followed on its own. **Stone size** is the largest one.
   - **Bounce** sends them further and spreads them sideways.
4. Under **Maps of this simulation**, add **Stones**, **Gravel**, **Paths** or **Scars** as masks, for example to colour only the debris.

Stones and slopes are measured in metres: they use the ground width of the terrain. A stone smaller than one sample only counts as gravel, so raise the resolution to see small stones. For the same reason, River erosion in **Open valleys** softens the banks of terrain that is tall for its width.

## 45. Dunes, wandering rivers and plants {#dunes-rivers-plants}

Three simulations change the terrain and leave maps to colour it. Add each map as a mask under **Maps of this simulation**. Sizes and slopes are measured in metres, so the ground width of the terrain matters.

**Wind-blown sand** carries sand from the side the wind blows from.

1. Set **Wind from** with the compass: 270 is a west wind. The long side of every dune faces it.
2. **Amount of sand** goes from single dunes on bare rock to a sea of sand. **Dune size** is the distance between crests.
3. **Turning wind** makes it blow from two sides in turn, which breaks long crests into shorter, crossed ones.
4. Behind a hill the air is calm and sand piles up there. **Calm air** is that zone; **Sand** and **Dune crests** are the other maps.

**Meandering river** finds the longest river of the terrain and lets it move. Bends grow, shift downstream and are cut off.

1. **Time to move** is how long the river had. **River width** also sets the size of the bends.
2. **Firm hillsides** keeps it inside its valley. A mask on the node says where the banks may give way.
3. Maps: **River water**, **Old beds** (brighter where the river passed last), **Oxbow lakes**, **Flood plain** and **Sand bars**. On steep ground a river runs straight, so it starts to wander where the slope gets gentle.

**Plant succession** grows grass, then shrubs, young trees and old forest, each preparing the ground for the next.

1. **Steps** is the time. **Tree line**, **Water line** and **Moisture** say where plants can live; slopes that face **Sun from** are drier.
2. **Dead zones** opens gaps from storms, fire and drought. Grass comes back there first. They are also a map.
3. **Canopy height** raises the terrain under the trees. At 0 the height does not change and only the maps are made.

## 46. Large terrains and the graphics card {#large-terrains}

River erosion, snow, slopes that slide and the water nodes run on the graphics card when the computer has one. The result is the same as the processor's, except for differences too small to see. **Preferences → General** shows the card and lets you turn it off.

1. In **Properties → Terrain**, set **Resolution** to 4097 or 8193.
2. The views stay quick: they compute up to 2049 samples. To see 4097, choose it under **Quality** in **Display**.
3. **Export** computes the whole size. Look at **Estimated peak** in **Output** first.

On a computer with an RTX 3060 Ti, exporting the **Mountains** template with every extra file took 28 seconds at 2049, less than 2 minutes at 4097 and 7 minutes at 8193, with 9 GB of memory. The erosion was 6, 12 and 29 seconds of it.

- Above 4097, rivers are drawn at 4097 and the terrain adds its own fine relief.
- **Rock slabs**, **Fractures**, **Colour carried by water** and **Colour weathering** run on the processor and take several minutes at 8193.
- A graph may hold a third of the computer's memory at a time. If the app says to reduce the resolution, use a smaller size or fewer nodes with textures.
- A Unity terrain has at most 4097 samples per side: use **2 × 2** tiles for 8193. An Unreal Landscape is made at up to 2017.

From the command line: `ymirland-cli graphics-card` shows the card and `ymirland-cli graphics-card --no-use` turns it off.

## 47. Send heights to other programs {#exchange-formats}

In **Properties → Output**, mark the files to add to the ZIP under **More files in the ZIP**:

| File | What it holds | Use it for |
| --- | --- | --- |
| `height.exr` | heights in metres, 32-bit | displacement in Blender, Houdini, Maya and compositors |
| `height.tif` | heights in metres, 32-bit, with the metres per sample | maps and other terrain tools |
| `terrain.glb` | mesh with colour, roughness, shade and relief | web pages, Blender, Godot and viewers |

- A mask output gives `mask.exr` and `mask.tif`, and nodes marked for export get theirs in `layers/`.
- The 32-bit files keep every digit; the 16-bit PNG and R16 have 65,536 steps between the lowest and the highest point.
- The GLB mesh has 513 vertices per side, or the ones chosen by **Mesh error target**. Finer relief is in its normal map. Its pictures have up to 4097 pixels per side.
- The app also reads `.exr` heights: add them like the other [height files](#height-files).

From the command line: `ymirland-cli build-terrain Fjord --formats '["exr","tiff","glb"]'`.
