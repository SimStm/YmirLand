---
type: Change
title: Meshes that meet without a hard line in the Unity package
description: Ymir Seam blends the finished picture where meshes touch, and Blend with the Ground lets the look of a terrain climb a mesh, in the three pipelines.
tags: [change, unity, shaders]
---

# Meshes that meet without a hard line in the Unity package

- `engine/unity/Runtime/Seams`: the component `YmirSeam`. `YmirSeamDraw` records one list of commands for the three pipelines; `YmirSeamBuiltIn`, `Urp` and `Hdrp` only hand it the pictures of the camera. `Shaders/YmirSeam.shader` includes nothing of any pipeline: matrices and rays come from the script.
- `engine/unity/Runtime/YmirGround.cs` and `Shaders/YmirGround.shader`: a map around the camera with the mean colour, the shares of up to eight layers and the height. `Shaders/YmirContact.hlsl` reads it and the textures of the layers themselves. Used by `Ymir/Surface` (`_GROUND_CONTACT`) and by the node **Ymir Ground Contact**.
- `ShaderTests`: the new shaders and variants compile, and the new sub graph finds its code.

## How Ymir Seam works

1. Objects with the component draw a number into a small mask, with their own depth.
2. In half size, a pixel finds out whether two numbers touch beside it, and how much: a rock in front of another with air between them does not count.
3. In a quarter of the size, the nearest contact spreads over the screen (jump flooding), only in tiles that have one. Back in half size, the exact contact is looked for beside the one that was found.
4. The picture is mirrored across the contact and mixed in, less with the distance in metres.

## Traps

- One contact kept for each 4 × 4 pixels makes the ends of contacts blink. The search for the exact one in step 3 is what stops it.
- The effect sees only what is on the screen: its weight goes to zero before the edge, or a contact that leaves the picture pops.
- The matrix of the script rounds differently from that of the pipeline: the mask is pulled 0.005 % towards the camera.
- Built-in with MSAA: the depth of the camera target has one sample and the colour four, so the mask is made from the depth texture. HDRP: `projMatrix` has no TAA jitter when the pass runs; `nonJitteredProjMatrix` and `taaJitter` have it.
- `DrawRenderer` does not see a keyword set by the command buffer. Another pass does the job.
- A copy of the finished ground, at 4 cm a pixel, looked like fog on the foot of a rock. That is why the map holds shares and not the picture.
- Without `YmirSeam.Floor`, the foot of a rock under water is blended before the water is drawn, and shows as a blur along the shore.
- Dynamic batching in Built-in hands over normals that are not of length one: `Ymir/Surface` turned black until the vertex stage normalized them.
- HDRP rendered many times by a script within one frame of the editor gets slower with each picture, also without any blend. Measure it with real frames in between.

## Checks

- Package tests, 43 of 43, in URP, HDRP and Built-in: 6000.6 on Windows with DirectX 12, 6000.0 and 6000.7 on Linux with Vulkan.
- Pictures of both blends in the three pipelines on all three versions. With **Ymir Seam** off no pixel differs.
- Below `YmirSeam.Floor` no pixel changes, in the three pipelines.
- The same stones on a terrain and on a mesh with the whole look of the ground: 0.8 to 1.3 of 255 apart in colour (Linux).
- Costs are in the documentation. In the usual view **Ymir Seam** takes 0.59 ms at 1440p, a little above the 0.5 ms aimed at.

## Limits

- Not tried: Metal, WebGPU, OpenGL, DirectX 12 on 6000.0.
- The contacts of **Ymir Seam** can still flicker a little where many meet in a dark corner while the camera moves.
- No VR and no orthographic camera for **Ymir Seam**; meshes that serve as ground are not known to **Blend with the Ground**.
