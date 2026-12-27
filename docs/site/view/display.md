# Display and light

Change how the terrain looks on screen: style, sun, sky, fog and detail. Nothing here changes the terrain or the export.

## TL;DR

1. Click **Display** on the 3D view.
2. Choose a style: **Realistic**, **Clay**, **Data** or **Mesh**.
3. Turn the **Sun direction** and lower the **Sun elevation** for longer shadows.
4. Raise **On-screen quality** when you want to look closely.

![The Display card](/images/ui/display.webp)

## Show small relief with light {#lighting}

1. Open **Display** on the 3D view.
2. Lower **On-screen quality** to 129.
3. Turn on **Full-grid normals and AO**. The gullies show again, on the same light mesh.
4. Raise **Sky occlusion** to darken the hollows.

![Full-grid normals and sky occlusion](/images/ui/lightGrid.webp)

Light changes only the look, never the heights. Overhanging cliffs use the light of the mesh.

## Paint what the water did {#alluvial}

1. Save your project and click the **Alluvial material** preset in the **Library**.
2. Select **Alluvial material**. The eroded height is on **A**, the flow on **B** and the deposits on the mask.
3. Raise the amount for darker wet ground and more sand. Steep slopes show rock.
4. Select **Surface** to see it on the terrain.

![Alluvial graph](/images/ui/alluvial.webp)

![Unity grid after reload](/images/ui/alluvialUnity.webp)

The two maps of the erosion take the **original** height, not the eroded one, and need the same settings as the erosion. See [Erosion maps](../nodes/erosion-maps.md) and [Alluvial material](../nodes/alluvial-material.md).

## Carve broad valleys and keep the maps in step {#broad}

1. Select **Hydraulic erosion**.
2. Raise **Broad-scale erosion** to 85. A wide erosion runs before the fine one.
3. Click **Sync erosion and maps**. The maps that take the same height get the same settings.
4. Select **Surface** again.

![Broad-scale control and matching branches](/images/ui/hydroSync.webp)

Nodes with saved passes are not changed by the button.

## Draw fewer triangles far away {#distance}

1. Open **Display** and set **On-screen quality** to 513.
2. Turn on **Distance-based detail**.
3. Zoom in on a peak. The counter shows how many triangles are drawn.
4. Lower **Visual tolerance** to keep small shapes, or raise it to draw less.

![Distant mesh](/images/ui/lodFar.webp)

![Closer mesh](/images/ui/lodNear.webp)

This changes only the view. Large photos (2K to 8K) use the whole mesh, and the export uses the **Resolution** of the terrain.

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
