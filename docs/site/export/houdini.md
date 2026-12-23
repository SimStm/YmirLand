# Houdini

Load the terrain as a height field, paint a mask in Houdini and bring it back. This path is experimental: it has local tests, but no check inside Houdini yet.

## TL;DR

1. In **Properties → Output**, set **3D target** to **Houdini**, press `Ctrl+E` and extract the ZIP.
2. Set `YML_BUNDLE` to that folder.
3. Paste the snippet of `houdini/README.md` into a Python SOP.
4. Paint a mask, write it as PNG and load it in YmirLand with **Mask file**.

## Return a painted mask from Houdini {#houdini}

1. Export **Houdini** or both targets. Extract the whole ZIP. Keep **height.npy** beside the houdini directory.
2. Set YML_BUNDLE to the extraction directory and paste the snippet from **houdini/README.md** into an empty Python SOP. Use **create** to make four volumes. For an existing aligned heightfield, use **update** with matching resolution and spacing. Recook after replacing the files.
3. Paint a mask over a recognizable peak. Use the **write_mask** example in the Houdini Python shell. In YmirLand add **Mask file**, load the new PNG and connect it to a mask input. Verify the peak before blending. Mask transfer uses 8 bits.

Both workflows are experimental. The adapters have local tests. Validation in the native editors is pending.

## Related

- [Unreal Landscape](unreal.md)
- [Share a terrain collection](../projects/library.md)
