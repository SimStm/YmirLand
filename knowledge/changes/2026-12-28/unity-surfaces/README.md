---
type: Change
title: Surfaces without a visible repeat in the Unity package
description: The Ymir/Surface shader, five Shader Graph nodes and relief on the terrain, in the three pipelines.
tags: [change, unity, shaders]
---

# Surfaces without a visible repeat in the Unity package

- `engine/unity/Shaders`: `Ymir/Surface` (None, Cells, Blend, Pieces, relief, mask, lightmap) and five subgraphs in `Graphs`, brought from Arcade Road Builder by owner decision. YmirLand owns the shared code from now on; that product keeps a copy under its own names, which its `Tools~/ymir/pull.py` updates from here.
- `Ymir/Terrain` can show relief per layer, in metres, from the blue of the mask map. Off at first (`_RELIEF`). `Ground.cs` sets a depth for each soil.
- `ymirland/tiles.py` packed the Unity package by a list of extensions without `.shader`, `.hlsl`, `.cginc`, `.jpg` and `.png`: exports of 1.0.0 have no shaders and no ground textures. Now everything but `Tests` goes in, about 18 MB more in each export.
- `YmirTerrainAdd.shader` has a part for HDRP that draws nothing: with more than eight layers and Draw Instanced off, HDRP painted the ground with the pink of a missing shader. 1.0.0 has the fault.
- `engine/unity/Tests`: every pass compiles, every program asks for DXC, the subgraphs find their code.

## Traps

- The terrain already uses the names `YmirLook` and `YmirSample`; the surface uses `YmirSurfaceLook` and `YmirSurfaceSample`.
- Shader Graph finds `YmirSurfaceGraph.hlsl` by its GUID.
- With Draw Instanced off, a terrain draws its add pass in HDRP too. Check a terrain with nine layers in both modes.
- URP and HDRP start with the first picture. Before it, `new Material` and `ShaderUtil.CompilePass` take the Built-in passes, so a test can pass without compiling the pipeline it names. `ShaderTests` draws once first and compares the `RenderPipeline` tag.
- The relief variant of the terrain costs about 0.9 ms in 4K even where no relief is drawn; skipping the work beyond `_ReliefFar` did not lower it.

## Checks

Unity 6000.6.10f1, D3D12, RTX 3060 Ti, in one project with Arcade Road Builder, against its `ARB/Surface` and against the terrain shaders before the change:

- Built-in, URP 17.6 and HDRP 17.6: no error and no warning, no conflict of names or GUIDs.
- `Ymir/Surface` and the subgraphs in lit graphs: the same picture as the originals, pixel by pixel. One HDRP view differs by up to 5 of 255, as much as the original differs from itself.
- Terrain with the relief off: the same picture as before and the same time, five views, instanced and not.
- Baked light with a red wall beside the floor: right in the three pipelines.
- On a Steam Deck, Vulkan: Unity 6000.0.85f2 (URP and HDRP 17.0.4) and 6000.7.1f1 (17.7.0), and Built-in alone in both: no shader error, and the pictures were looked at. Six lit graphs that use the five subgraphs, saved in 6000.6, open, compile and draw right in URP and HDRP of both. The 11 package tests pass in every case.
- The package tests pass (11), and those of the repository (634). The documentation builds.
- Costs are in the page `export/unity-surfaces`.

## Limits

- Unity 2022.3, which the package declares, was not tested. The new shaders need URP or HDRP 17, or Built-in in Unity 6.
- Metal and WebGPU were not tested.
- Unity 6000.0 does not know the name `dx12` in `#pragma use_dxc` and warns (`Unrecognized platform`); 6000.7 does not. DirectX 12 then keeps the older compiler, which only compiles slower: the shaders also compile with it for D3D in 6000.6. DirectX in 6000.0 itself was not run.
