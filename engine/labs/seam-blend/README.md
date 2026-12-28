# Seam blend prototype

First version of an effect that hides the line where two meshes touch, or where a mesh touches the ground. It is kept here as the starting point of the work in this branch. It is not part of the Unity package in `engine/unity/`, and Unity never imports this folder.

Delete this folder before the branch goes to `main`: the desktop programs carry the whole `engine/` folder.

Works only in URP 17 (Unity 6000.6). Each marked mesh writes a number of its own to a small screen texture; where the number changes and the depths touch, the picture is mirrored across the seam and mixed with noise, before the transparent objects.

| File | What it is |
| --- | --- |
| `SeamBlend.cs` | The component that marks an object, and the render pass (Render Graph) |
| `SeamBlend.shader` | The five shader passes: numbers, tiles, grown tiles, copy and blend |
| `Seams.unity` | The test scene |
| `Editor/Valley.cs` | Builds the scene, takes the pictures and measures the cost |

Extra cost on an RTX 3060 Ti at 2560x1440: 0.67 ms in the normal scene, 1.52 ms with a rock against the camera, 0.36 ms from far away.

## What is missing on purpose

The scene opens with missing references: the scanned rocks are third-party files and are not in this repository, and the ground and the wall used a shader and textures of another project. `Editor/Valley.cs` also needs the `Shots` helper of that test project, so it does not compile alone. `SeamBlend.cs` and `SeamBlend.shader` do not depend on any of this.
