# Land classes: water, sand, forest and town

Bring a map of what covers the ground with a real place, so that the textures in Unity know a forest from a field.

## TL;DR

1. In **Real map**, turn on **Land classes** before you import.
2. Look at the shares under the button: they tell what the area is made of.
3. Export with **Unity tiles**. The classes go along, one file for each tile.
4. In Unity, the [Terrain Builder](../export/unity-builder.md) paints a texture for each class.

## What it brings {#classes}

A photo from above does not tell a dark forest from a wet field, or a beach from a car park. ESA WorldCover does: satellites looked at every place several times in 2021, and each square of 10 m has a class.

| Class | Where it comes from |
| --- | --- |
| Water, grass, shrubs, trees, crops, buildings, snow, wetland | the class of WorldCover |
| Sand | open ground near the water, or with the colour of sand |
| Rock | open ground that is steep, or with the colour of rock |
| Soil | the rest of the open ground |

- WorldCover has one class for all open ground. YmirLand splits it with the slopes, the shore and the photo.
- Open ground surrounded by buildings counts as town: it is mostly yards and car parks.
- Mangroves count as trees, and moss as grass.

A [large region](regions.md) always brings the classes when it is exported for Unity.

## Correct a place {#correct}

1. In the graph, select **Land classes**.
2. Raise **Clean specks** to take out lone squares.
3. To change a place, paint a **Mask**, connect it, and choose the new class in **Change to**.
4. To change only one class, choose it in **Class to change**.

**Land class mask** turns one class into a mask, to use with any other node: more erosion where there is soil, or a colour only over the forest.

## Files {#files}

| File | What it is |
| --- | --- |
| `unity/tiles/<column>_<row>.land.png` | 8-bit grey picture: the value of each pixel is the number of the class. The first row is the north |
| `unity/land.png` | all the area in one picture, in colours |
| `unity/land.json` | number, name, colour and share of each class, the source and the credit |

Read these files in any engine. Resize them without smoothing: between water (1) and soil (3) there is no sand.

## Credit {#credit}

ESA WorldCover is free, also for commercial games, under CC BY 4.0. Put this line in your credits: "© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium".

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| "The land classes did not come" | the server did not answer | import again; the rest of the area is complete without them |
| A new road or lake is missing | the map is from 2021 | paint a mask and choose the class |
| Squares of 10 m at the borders | that is the size of the measure | in the Terrain Builder, raise **Ragged** and **Border** |
| No classes near the poles | WorldCover goes from 60° S to 83° N | use the colours of the picture as the source of the textures |

## Related

- [Terrain Builder in Unity](../export/unity-builder.md)
- [Large regions](regions.md)
- [Map sources](sources.md)
