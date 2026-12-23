# Rock

Show what the ground is made of: layers cut into steps, slabs, cracks, stones that break off and roll, and cliffs that lean over.

## TL;DR

1. Add **Rock layers** after a landform. Choose **Steps** for shelves or **Tilted sheets** for long beds.
2. Raise the amount until the layers show on the slopes.
3. Add **Rockfall** last, to let pieces break off steep faces and pile up below.
4. Under **Maps of this simulation**, click **Stones** or **Gravel** to colour only the debris.

## Break the rock and let it fall {#rockfall}

1. Add **Rock layers** after a landform. **Tilted sheets** draws long beds across the whole terrain, flat ground too, with a few faults; **Steps** follows the altitude, as before. **Relief strength** goes past the natural size: at 100 the layers reshape the terrain.
2. In **Fractures**, **Shifted blocks** makes each piece between the cracks sink and lean on its own.
3. Add **Rockfall** last. Pieces break off faces steeper than the **angle of repose**, roll down and stop. Small ones pile up as gravel; large ones stay as single stones.
   - **Number of stones** goes up to 120,000 pieces, each followed on its own. **Stone size** is the largest one.
   - **Bounce** sends them further and spreads them sideways.
4. Under **Maps of this simulation**, add **Stones**, **Gravel**, **Paths** or **Scars** as masks, for example to colour only the debris.

Stones and slopes are measured in metres: they use the ground width of the terrain. A stone smaller than one sample only counts as gravel, so raise the resolution to see small stones. For the same reason, River erosion in **Open valleys** softens the banks of terrain that is tall for its width.

## Shape an overhanging cliff {#cliff}

1. Save before choosing **Cliff** in the library. The preset replaces the graph. Mesa height enters port A on **Surface** and the texture enters B.
2. Select **Surface**. Try an offset of 16%. On terrain 2,000 m wide the summit moves up to 320 m. Direction starts at north at 0° and turns east at 90°. The optional mask limits both displacement and color blending.

![Cliff connections](/images/ui/cliff.webp)

3. Click **Side view** in 3D. Raise ledge height to shift only the summit. Reduce transition to concentrate the bend. Inspect the mesh for intersections. Set offset to zero to disable displacement.

![Overhang silhouette](/images/ui/cliffSide.webp)

Export with **Surface** selected. The ZIP includes the full grid with UVs in `terrain-full.ply`, simplified OBJ and USD meshes and XYZ points. Check `mesh.target_met` in `manifest.json` before using the adaptive mesh. Displacement applies at the 3D output. Heightmaps, terrain normal maps and native Unity Terrains retain the original relief. Import the OBJ as a mesh to show the overhang in Unity.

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
