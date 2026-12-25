---
type: Change
title: Terrain shader and ground textures in the Unity package
description: The free package gets the Ymir/Terrain shader, seven ground textures and a tool that replaces the picture of an imported terrain with them.
tags: [change, unity, terrain, shaders]
---

# Terrain shader and ground textures in the Unity package

An imported terrain only had its baked picture, blurred at eye level.

- `engine/unity/Shaders`: `Ymir/Terrain` with its add, base map and base map generation passes, for URP and HDRP 17 or
  later and Built-in. Brought from the Arcade Road Builder test project, by owner decision. The tile-break core it
  included from that product is now `YmirTileBreak.hlsl`, an open copy under another name with only the functions used.
- `engine/unity/Ground`: seven sets (grass, dry grass, soil, scree, snow, rock, concrete), 18 MB. Colour and normal in 1K
  JPEG, one 512 px mask (metallic, occlusion, height, smoothness). `scripts/pack_ground.py` packs them.
- `engine/unity/Editor/Ground.cs`: **Tools → YmirLand → Ground Textures → Landscape / Town / Back to the Picture**, and
  `Ground.Dress` / `Ground.Restore` from scripts. The mean colour of the picture picks the layer and slopes pick rock.
  Hues are compared at equal light, and snow needs a wide bright place.
  Layers that cover almost nothing are left out, so at most six are used and HDRP's limit of eight is never reached.
- It refuses terrains with layers of the user or with an Arcade Road Builder network, which paints the terrain too.
- Credits of the techniques and the origin of the textures: `engine/unity/ThirdPartyNotices.md`.

## Traps

- Keep the `UNITY_PASS_SHADOWCASTER` branch of `YmirTerrainBuiltIn.cginc`. Without it a build with DXC loses the shadow of
  the terrain and still ends with "Success".
- Tiles measure slopes on their own, so the weights on a shared border are averaged; otherwise a line shows.

## Checks

`scripts/GroundCheck.cs` in Unity 6000.6.10f1, D3D12, with San Francisco (hills) and Telluride (mountain):

- Built-in, URP 17.6 and HDRP 17.6 passed: no shader error, weights add to one, difference of 0.00 across tile borders,
  the way back to the picture, and the refusal after roads.
- The captures were looked at in the three pipelines. The first version painted woods in the shade as loose stones
  (51% of Telluride) and white roofs as snow; with the hues at equal light, stones fell to 34%, mostly the town itself.
  A very large white roof still becomes snow with Landscape: use Town for cities.
- A Windows IL2CPP build in URP, driven through São Paulo.

## Limits

- Unity 2022.3, 6000.0 and 6000.7, Metal and WebGPU were not tested. Below URP or HDRP 17 the shader is not used.
- The picture decides: a red roof or a shadow can ask for the wrong layer. Paint over it by hand.
- Still missing: a Shader Graph version and relief (POM) per layer
  ([roadmap](../../../roadmap/recheck-in-future/unity-terrain-shader/README.md)).
