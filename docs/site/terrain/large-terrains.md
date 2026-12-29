# Large terrains and the graphics card

Work fast on a small grid and export up to 8193 × 8193 heights at the end.

## TL;DR

1. Work at a **Resolution** of 1025 or 2049.
2. When the terrain is ready, choose 4097 or 8193 in the **Terrain** tab.
3. Open **Output** and check **Estimated peak** against the memory of your computer.
4. Press `Ctrl+E` and wait: minutes, not seconds.

## Large terrains and the graphics card {#large-terrains}

River erosion, snow, slopes that slide and the water nodes run on the graphics card when the computer has one. The result is the same as the processor's, except for differences too small to see. **Preferences → General** shows the card and lets you turn it off.

1. In **Properties → Terrain**, set **Resolution** to 4097 or 8193.
2. The views stay quick: they compute up to 2049 samples. To see 4097, choose it under **Quality** in **Display**.
3. **Export** computes the whole size. Look at **Estimated peak** in **Output** first.

On a computer with an RTX 3060 Ti, exporting a mountain graph of ten nodes with every extra file took 28 seconds at 2049, less than 2 minutes at 4097 and 7 minutes at 8193, with 9 GB of memory. The erosion was 6, 12 and 29 seconds of it.

- Above 4097, rivers are drawn at 4097 and the terrain adds its own fine relief.
- **Rock slabs**, **Fractures**, **Colour carried by water** and **Colour weathering** run on the processor and take several minutes at 8193.
- A graph may hold a third of the computer's memory at a time. If the app says to reduce the resolution, use a smaller size or fewer nodes with textures.
- A Unity terrain has at most 4097 samples per side: use **2 × 2** tiles or more for 8193. The app shows the size of the export and what it takes in Unity before you start. An Unreal Landscape is made at up to 2017.

From the command line: `ymirland-cli graphics-card` shows the card and `ymirland-cli graphics-card --no-use` turns it off.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The app asks to reduce the resolution | the graph would take more than a third of the memory | use a smaller size, or fewer nodes with textures |
| The export takes long | some nodes run on the processor | see the list above |
| The graphics card is not listed | the driver has no support for it | everything still works on the processor |

## Related

- [Unity terrain](../export/unity-terrain.md)
- [Queue and memory](../export/queue.md)
- [Large regions](../maps/regions.md)
