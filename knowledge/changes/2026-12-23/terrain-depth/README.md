# Terrain depth: rock, view, sand, graphics card and exchange formats

Five steps of the [checklist](../../../roadmap/in-progress/terrain-depth/README.md). User guide: sections 44 to 47 of
`docs/site/guide/nodes.md` and "See more of the terrain" in `interface.md`.

## New nodes and settings

| Node | New | Code |
| --- | --- | --- |
| `bedsYL`, `jointsYL` | tilted sheets, relief strength, shifted blocks | `rock.py` |
| `rockfallYL` | pieces that break off, roll and rest; four maps | `rockfall.py` |
| `erodeYL` | banks soften on terrain that is tall for its width in metres (`ground`) | `erosion.py` |
| `windSandYL` | dunes from a wind direction, calm air behind hills | `sand.py` |
| `meanderYL` | a river that bends, cuts itself off and leaves old beds | `meander.py` |
| `plantsYL` | grass, shrubs, young and old trees in a chain; dead zones | `plants.py` |

## View

`relief.ts`, `denseMesh.ts`, `lightField.ts`, `valleyFog.ts`, `walk.ts`: up to 4097 samples a side with patches that get
coarser far away, two bounces of light between slopes, fog with height and sun rays, a walking camera. Above 1025, the
server sends 16-bit heights instead of a list of numbers.

## Graphics card

`gpu.py` runs `incise`, `carve`, `settle`, `slip`, the snow slides, `simulation.hydro`, `slide` and `terrain.relax`
through WebGPU (`wgpu`, BSD-2; wgpu-native, MIT). Each caller asks `gpu.attempt(size, work)` and goes on with the processor
when it returns None: no card, no library, grid below 257, `YMIRLAND_GPU=0`, or a failure in the middle (the random
generator goes back to where it was).

- One step differs by about 1e-6 of the range. Over several steps a few cells pick another receiver, and the mean difference
  reaches about 3e-4. Tests: `tests/test_gpu.py`.
- Rivers need no order on the card: every cell jumps twice as far downstream each round (pointer jumping). The bed's rule
  `min(c, a + b x)` keeps its form when two are joined.
- Above 2049 the routes draw from a hash of the cell, on both sides, so nothing is uploaded.
- Rivers stop at 4097 (`erosion.RIVERS`) on both sides: at 8193 they do not fit an 8 GB card shared with other programs.

`graphics_card` (API, command line, MCP) reports the card and saves the choice. Tests run with `YMIRLAND_GPU=0`.

## 4097 and 8193

- `terrain.evaluate` frees each result after its last reader and holds at most a third of the computer's memory (it was 384
  MiB of everything, and 20 nodes above 1025). `retained_bytes` is now the highest amount held.
- The views compute at most 2049, or the on-screen quality (`evaluate.ts screenSize`). Textures go to the page at up to 2049.
- `build_cost.py` follows the same freeing. Mountains with all formats: 8193 estimated 9.0 GB, measured 8.7.

| Mountains, all formats | 2049 | 4097 | 8193 |
| --- | --- | --- | --- |
| Erosion | 6 s | 12 s | 29 s |
| Whole package | 28 s | 103 s | 419 s |

Erosion alone at 2049: 22.3 s on the processor, 4.2 s on the card (RTX 3060 Ti).

## Exchange formats

`exchange.py` writes OpenEXR and 32-bit TIFF (GeoTIFF scale, local coordinates) for heights, masks and marked layers, and a
GLB with colour, occlusion, roughness and a normal map relative to its smooth normals. `formats` in `build_terrain`. Heights
now leave `evaluate` as they are: `height.npy` and every other file had been rounded to 16 bits. `.exr` heights are read too.

Checked with three.js: `EXRLoader` returned the same number for every sample compared, and `GLTFLoader` drew the mesh with its material.

## Compatibility

Every new setting defaults to the earlier behaviour. The card changes heights by less than what can be seen; turn it off for the
exact numbers of earlier versions. The packaged Windows program was built and run with the card. Not checked: macOS, Linux, AMD and Intel cards.
