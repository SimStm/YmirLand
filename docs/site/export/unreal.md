# Unreal Landscape

Prepare the heights and the material layers for an Unreal Landscape. This path is experimental: it has local tests, but no check inside the Unreal Editor yet.

## TL;DR

1. In **Properties → Output**, set **3D target** to **Unreal Landscape**.
2. Set the width and the elevation range, press `Ctrl+E` and extract the whole ZIP.
3. In the `unreal` folder, run `python landscape.py ../LandscapeImport`.
4. In Landscape mode, import `LandscapeImport/height.r16` with the values of `unreal/README.md`.

## Export a Landscape {#landscape}

![Select both engine formats in Properties](/images/ui/engines.webp)

1. Start with **Highlands**. Select the final surface. In the **Output** tab of Properties choose **Unreal Landscape** or **Unreal + Houdini** under **3D target**. Set the full terrain width in metres before cropping.
2. Set the elevation range to cover every peak and valley. At ±2048 m the step is 6.25 cm. Keep the same range for later updates. Export and extract the whole ZIP.
3. From the unreal directory run `python landscape.py ../LandscapeImport`. Use an empty destination for the first run. In Landscape mode import **LandscapeImport/height.r16**. The root R16 has a different encoding.
4. Follow **unreal/README.md** for section counts, placement, scale and the three material layers. After changing terrain, run the script again on the same destination and reimport in the editor. Back up painted layers first. A change of grid or transform requires a new destination.

## Related

- [Houdini](houdini.md)
- [Files in the export](formats.md)
