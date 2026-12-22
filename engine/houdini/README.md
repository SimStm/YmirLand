# Houdini Python SOP

Extract the full package. Keep the root height.npy with its houdini subfolder. Set the YML_BUNDLE environment variable to the extracted root, or substitute a path in the snippet below. Use Python 3 with NumPy. In an empty Python SOP run

    import hou, os, runpy
    from pathlib import Path
    folder = Path(os.environ["YML_BUNDLE"]) / "houdini"
    bridge = runpy.run_path(str(folder / "heightfield.py"))
    geo = hou.pwd().geometry()
    bridge["create"](geo, folder)

This creates height, soil, rock and snow as named scalar volumes on an XZ grid. Inspect heightfield.json for metre spacing, resolution and origin. To preserve attributes on an existing heightfield, connect it to the Python SOP and replace create with update. It checks spacing and resolution before writing matching named layers. Position stays under the control of the input geometry. Align the grid to the source before updating. Recook to refresh.

For an edited mask, call the following from a Python shell with the same folder and bridge variables. Set node to the painted output node. Choose a new file on each export.

    volume = next(p for p in node.geometry().prims() if p.attribValue("name") == "mask")
    bridge["write_mask"](volume, folder, folder / "painted.png")

In YmirLand import painted.png with Mask file. The transfer clamps to 0–1 and quantizes to 8 bits. For compositing, load the root height.png and weights/*.png as data, without display colour transforms. Convert height back to metres using min_m and max_m in manifest.json. Retain provider credits.

[Houdini volume API](https://www.sidefx.com/docs/houdini/hom/hou/Volume.html)

## Cook a shared preset for compositing

The Houdini export includes preset_cook.py and, for compatible collections up to 24 MiB, terrain.library.json. The preset describes the uncropped graph at the chosen build resolution. Check the root manifest for the preset name or preset_error. You can also use a JSON collection downloaded from My terrains.

Run the following in a Python shell with a trusted YmirLand checkout. Set YML_SOURCE to the checkout, YML_PYTHON to its Python interpreter, YML_BUNDLE to the extracted ZIP and YML_OUTPUT to a writable results directory. The helper uses the standard library. It does not import Houdini modules in the child.

    import os, runpy
    from pathlib import Path
    folder = Path(os.environ["YML_BUNDLE"]) / "houdini"
    bridge = runpy.run_path(str(folder / "preset_cook.py"))
    queue = bridge["PresetCook"]([os.environ["YML_PYTHON"], "-m", "ymirland"],
                                  os.environ["YML_OUTPUT"], os.environ["YML_SOURCE"])
    ticket = queue.start(folder / "terrain.library.json", "Jotunheim")

Call `result = queue.poll(ticket)` from the same thread later. Repeat while it returns None. A completed job returns a new directory. Load height.png as raw data in the compositor and reconstruct metres from the normalized channel with `min_m + value * (max_m - min_m)` using layers.json. A textured surface also writes color.png. A mask preset writes mask.png. Preserve the credits from layers.json.

Use `queue.cancel(ticket)` to discard the current job. Starting another job on the same queue invalidates older tickets, including finished jobs awaiting publication. Only poll the current ticket. Each success has an independent output folder. Errors leave queue.latest unchanged. Cancel outstanding work before closing the shell. The helper does not rewire a live COP network automatically.
