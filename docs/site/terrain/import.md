# Bring heights and models from other programs

Start from a height file made in another terrain tool, or from a 3D model, and keep working with nodes.

## TL;DR

1. Drop the file on the graph. Heights: `.ter`, `.asc`, `.hgt`, `.tif`, `.exr`, `.r16`, `.raw`, `.r32` or 16-bit `.png`. Models: `.obj`.
2. Check **Peak elevation** and **Width** in the **Terrain** tab.
3. Connect the new node like any other landform.

## Bring heights from other terrain tools {#height-files}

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

## Import and export meshes {#meshes}

1. Drop an OBJ onto the graph or choose **OBJ model** and open the file in Properties. Choose Y or Z up and the file unit. Use triangles or convex polygons. The UI accepts up to 5 MB, 100,000 vertices and 120,000 triangles.
2. Projection takes the highest face at each sample. Caves, vertical walls and OBJ materials are lost. The longest horizontal dimension fills the terrain square. Set the export width to that distance in metres to retain scale.
3. Select a height output. Choose 5 m under **Mesh error target** and press Ctrl+E. Uniform grids use up to 129 samples per axis. Adaptive mode adds rows and columns up to the target or the limit of 200 per axis.
4. Extract terrain.obj or terrain.usda from the ZIP. Both use Y up, metres and UV coordinates. The mesh.max_error_m field in manifest.json measures maximum vertical deviation at terrain samples. If target_met is false, review the warning and use height.npy to preserve the exported grid.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The raw file is refused | raw grids have no header and must be square | export a square grid, or use TIFF or EXR |
| The terrain is too flat or too tall | the file does not say its heights in metres | set **Peak elevation** by hand |
| Caves are gone | a height grid keeps only the highest face | keep the cave as a separate mesh in the engine |

## Related

- [Formats](../export/formats.md)
- [How nodes work](nodes.md)
