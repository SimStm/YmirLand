# Surfaces without a visible repeat in Unity

A texture that repeats shows a pattern on walls, squares and wide ground. The **Ymir/Surface** shader hides it and gives stones and joints real depth. It is part of the YmirLand package for Unity and works on any mesh, not only on a terrain.

![Stones and slabs drawn with Ymir/Surface](/images/ui/surfaceUnity.webp)

## TL;DR

1. Install the package: **Window → Package Manager → + → Install package from disk**. Pick `unity/Package/package.json` of an export, or `package.json` of the `YmirLand-Unity` ZIP on the [releases page](https://github.com/SimStm/YmirLand/releases).
2. Create a material and choose the shader **Ymir/Surface**.
3. Bricks and slabs: **Pieces**. Grass, dirt, gravel and asphalt: **Cells**. Large stones seen from close: **Blend**.
4. With a height map, turn on **Show Relief**.
5. For your own shaders, use the five **Ymir** nodes in Shader Graph.

It needs Unity 6 (6000.0) or newer, with URP, HDRP or the Built-in pipeline.

## Use the shader {#shader}

1. Create a material and choose the shader **Ymir/Surface**.
2. Set **Texture** and **Normal**.
3. Set **Height** if you have one: white is high, black is low.
4. Choose a **Method** under **Hide the Repeat**.
5. Turn on **Show Relief** and set **Depth in Meters**.

| Method | Good for | What it does |
| --- | --- | --- |
| **None** | textures that must stay in line | nothing |
| **Cells** | grass, dirt, gravel, asphalt | every patch is a turned, mirrored and moved copy; one read of each map |
| **Blend** | large stones seen from close | the same with smooth seams |
| **Pieces** | bricks, blocks, slabs | every piece comes from another place of the texture; joints stay in line |

- With **Blend** and **Seam Follows Height**, seams run around stones instead of through them. It needs a height map.
- For **Pieces**, tell the shader how the texture is laid: pieces across, pieces up, how far each row is shifted, and the shift of the first row, all in pieces.
- Turn on **Use a Mask** for a texture with metallic in red, occlusion in green and smoothness in alpha. The mask maps of HDRP fit.

## Use it in Shader Graph {#graph}

Add these nodes from **YmirLand** in the node menu. They work in every pipeline that Shader Graph supports.

| Node | Use |
| --- | --- |
| **Ymir Break Tiling Blend** | the whole surface in one node: colour, normal, mask and relief |
| **Ymir Break Tiling** | gives new texture coordinates; one read per map |
| **Ymir Break Tiling Pieces** | the same for bricks and slabs |
| **Ymir Fast Parallax** | moves texture coordinates by a height map |
| **Ymir Turn Normal** | turns a normal back after **Ymir Break Tiling** |

1. Connect the tiling node first, then the parallax node, then your textures.
2. Set **Mip Sampling Mode** of the texture nodes to **Gradient**.
3. Connect **DDX** and **DDY** from the tiling node. Without them, seams show as thin lines.

## Relief on the terrain {#terrain}

The stones and the rock of an imported terrain can have depth too.

1. Put [ground textures](unity-terrain.md#ground) on the terrain.
2. Select `Ground.mat`, in the folder of the terrain.
3. Turn on **Show Relief**.
4. Walk close to the ground to see it.

| Setting | What it does |
| --- | --- |
| **Depth in Meters** | depth of each layer, in the order of the terrain layers; 0 leaves a layer flat |
| **Gone at This Distance** | the relief fades out before this distance, in metres |
| **Texels per Step** | lower is finer and slower |
| **Most Steps** | limit for flat views |

The height comes from the blue of the mask map of each layer. Relief starts off: without it the terrain looks and costs the same as before.

## Cost {#cost}

A floor that fills a 4K picture, seen from the height of a driver, on an RTX 3060 Ti with URP in Unity 6000.6. The whole frame, in milliseconds of the graphics card:

| Method | Without relief | With relief |
| --- | --- | --- |
| URP/Lit | 0.83 | - |
| None | 0.88 | 1.37 |
| Pieces | 0.88 | 1.38 |
| Cells | 1.04 | 1.51 |
| Blend | 1.30 | 2.31 |

The terrain, same picture and card, with seven layers:

| View | Without relief | With relief |
| --- | --- | --- |
| dirt under the feet | 3.8 | 5.5 |
| meadow and cliff | 5.1 | 6.5 |
| grass and loose stones | 6.6 | 10.1 |
| from 45 m up, no relief in sight | 5.1 | 6.0 |

Relief on a terrain costs about 0.9 ms even where it is too far to be seen. Turn it on only when players get close to the ground.

Relief fades out by itself where it is smaller than a pixel. **Smallest Relief in Pixels** moves that point closer.

## Limits {#limits}

- Relief does not change the outline of a mesh and throws no shadow.
- **Cells** shows a fine grain in the seams when seen from very close without temporal anti-aliasing. Use **Blend** there.
- Lightmaps work in the three pipelines. In URP and HDRP the light that bounces off the surface is baked from the plain texture, without the hidden repeat.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| **Ymir/Surface** is not in the list of shaders | the package is not installed, or it came inside an export of YmirLand 1.0.0, which left the shaders out | install the package of a newer export or of the releases page |
| Thin lines at the seams in your Shader Graph | the texture nodes pick the wrong mip level | set **Mip Sampling Mode** to **Gradient** and connect **DDX** and **DDY** |
| No relief | **Show Relief** is off, there is no height map, or the relief is smaller than a pixel | turn it on, set **Height**, or lower **Smallest Relief in Pixels** |
| Bricks are cut in the middle | **Pieces** does not match how the texture is laid | set the pieces across, the pieces up and the shift of the rows |

## Related

- [Unity terrain](unity-terrain.md)
- [Hide where meshes meet in Unity](unity-blending.md)
- [Streets, buildings and trees in Unity](unity-city.md)
- [Limitations](../limitations.md)
