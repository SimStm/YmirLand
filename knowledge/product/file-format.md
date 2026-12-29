---
type: Concept
title: Project file format
description: A project is a folder with a JSON document under the app's own extension, plus assets/ and exports/; envelope, validation, migration and the rules an app keeps when it replaces the demo items.
tags: [product, files, format]
---

# Project file format

Code: `ymirland/project.py`. Rule: `knowledge/rules/app-folder.md`. User page: `docs/site/guide/file-format.md`.

## Folder

```
projects/<name>/
  <name><PROJECT_EXT>   the document (JSON, UTF-8, 2-space indent, written atomically)
  thumbnail.jpg         final output in 3D, fixed camera (640x360, `portrait.py`)
  thumbnail-map.jpg     final output from above (320x320)
  assets/               files items point to (import_asset copies here, free name on clash)
  exports/              export_project output (safe to delete)
```

An app adds the sub-folders its content needs (`textures/`, `meshes/`…) and lists them here. Paths in the document are
POSIX and relative to the project folder; absolute paths and `..` are refused.

## Envelope

| Field | Value |
| --- | --- |
| `format` | `PROJECT_FORMAT` (`ymirland-project`; the rename script makes it `<slug>-project`) |
| `version` | `project.VERSION`, an integer for the **format** |
| `app` | `{name, version}` of the app that saved last |
| `name` | project name = folder name = file stem |
| `created`, `modified` | ISO 8601 UTC, set by `Project.save` |
| `preview` | optional `{view, map}`: the two JPEGs `thumbnail*.jpg` in base64 data URIs; first keys of the file, so the Explorer handler reads only its start. Left out of history snapshots and of feature answers |
| app content | the demo's `items` list; an app replaces it with its own keys |

`PROJECT_EXT` and `PROJECT_FORMAT` live in `ymirland/__init__.py`. Keep the extension unique to the app
(`.treegen.json` style is fine too) so the system and other apps can tell the files apart.

## Validation

`validate(doc)` returns every problem as `path: message` (empty = valid); `item_problems` checks one item, unknown
fields included. `save_project`, `update_item`… validate before writing: an invalid document is never written.
`validate_project` also checks that referenced files exist.

## Versions

Every format change bumps `VERSION` and adds one step to `migrate(doc)` (`while version < VERSION: step; version +=
1`), with a test fixture of the old version. `migrate` refuses a newer version with "update the app" (HTTP 409 /
exit 1). Opening migrates in memory; the file is rewritten on the next save.

## Replacing the demo

Keep: the envelope, `Project` (paths, load/save), `find_all`, `create` (empty or from a sample), `import_asset` (adapt
the item it adds), `validate` / `migrate`. Replace: `KINDS`, `COLORS`, `item_problems`, `new_document`, the demo
features in `api.py` (`add_item`, `update_item`, `remove_items`, `export_project` formats) and `web/src/items.ts`.

## Graph parameters

Optional graph.variables contains newline-separated numeric definitions. Each node may store an expression overriding amount and a resolution cap (0 inherits). Simulation nodes store iterations from 1 to 48 and optional rain, evaporation, sea, threshold or snowline percentages. The project stores model inputs. Reopening reproduces the run from its initial conditions.

## Mesh data

The modelYL node embeds OBJ text in model, stores Y or Z in up and a height conversion factor in metres. ZIP manifests record the mesh grid dimensions, error target and observed maximum deviation in metres. OBJ, USDA and XYZ share identical sample order.

## Groups, portals and stacks

The optional group field supports eight slash-separated segments. receiveYL.a references a portalYL index. Labels do not identify senders. stackYL.layers stores up to twelve unary filters with individual amount and disabled state. loops ranges from zero to twelve. swatchYL.colors stores two to twelve sRGB hex colours. transferYL samples a circular region in B and applies its relative elevation to A.

## Project-local history

.ymirland-history contains versions (document snapshots and summary JSON), queue (frozen job and summary JSON) and builds (timing reports). Identifiers combine nanosecond timestamps with random suffixes. A running job is claimed by renaming its .job to .working. Failed jobs revert to .job. A process crash may leave a .working file requiring manual recovery after confirming the process has stopped. Snapshots contain the document, not the external asset tree. Move the complete folder to preserve references.

## Engine bundles

The generic package stays available. Targets unreal, houdini and both require height output. Landscape uses the nearest supported square side among 64, 127, 253, 505, 1009 and 2017 with bilinear interpolation between the original endpoints. Decode unreal/height.r16 as unsigned little-endian samples using (code − 32768) × vertical_m / 32768 metres. Positive full scale rounds down by one code. The root R16 uses min/max normalization. Landscape JSON stores centimetre transforms. Three 8-bit layer maps sum to 255.

Houdini uses the root height.npy in metres, with three normalized float32 NPY masks and heightfield.json. Arrays are indexed by row south, column east. Origin refers to the first voxel centre. Preserve the whole extracted directory.

## Polar terrain

glacierYL (height), floesYL (mask) and polarYL (texture) take the same height A and optional source mask. Defaults are iterations 12, sea 30, snowline 45, drift 50, bearing 0, fragment 45 and freeze 38. Bearing uses integer degrees clockwise from east, iterations use 1–48 and the remaining sliders use integer percentages. The common seed determines the fracture pattern and local deviations from the mean current. The copy action applies slider values to polar nodes sharing both input indices. Expressions and resolution overrides remain node-local.

## Export memory report v1

Queue summaries and build reports can include memory. estimated_peak_bytes is base_bytes plus the larger of graph_bytes and package_bytes. The graph phase counts reachable nodes, resolves switches, reuses shared inputs and distinguishes per-node scratch from retained output grids. The package phase estimates the cost of full resolution data, cropped rasters, target layers and mesh serialization. Adaptive meshes use a budget of up to 200 vertices per axis. All figures are estimates using fixed coefficients.

Successful builds record measured_peak_bytes when available, and error_percent as 100 × (estimated / measured − 1). Windows uses PeakWorkingSetSize and Linux and macOS use ru_maxrss converted to bytes. Each ZIP is generated in a fresh process. The peak includes interpreter startup, inputs and native allocations. Browser, server and GPU memory are outside that measurement. Each process has a cold bake cache. Existing reports without memory remain readable.

## Exchange files

`formats` in `build_terrain` adds `height.exr` (one float channel, Y, ZIP), `height.tif` (float, deflate, GeoTIFF scale and origin in local metres, x east and y north), the same two for `mask` and for marked layers, and `terrain.glb` (glTF 2.0, metres, Y up, pictures inside). `manifest.json` gets `glb` with vertices, triangles and picture_side. Code: `ymirland/exchange.py`.

## Unity terrain grid v2

The optional tiles parameter is 0 (disabled), 1, 2, 4, 8 or 16 tiles per axis. This supplements any engine target. Each tile has 32 to 4096 intervals per side, rounded to the nearest power of two by overall interval count. When necessary the cropped domain is bilinearly resampled once before splitting. All tiles include their last row and column. A 513-wide field divided four ways yields 129 samples per tile.

unity/terrain.json describes columns, rows, resolution, tileSize, originX, originZ, baseY, height and spacing in local metres. Optional colorResolution (2–4097, a power of two since large-terrains so that engines can compress the picture with mip levels) gives the side of each tile PNG when it differs from resolution: a plain photo over the relief (surfaceYL fed by textureFile at 100%, no mask) keeps its native resolution in base-color.png (up to 8193 px, manifest base_color_side) and in the tile colours, whose edge texels are shared like the height samples. Its credits mirror the project sources. Tile files in unity/tiles are named column_row from the northwest corner, with column increasing east and row increasing south. R16 is little-endian unsigned row-major from north to south. Absolute height is baseY + code × height / 65535. PNG is the corresponding RGB base colour. Unity flips height rows on import. The root is at the southwest corner with X east and Z north. Each tile uses a TerrainLayer with half-texel offset to align the edge samples.

### Version 2

terrain.json has version 2 and encoding uint16-differences-deflate. unity/tiles/column_row.r16z replaces the R16: each row holds the difference to the sample at the left, the row above is subtracted from that, both modulo 65536; the signed results are folded (0, -1, 1, -2 become 0, 1, 2, 3), all low bytes come before all high bytes, and the whole is raw deflate. picture is png or jpg (jpg only for regions, quality 95, no chroma reduction). sea lists the tiles, as column_row, that are written with seaResolution samples and seaColorResolution pixels a side instead of the common ones. Version 1 has plain R16 and PNG in every tile; the importer reads both.

### Streamed refinement

tile_resolution overrides automatic sizing with 33, 65, 129, 257, 513, 1025, 2049 or 4097 samples per tile axis. Each output axis contains tiles × (tile_resolution − 1) + 1 unique samples. With 16 tiles and 2049 samples this reaches 32769. The graph still evaluates at its base resolution. A global crop is followed by independent output windows. Each window is calculated in strips of 128 rows and written directly into a temporary ZIP. The in-memory files helper remains available for small tests.

detail defaults to zero. Positive percentages require at least twice the source intervals. Nested seeded lattices at powers of two contribute slope-scaled displacement, with zero displacement at original vertices. A shared vertical range clips overshoot. Albedo is interpolated independently. unity/terrain.json records seed, detail and source offsets in samples. These options affect the Unity grid only. Increasing the density cannot recover measured information from a DEM.

## Hydraulic history

Optional node fields `phases` (ordered records of integer amount, rain, evaporation and iterations) and `hold` (boolean) travel in the graph. A held node renders the saved history only. An active node appends one editable pass. Expressions resolve before recording. The checkpoint_erosion action returns the replacement phases for the selected node. Set hold to true when applying the result. The cache under cache/erosion stores disposable raw fields and a checksum keyed by solver version, operator, inputs and recorded controls. Exports use the project recipe. Reset checkpoints before capturing an extension.

## Surface displacement

Optional final surfaceYL fields are overhang (0–25 percent of uncropped width), bearing (0–360 degrees clockwise from north), ledge (0–100 percent of relative elevation) and transition (1–100 percentage points). The mask modulates a smooth elevation ramp. The displacement manifest lists affected meshes, XZ direction and scale for lateral-distance.png. Full PLY stores little-endian float XYZ and ST followed by indexed triangles.

## Shared presets

The app home holds terrain-library.json in format ymirland.library/1. The presets array contains unique case-insensitive names, graph and terrain. Import merges all entries or none, preserving preset metadata. A revision belongs to the destination home. Read terrain_library for the current revision before import_presets or remove_preset. The initial revision is the string 0. cook_preset reads a collection directly without installing it. Notes and local fluid caches stay outside the collection.

## World coordinates

Optional graph.world contains signed cell x (east) and z (south) indices from -1000000 to 1000000 and integer width from 1 to 1000000 metres. World width overrides the local export profile width. The archive manifest records the cell origin in origin_east_south_m. Add origin_xz to obtain the crop origin. Geometry stays local. Unity terrain.json adds worldMode, cellX, cellSouth, cellWidth and fullCell. Direct Ridges and Noise Unity exports use a common zero base and relief range. Other outputs can use a local vertical range.
