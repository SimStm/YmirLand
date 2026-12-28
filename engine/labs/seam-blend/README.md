# Seam blend prototype

The version for the package is in `engine/unity/Runtime/Seams/` and `engine/unity/Shaders/YmirSeam.shader`: one shader and one drawing code for Built-in, URP and HDRP. This folder stays as the reference to compare with.

First version of an effect that hides the line where two meshes touch, or where a mesh touches the ground. It is kept here as the starting point of the work in this branch. It is not part of the Unity package in `engine/unity/`, and Unity never imports this folder.

Delete this folder before the branch goes to `main`: the desktop programs carry the whole `engine/` folder.

Works only in URP 17 (Unity 6000.6). Each marked mesh writes a number of its own to a small screen texture; where the number changes and the depths touch, the picture is mirrored across the seam and mixed with noise, before the transparent objects.

Everything is decided in the world, not on the screen, so the blend stays still while the camera moves, with any kind of anti-aliasing or none.

| File | What it is |
| --- | --- |
| `SeamBlend.cs` | The component that marks an object, and the render pass (Render Graph) |
| `SeamBlend.shader` | The shader passes: numbers, find the seams, tiles, grown tiles, spread (each pixel learns the nearest seam in the world), copy and blend |
| `Seams.unity` | The test scene |
| `Editor/Valley.cs` | Builds the scene and takes the pictures |
| `Editor/SeamMotion.cs`, `Editor/motion.py` | Move the camera in small steps and measure how much the colour of each point changes |
| `Editor/SeamFlick.cs`, `Editor/flick.py` | Draws the same camera path with the effect and the shadows on and off, to find what makes a corner blink |
| `Editor/SeamPrice.cs` | Measures the cost |

Extra cost on an RTX 3060 Ti at 2560x1440: 0.26 ms in the normal scene, 0.93 ms with a rock against the camera, 1.31 ms with the seam filling the view, 0.09 ms from far away.

## What is missing on purpose

The scene opens with missing references: the scanned rocks are third-party files and are not in this repository, and the ground and the wall used a shader and textures of another project. `Editor/Valley.cs` also needs the `Shots` helper of that test project, so it does not compile alone. `SeamBlend.cs` and `SeamBlend.shader` do not depend on any of this.
