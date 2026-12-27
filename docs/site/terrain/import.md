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

## Bring a 3D model {#meshes}

1. Drop an OBJ on the graph, or add **OBJ model** and open the file in **Properties**.
2. Choose which axis points up, **Y** or **Z**.
3. Choose the unit of the file.
4. In the **Terrain** tab, set the **Width** to the longest side of the model, in metres.

| Limit | Value |
| --- | --- |
| File size | 5 MB |
| Vertices | 100,000 |
| Triangles | 120,000 |

The terrain takes the highest face at each point. Caves, vertical walls and the materials of the OBJ are lost. Faces must be triangles or convex polygons.

## Export a light mesh {#mesh-export}

1. Select a height.
2. In **Properties → Output**, set **Mesh error target** to 5 m.
3. Press `Ctrl+E`.
4. Take `terrain.obj` or `terrain.usda` from the ZIP. Both have Y up, metres and UVs.
5. Open `manifest.json` and look at `mesh.max_error_m`, the largest height difference.

If `target_met` is false, the mesh reached its limit of 200 lines per side before the error you asked for. Use `height.npy` when you need every height.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The raw file is refused | raw grids have no header and must be square | export a square grid, or use TIFF or EXR |
| The terrain is too flat or too tall | the file does not say its heights in metres | set **Peak elevation** by hand |
| Caves are gone | a height grid keeps only the highest face | keep the cave as a separate mesh in the engine |

## Related

- [Formats](../export/formats.md)
- [How nodes work](nodes.md)
