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
| Bridges and tunnels | left out | built, with the terrain cut and filled |
| Buildings | modular, inside the real footprints | the same: they come from YmirLand |
| Trees | your models on the mapped points | the same |

## Using both {#both}

This part works for people who already have the asset. Nothing has to be set up.

If the Arcade Road Builder asset is in the Unity project, **Import Road Splines** builds its road network instead: real intersections, crosswalks, lanes, bridges and a terrain cut and filled to fit the roads. It is a separate product and is not part of YmirLand; without it the roads above are used. Nothing has to be set up.

1. Import the terrain.
2. Import the roads. The network covers only the selected grid and carries the map credits.
3. Import buildings and trees, which then stand on the shaped ground. Imported before the roads, they stay at the old height and the Console warns you.

Undo removes the network and gives the relief back. To import again without undo, delete the roads of the network first and the network after them. Road tunnels are built too and open holes in the terrain; undo closes them. Two options in **Tools → YmirLand**, kept until the Editor closes: **Use Arcade Road Builder** (on) goes back to the YmirLand roads when off, and **Footways in Arcade Road Builder** (on) also builds footways, paths and steps; a pavement that only follows a street is left out.

## Related

- [Streets, buildings and trees in Unity](../export/unity-city.md)
- [From the map to Unity](../tutorials/map-to-unity.md)
