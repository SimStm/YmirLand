# Rock

Show what the ground is made of: layers cut into steps, slabs, cracks, stones that break off and roll, and cliffs that lean over.

## TL;DR

1. Add **Rock layers** after a landform. Choose **Steps** for shelves or **Tilted sheets** for long beds.
2. Raise the amount until the layers show on the slopes.
3. Add **Rockfall** last, to let pieces break off steep faces and pile up below.
4. Under **Maps of this simulation**, click **Stones** or **Gravel** to colour only the debris.

## Show the layers of the rock {#layers}

1. Add **Rock layers** after a landform.
2. Choose the **Kind**: **Tilted sheets** for long beds everywhere, even on flat ground, or **Steps** for shelves that follow the altitude.
3. Raise the amount until the layers show.
4. Raise **Relief strength** to let the layers reshape the terrain.

## Crack the ground into blocks {#cracks}

1. Add **Fractures** after the layers.
2. Move **Cells per side** for larger or smaller blocks.
3. Raise **Shifted blocks**. Each block sinks and leans on its own.

For blocks that break through the slopes, use [Rock slabs](../nodes/rock-slabs.md) and raise **Cover the terrain**.

## Let the stones fall {#rockfall}

1. Add **Rockfall** as the last height node.
2. Lower **Angle of repose** to let more faces break.
3. Set **Number of stones** and **Stone size**. The size is the one of the largest stone.
4. Raise **Bounce** to send them farther.
5. Under **Maps of this simulation**, click **Stones**, **Gravel**, **Paths** or **Scars** to use them as masks.

Small pieces pile up as gravel, and large ones stay as single stones, up to 120,000 of them.

Stones are measured in metres, from the **Width** of the terrain. A stone smaller than one sample only counts as gravel, so raise the **Resolution** to see small stones.

## Shape an overhanging cliff {#cliff}

1. Save your project, because a preset replaces the graph.
2. Click the **Cliff** preset in the **Library**.
3. Select **Surface**.
4. Set **Offset** to 16. On a terrain 2,000 m wide, the top moves up to 320 m.
5. Set **Direction**: 0° is north and 90° is east.
6. Click **Side view** on the 3D view.
7. Raise **Ledge height** to move only the top.
8. Lower **Transition** for a sharper bend.
9. Check that the cliff does not cross itself. An offset of 0 turns it off.

![Cliff connections](/images/ui/cliff.webp)

![Overhang silhouette](/images/ui/cliffSide.webp)

## Export the cliff {#cliff-export}

1. Select **Surface** and make it the final output.
2. Press `Ctrl+E`.
3. In your engine, import the OBJ or USD of the ZIP as a mesh.

Only the meshes have the overhang. Height maps and Unity Terrains store one height for each point, so they keep the terrain without it. The full grid is in `terrain-full.ply`. If `mesh.target_met` is false in `manifest.json`, the lighter mesh did not reach the error you asked for.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| No stones | each one is smaller than a sample | raise **Resolution** or **Stone size** |
| No overhang in Unity | a Unity Terrain holds one height per point | import the OBJ mesh of the ZIP |
| Layers only on walls | the ground is flat elsewhere | choose **Tilted sheets** |

## Related

- [Canyons and gorges](../tutorials/canyon.md)
- [Forest, cliffs and waterfalls](../tutorials/forest.md)
- [Erosion, rivers, snow and ice](erosion.md)
