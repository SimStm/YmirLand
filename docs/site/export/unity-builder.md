# Terrain Builder in Unity

Import a world, shape it, texture it, split it into tiles and check it, in one window of the Unity Editor. All its tiles are treated as one surface.

## TL;DR

1. In Unity, choose **Tools → YmirLand → Terrain Builder**.
2. In **Import**, click **Choose Export…**, choose the roads, the buildings and the trees, and click **Import World**.
3. Click tiles on the map to work on some of them, or none to work on all.
4. In **Textures**, click **Preview on Map**, then **Paint All**.
5. In **Report**, click **Check Terrain**.

## The window {#window}

The sections are on the left and the map of the tiles on the right. The list over the map changes what it shows: the picture, the land classes, the result of the texture rules, the height or the slope.

![Terrain Builder window](/images/ui/unityBuilder.webp)

- Click selects a tile, `Ctrl` or `Cmd` adds one, and `Shift` takes the rectangle up to it.
- **Field Descriptions** writes what each field does under it. The **?** of a section explains the section.
- `Ctrl+Z` undoes everything the window does to the ground, heights and paint included.

## Import a world {#import}

1. Export the terrain with **Unity tiles**. For a real place, keep its `city.json` beside `terrain.json` or one folder up.
2. In **Import**, click **Choose Export…** and pick `unity/terrain.json`. The window shows what is inside.
3. In **Roads**, **Buildings** and **Trees**, choose what comes, and how.
4. Under **When it ends**, choose **One Scene**, or **Split into Tiles** for a world too large to keep in memory.
5. Read the time beside the button and click **Import World**.

![Import, in the Terrain Builder](/images/ui/place-import.webp)

- The parts come in the right order: the roads shape the ground, and then the buildings and trees stand on it.
- After a **Cancel**, or to add something later, click **Import What Is Missing**. What is in the scene does not come again.
- Trees need models of yours: drag as many prefabs as you want into **Trees**, each with its type. Without any, no tree comes. See [Add the trees](../real-place/import.md#trees).
- With Arcade Road Builder in the project, **Roads** offers it too. [Streets, buildings and trees](unity-city.md) explains each choice.

A split world has a section of its own, **World**: see [Edit a split world](unity-edit-tiles.md).

## Import a heightmap from another program {#heightmap}

1. In **Heightmap**, type the **Width** of the area in metres.
2. Type the height of a black pixel in **Lowest** and of a white pixel in **Highest**. For an EXR or 32-bit TIFF with real heights, turn on **Meters** instead.
3. Choose the number of **Tiles**. Tiles of 1 to 2 km suit driving.
4. Click **Import Heightmap** and choose a RAW, R16, PNG, TIFF or EXR file.

- A RAW file has to be square, with 16 bits for each sample. **Big Endian** and **South First** are for programs that write it that way.
- Without a picture, the ground gets colours by height and slope.

## Change the heights {#heights}

1. Select the tiles on the map.
2. In **Heights**, choose a tool: **Move**, **Scale**, **Flatten**, **Smooth** or **Replace** with a heightmap.
3. Set **Fade**: the distance over which the change disappears towards the tiles you did not select.
4. Click **Apply**.

No tool opens a seam: the borders of the other tiles stay where they are. When the new ground is above or below the range of the terrain, all the tiles get a larger range at the same heights.

Do this before you import the roads. Roads shape the ground under them and do not follow a later change.

## Join tiles that do not meet {#seams}

Tiles edited one by one, or made by another tool, can leave cracks. In **Seams**, **Check** measures every border and **Weld Seams** joins them, heights and paint. **Fade** spreads the correction over some metres.

## Paint textures by rules {#textures}

1. Open **Textures**. The rules of the package cover grass, dry grass, forest, soil, sand, snow, town and rock.
2. Click **Preview on Map** to see what they would paint.
3. Click **…** on a rule to change its land classes, colour, heights or slopes, or put your own Terrain Layer in it.
4. Click **Paint All**, or **Paint Selected** for the tiles on the map.

![Fuji painted by land classes](/images/ui/unityBuilderPaint.webp)

| Field | What it does |
| --- | --- |
| **Source** | land classes, or the colours of the picture when the terrain has no [land classes](../maps/land-classes.md) |
| **Spacing** | metres between painted points. A tile has 1024 points a side at most |
| **Border**, **Ragged** | how soft and how irregular the line between two textures is |
| **Picture Far**, **Picture Near** | how much of the map picture covers the textures far away and close to the camera |
| **Picture From**, **Picture To** | the distances between which it grows from one to the other |
| **On Top** | covers the others wherever its height and slope fit: rock on steep ground |
| **Break Repeat** | turns pieces of the texture so that its repeat does not show. Off for planks and other textures with a direction |
| **Keep Hand Work** | leaves the places you painted with the brush of Unity as they are |

Up close you see the textures, and far away the picture of the map: a forest from afar has the colour of its trees, not of its soil. **Only the Look** applies these values without painting again. For an invented terrain, set both to 0 to see only the textures.

To use your own colours: choose **Colours**, put a **Picture**, and pick with the eyedropper the colour that asks for each texture.

The rules are an asset, `Ground Textures`, beside the terrain. **Copy From** takes the rules of another terrain.

## Check the result {#report}

**Check Terrain** measures the size, the range of heights, the borders between tiles, the textures and the distance between the roads and the ground. A line with **Look** says what to do.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| "A road network of Arcade Road Builder shapes this terrain" | the network owns the heights under it | change the ground first, then import the roads |
| "This city.json is of another area" | it is not from the same export as the terrain | choose both files of the same export |
| No **Classes** on the map | the terrain came without land classes | export again with [Land classes](../maps/land-classes.md), or use the colours |
| The repeat of the textures shows | URP or HDRP older than 17 | update the pipeline: the shader needs Unity 6 |
| Pink or missing layers in HDRP | HDRP draws eight layers | turn off rules until eight are on |

## Related

- [A real place in Unity, step by step](../real-place/index.md)
- [Unity terrain](unity-terrain.md)
- [Worlds that load by distance](unity-streaming.md)
- [Edit a split world](unity-edit-tiles.md)
- [Land classes](../maps/land-classes.md)
