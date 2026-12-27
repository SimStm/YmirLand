# Houdini

Load the terrain as a height field, paint a mask in Houdini and bring it back. This path is experimental: it has local tests, but no check inside Houdini yet.

## TL;DR

1. In **Properties → Output**, set **3D target** to **Houdini**, press `Ctrl+E` and extract the ZIP.
2. Set `YML_BUNDLE` to that folder.
3. Paste the snippet of `houdini/README.md` into a Python SOP.
4. Paint a mask, write it as PNG and load it in YmirLand with **Mask file**.

## Open the terrain in Houdini {#houdini}

1. In **Properties → Output**, choose **Houdini** or **Unreal + Houdini** under **3D target**.
2. Press `Ctrl+E` and extract the whole ZIP. Keep `height.npy` beside the `houdini` folder.
3. Set `YML_BUNDLE` to the folder where you extracted it.
4. Create an empty Python SOP.
5. Paste the snippet of `houdini/README.md`. It makes four volumes.

| Function in the snippet | Use it to |
| --- | --- |
| **create** | make new volumes |
| **update** | change a height field that already has the same resolution and spacing |

When you export again over the same files, recook the SOP.

## Bring a painted mask back {#mask}

1. In Houdini, paint a mask over a peak you can recognise.
2. Run the **write_mask** example in the Python shell. It writes a PNG.
3. In YmirLand, add **Mask file** and load the PNG.
4. Check in the 2D view that the mask is on the same peak.
5. Connect it to the **Mask** input of a node.

The mask travels with 8 bits: 256 levels from black to white.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The script does not find the files | `YML_BUNDLE` points to another folder | use the folder where the whole ZIP was extracted |
| **update** refuses the height field | the resolution or the spacing is different | use **create** for a new one |
| The mask lands on the wrong peak | the picture was flipped or cropped | write it with the **write_mask** example |

## Related

- [Unreal Landscape](unreal.md)
- [Share a terrain collection](../projects/library.md)
