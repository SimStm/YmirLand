# Display and light

Change how the terrain looks on screen: style, sun, sky, fog and detail. Nothing here changes the terrain or the export.

## TL;DR

1. Click **Display** on the 3D view.
2. Choose a style: **Realistic**, **Clay**, **Data** or **Mesh**.
3. Turn the **Sun direction** and lower the **Sun elevation** for longer shadows.
4. Raise **On-screen quality** when you want to look closely.

![The Display card](/images/ui/display.webp)

## Light the full grid and paint erosion {#lighting}

Choose **Alluvial material** in the library. Select the surface and, in **Display**, lower the on-screen quality to 129. Toggle full-grid lighting to compare the same geometry. Adjust sky occlusion to bring out gullies. Lighting changes shading only. Overhanging surfaces use mesh lighting.

![Full-grid normals and sky occlusion](/images/ui/lightGrid.webp)

1. Follow the mountain into hydraulic erosion. The two erosion maps take the same **original** height input. Match their rain, evaporation, strength and iterations to the erosion node.
2. Select an erosion map. Flow sums outgoing water, wear sums material picked up and deposits sum material put down. Suspended sediment is the amount still in the water at the end. Each mask is normalized separately. Flow uses logarithmic compression.
3. Connect eroded height to A of Alluvial material, flow to B and deposits to the optional mask. Steeper slopes expose rock. Strength controls the dark wet tint and sandy deposits. Try disconnecting the deposit mask.
4. Feed the same eroded height and material to Surface. Export a 4 × 4 Unity grid. Base color is baked into each tile. The importer does not apply the separate normal and occlusion maps automatically. Scene lighting affects the result.

![Alluvial graph](/images/ui/alluvial.webp)

![Unity grid after reload](/images/ui/alluvialUnity.webp)

### Carve broad valleys

Select hydraulic erosion. Raise **Broad-scale erosion** to 85. A quarter-resolution pass adds only the elevation change before the full-resolution pass. Zero preserves the original single pass. Choose **Sync erosion and maps** to copy the simulation settings, resolution and strength expression to matching branches sharing the same height and rain mask. Saved phases are excluded. Select Surface again to see the material.

![Broad-scale control and matching branches](/images/ui/hydroSync.webp)

## Adapt the preview to camera distance {#distance}

1. Choose **Highlands**, set the mesh to 513 × 513 and enable **Distance-based detail**, both in **Display** on the view.
2. Zoom toward the peak. The triangle counter shows the current count and percentage of the full mesh. The editor keeps more triangles near rough slopes than on flat ground.
3. Lower the pixel tolerance to protect small features. Raise it to simplify more aggressively. This is an estimate based on camera distance and elevation error. All patches keep their shared edges.

![Distant mesh](/images/ui/lodFar.webp)

![Closer mesh](/images/ui/lodNear.webp)

The toggle starts off. It changes the preview only. Overhangs keep a fixed mesh. Quick photos capture the current viewport, while 2K–8K photos use the full selected mesh. Exports use the terrain build settings.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| Turning the view is slow | the mesh is dense | lower **On-screen quality**, or turn on **Distance-based detail** |
| The terrain is all one grey | the style is **Clay**, or the view shows a height without colour | choose **Realistic** and select **Surface** |
| The export has other colours | the display colours are only for the screen | connect a colour to **Surface** |

## Related

- [Photos up to 8K and walking](photo.md)
- [Views, in the interface tour](../guide/interface.md#views)
- [Colour](../terrain/colour.md)
