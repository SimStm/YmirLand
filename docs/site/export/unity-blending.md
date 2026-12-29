# Hide where meshes meet in Unity

A rock on the ground shows a hard line where it touches. The YmirLand package for Unity hides that line in two ways: one blends the picture of any meshes that touch, the other lets the ground climb a little up a mesh that stands on a terrain.

![Rocks on a terrain, before and after](/images/ui/blendUnity.webp)

## TL;DR

1. Install the package: **Window → Package Manager → + → Install package from disk**. Pick `unity/Package/package.json` of an export, or `package.json` of the `YmirLand-Unity` ZIP on the [releases page](https://github.com/SimStm/YmirLand/releases).
2. Add the component **Ymir Seam** to your rocks.
3. Set **Width** to how far the blend may reach, in metres.
4. For many meshes on a terrain, use **Blend with the Ground** in the shader **Ymir/Surface** instead.

It needs Unity 6 (6000.0) or newer, with URP, HDRP or the Built-in pipeline.

## Choose a way {#choose}

| | Ymir Seam | Blend with the Ground |
| --- | --- | --- |
| **What meets** | a mesh with a mesh, or with a terrain | a mesh with a terrain |
| **Material** | any solid one | **Ymir/Surface**, or your graph with the node **Ymir Ground Contact** |
| **How** | mirrors the finished picture across the line | the mesh takes on colour, bumps and shine of the ground |
| **Cost** | for the whole screen, see [Cost](#cost) | only in the pixels of those meshes |
| **Good for** | piles of rocks, some large objects | many rocks, walls and posts on the ground, slower computers |

Both can be in one scene.

## Blend any meshes {#seam}

1. Select the rock.
2. Click **Add Component** and choose **YmirLand → Ymir Seam**. It covers the meshes of its children too.
3. Set **Width**. Start with 0.25.

- One of the two meshes that touch is enough. Ground without the component follows the rock.
- With the component on both, the narrower **Width** counts.
- A small object limits the width by itself, so a thin post is not washed out.
- In HDRP, keep **Custom Pass** on in the frame settings of the camera.
- Without any **Ymir Seam** in the scene, the effect does not run.

From a script:

| Member | What it does |
| --- | --- |
| `YmirSeam.Show` | turns the effect off and on for all cameras, for a quality menu |
| `YmirSeam.Uneven` | how uneven the edge of the blend is, from 0 to 1 |
| `YmirSeam.Floor` | contacts below this height of the world are left alone; set it to the level of the water |
| `Refresh()` | call it after adding meshes or materials below the object |

## Let the ground climb up a mesh {#ground}

1. Create an empty object and add **YmirLand → Ymir Ground**. One is enough for all terrains.
2. Give your meshes a material with the shader **Ymir/Surface**.
3. Turn on **Blend with the Ground** in the material.
4. Set **How Far It Climbs in Meters** and **Unevenness**.

**Ymir Ground** keeps a small map around the camera: which layers of the terrain lie where, and how high. It draws the map again when the camera has gone far enough or when a terrain changes. The textures are those of the terrain itself, so the ground on the mesh is as sharp.

| Setting | What it does |
| --- | --- |
| **Side** | side of the map, in metres; beyond it nothing blends |
| **Texels** | pixels along a side of the map; **Normal** takes 20 MB of graphics memory, **High** four times as much |
| **Follow** | what the map follows; empty means the main camera |

After changing layers or the material of a terrain from a script, call `Refresh()` on it.

### In Shader Graph {#graph}

1. Add the node **Ymir Ground Contact** from **YmirLand**.
2. Connect your colour, normal, smoothness, metallic and occlusion.
3. In the graph settings, set **Fragment Normal Space** to **World**. The node takes and gives normals of the world.
4. Connect the outputs to the fragment.

## Cost {#cost}

COST

## Limits {#limits}

- **Ymir Seam** needs a camera with perspective. It does not run in VR or with an orthographic camera.
- It leaves out transparent materials and those that cut holes, such as leaves and fences.
- It works on the finished picture: light and shadow at the line are blended with the rest.
- **Blend with the Ground** knows terrains only, not meshes that serve as ground. It knows eight layers at a time, those of the nearest terrains; the rest shows only its mean colour.
- In OpenGL and WebGPU, **Blend with the Ground** shows only the mean colour of the ground: they have few places for textures.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The line is still there | neither of the two objects has **Ymir Seam**, or the meshes do not really touch | add it, or push the rock a little into the ground |
| A rock in the water is blurred at the waterline | the blend with the ground below the water shows through | set `YmirSeam.Floor` to the level of the water |
| **Blend with the Ground** changes nothing | there is no **Ymir Ground** in the scene, or the mesh does not stand on a terrain | add one; for a mesh as ground, use **Ymir Seam** |
| The ground on the mesh is one plain colour | the layer is not among the eight nearest, or the game runs in OpenGL or WebGPU | use fewer layers nearby, or DirectX, Vulkan or Metal |

## Related

- [Surfaces without a visible repeat](unity-surfaces.md)
- [Unity terrain](unity-terrain.md)
- [Limitations](../limitations.md)
