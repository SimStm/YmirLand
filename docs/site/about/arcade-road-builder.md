# Arcade Road Builder (coming soon)

Arcade Road Builder is a separate SIMSDEV product for Unity that builds complete road networks. It is not out yet, and YmirLand does not need it.

## TL;DR

1. YmirLand alone gives you **simple road meshes and modular buildings** in Unity.
2. Arcade Road Builder will be sold separately, and is **coming soon**.
3. When both are in the same Unity project, **Import Road Splines** hands the streets to Arcade Road Builder by itself.

## What each one builds {#compare}

| In Unity | YmirLand package | With Arcade Road Builder |
| --- | --- | --- |
| Streets | simple meshes with one surface, over the terrain | road network with lanes and markings |
| Crossings | the meshes overlap | real intersections and crosswalks |
| Sidewalks, lamps, benches, traffic lights | left out | built, in the style of the country |
| Bridges and tunnels | left out | built, with the terrain cut and filled |
| Buildings | modular, inside the real footprints | the same: they come from YmirLand |
| Trees | your models on the mapped points | the same |

## Using both {#both}

This part works for people who already have the asset. Nothing has to be set up.

If the Arcade Road Builder asset is in the Unity project, **Import Road Splines** builds its road network instead: real intersections, crosswalks, lanes, bridges and a terrain cut and filled to fit the roads. It is a separate product and is not part of YmirLand; without it the roads above are used. Nothing has to be set up.

1. Import the terrain.
2. Import the roads. The network covers only the selected grid and carries the map credits.
3. Import buildings and trees, which then stand on the shaped ground. Imported before the roads, they stay at the old height and the Console warns you.

Undo removes the network and gives the relief back. To import again without undo, delete the roads of the network first and the network after them. Road tunnels are built too and open holes in the terrain; undo closes them. Options in **Tools → YmirLand**, kept until the Editor closes: **Use Arcade Road Builder** (on) goes back to the YmirLand roads when off, and **Footways in Arcade Road Builder** (on) also builds footways, paths and steps; a pavement that only follows a street is left out.

### Streets in the style of the country {#look}

The importer reads the country from the map and picks the traffic lights, the colour of the centre line and the side to drive on. São Paulo gets Brazilian streets with nothing to set.

1. To choose another style, open **Tools → YmirLand → Street Look** before importing: **Plain**, **Brazil**, **United States**, **Canada**, **Japan**, **Australia**, **Europe** or **United Kingdom**. Other countries get **Plain**.
2. For streets without sidewalks, lamps, benches, traffic lights and signs, turn off **Tools → YmirLand → Sidewalks and Street Objects** before importing.

Country borders are approximate: within some 50 km of one, check the style and choose it by hand if needed. An older version of Arcade Road Builder without these options imports the streets as before.

### Memory for large maps {#memory}

Complete roads need memory: about 6 GB for 4,000 roads, 12 GB for 12,000 and 34 GB for 48,000, a whole island. YmirLand tells you before it is a problem:

- **When you export**: a region under **Saved regions** shows what its roads need in Unity when this computer has less memory, or less of it free, and **Unity** asks before it exports. The export itself is not affected.
- **When you import the roads in Unity**: the package compares the map with the memory that is available and asks before it starts.

With little memory, import in parts:

1. In Unity, save the scene and import the roads as usual.
2. In the question about memory, click **Import in Parts…**. The **Import Map** window of Arcade Road Builder opens with the map and your choices.
3. Click **Import Roads**. The map is divided into scenes. Each one is built, saved and unloaded before the next one starts, so memory only has to hold one part: about 14 GB for that island, and less with fewer **Roads per Part**.
4. To stop, click **Cancel** or close Unity. Open the scene again and click **Continue Import** to go on.
5. Open only the parts you work on. All of them open together need as much memory as the map in one piece.

To use parts even with enough memory, turn on **In Parts** in the **Import** section of the [Terrain Builder](../export/unity-builder.md#import). In a world [split into tiles](../export/unity-streaming.md#large), roads in parts let you open only some tiles.

**Remove All Parts**, in the same window, deletes the parts and gives the relief back. Import in Parts needs a version of Arcade Road Builder that has it. The simple roads of YmirLand need far less and are not divided.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The streets are still simple meshes | the asset is not in the project, or its option is off | turn on **Tools → YmirLand → Use Arcade Road Builder** and import the roads again |
| Buildings and trees at the wrong height | they were imported before the roads | import the buildings and trees again |
| Streets with small steps or uneven edges in a very large map | a network keeps positions in single precision, counted from the middle of its roads: steps of 1.6 cm at 200 km and 6 cm at 800 km | export the city you drive in as an area of its own. For the roads of a whole country, turn **Use Arcade Road Builder** off and import the simple roads, which keep their centimetres |
| "Not enough memory" when importing the roads | the map needs more than is available now | choose [Import in Parts](#memory), close other programs, or export a smaller area |
| Streets in the style of another country | the area is close to a border | choose it in **Tools → YmirLand → Street Look** and import the roads again |

## Related

- [A real place in Unity, step by step](../real-place/index.md)
- [Streets, buildings and trees in Unity](../export/unity-city.md)
- [From the map to Unity](../tutorials/map-to-unity.md)
