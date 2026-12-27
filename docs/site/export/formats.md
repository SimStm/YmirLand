# Files in the export

One ZIP holds the terrain in several formats, so you can pick the one your program reads best.

## TL;DR

1. Check that the flag is on **Surface**, or on the node you want.
2. In **Properties → Output**, choose a **3D target** and mark **More files in the ZIP**.
3. Press `Ctrl+E`.
4. Extract the whole ZIP and open the file from the table below.

## Which file do I use? {#choose}

| Program | File | How |
| --- | --- | --- |
| Unity | `unity/terrain.json` | [Unity terrain](unity-terrain.md) |
| Unreal | `unreal/` | [Unreal Landscape](unreal.md) |
| Houdini | `houdini/` | [Houdini](houdini.md) |
| Blender, Godot, web pages | `terrain.glb` | open it as any GLB |
| Other terrain tools | `height.tif`, `height.exr` or the 16-bit PNG | import as a height map |
| Your own code | `height.npy` and `manifest.json` | read the array and the scale |

## Send heights to other programs {#exchange-formats}

In **Properties → Output**, mark the files to add to the ZIP under **More files in the ZIP**:

| File | What it holds | Use it for |
| --- | --- | --- |
| `height.exr` | heights in metres, 32-bit | displacement in Blender, Houdini, Maya and compositors |
| `height.tif` | heights in metres, 32-bit, with the metres per sample | maps and other terrain tools |
| `terrain.glb` | mesh with colour, roughness, shade and relief | web pages, Blender, Godot and viewers |

- A mask output gives `mask.exr` and `mask.tif`, and nodes marked for export get theirs in `layers/`.
- The 32-bit files keep every digit; the 16-bit PNG and R16 have 65,536 steps between the lowest and the highest point.
- The GLB mesh has 513 vertices per side, or the ones chosen by **Mesh error target**. Finer relief is in its normal map. Its pictures have up to 4097 pixels per side.
- The app also reads `.exr` heights: add them like the other [height files](../terrain/import.md#height-files).

From the command line: `ymirland-cli build-terrain Fjord --formats '["exr","tiff","glb"]'`.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The ZIP has no colour | the final output is a height | use **Surface** as the final output |
| The mesh looks simpler than the view | the GLB has 513 vertices per side and keeps finer relief in its normal map | lower **Mesh error target**, or use a height file |
| Heights are wrong in another program | the 16-bit image holds only 0 to 1 | use `height.exr` or `height.tif`, which are in metres |

## Related

- [Bring heights and models from other programs](../terrain/import.md)
- [Large terrains and the graphics card](../terrain/large-terrains.md)
- [Queue and memory](queue.md)
