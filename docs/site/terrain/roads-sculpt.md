# Roads and sculpting by hand

Draw a road that flattens the ground under it, or raise and dig the terrain with a brush.

## TL;DR

1. Add **Path** and draw a line in the 2D view.
2. Add **Road**, with the terrain on **A** and the path on **Mask**.
3. For free changes, add **Sculpt** after the terrain and draw in 2D.
4. Strength above 50 raises the ground, below 50 digs.

## Draw a road {#draw}

1. Add **Path** and draw in 2D. Drag control points to adjust the curves.
2. Connect Ridges to A on **Road** and Path to Mask. Inspect the flattened strip in 3D. The grade follows a plane fitted to the path.
3. For freehand edits, connect **Sculpt** to your ridges and draw in 2D. Choose a brush width. Strength above 50 raises terrain, below 50 digs. Each node stores one stroke. Chain another to keep the previous stroke.

For streets of a real city, use [Real map](../guide/first-map.md) instead of drawing them.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The road is thin or ragged | the view has few samples | raise **On-screen quality** to 513 or more |
| A new stroke replaced the old one | each **Sculpt** holds one stroke | add another **Sculpt** after it |

## Related

- [How nodes work](nodes.md)
- [Streets, buildings and trees in Unity](../export/unity-city.md)
