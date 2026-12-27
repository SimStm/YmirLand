# Unreal Landscape

Prepare the heights and the material layers for an Unreal Landscape. This path is experimental: it has local tests, but no check inside the Unreal Editor yet.

## TL;DR

1. In **Properties → Output**, set **3D target** to **Unreal Landscape**.
2. Set the width and the elevation range, press `Ctrl+E` and extract the whole ZIP.
3. In the `unreal` folder, run `python landscape.py ../LandscapeImport`.
4. In Landscape mode, import `LandscapeImport/height.r16` with the values of `unreal/README.md`.

## Export from YmirLand {#landscape}

1. Select the final surface.
2. In **Properties → Output**, choose **Unreal Landscape** or **Unreal + Houdini** under **3D target**.
3. Set the full width of the terrain in metres. Do this before you crop.
4. Set an elevation range that covers every peak and valley. Keep the same range in later exports.
5. Press `Ctrl+E`.
6. Extract the whole ZIP.

![Select both engine formats in Properties](/images/ui/engines.webp)

With a range of ±2048 m, each height step is 6.25 cm. A wider range makes bigger steps.

## Import in Unreal {#import}

1. Open a terminal in the `unreal` folder of the ZIP.
2. Run `python landscape.py ../LandscapeImport`. The destination has to be empty the first time.
3. In Unreal, open **Landscape** mode and import `LandscapeImport/height.r16`.
4. Copy the section counts, the position and the scale from `unreal/README.md`.
5. Add the three material layers listed in the same file.

::: warning
Do not import the R16 of the root folder. It stores the heights in another way.
:::

## Update the terrain {#update}

1. Save a copy of the layers you painted by hand in Unreal.
2. Export again from YmirLand with the same width and elevation range.
3. Run the script on the same destination.
4. Import the heights again in Unreal.

A new resolution, width or elevation range needs a new destination folder.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The Landscape is too tall or too flat | the scale differs from the export | copy the values of `unreal/README.md` |
| Spikes all over after the import | the R16 of the root folder was used | import `LandscapeImport/height.r16` |
| The script refuses the folder | the grid or the scale changed since the last run | choose a new destination |

## Related

- [Houdini](houdini.md)
- [Files in the export](formats.md)
