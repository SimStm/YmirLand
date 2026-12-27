# Roads and sculpting by hand

Draw a road that flattens the ground under it, or raise and dig the terrain with a brush.

## TL;DR

1. Add **Path** and draw a line in the 2D view.
2. Add **Road**, with the terrain on **A** and the path on **Mask**.
3. For free changes, add **Sculpt** after the terrain and draw in 2D.
4. Strength above 50 raises the ground, below 50 digs.

## Draw a road {#draw}

1. Add **Path**.
2. Draw a line in the 2D view.
3. Drag its points to adjust the curves.
4. Add **Road**.
5. Connect the terrain to **A** and the path to **Mask**.
6. Look at the flat strip in 3D. The road follows one even slope from end to end.

For streets of a real city, use [Real map](../guide/first-map.md) instead of drawing them.

## Sculpt by hand {#sculpt}

1. Add **Sculpt** after the terrain.
2. Choose the width of the brush.
3. Set the amount: above 50 raises the ground, below 50 digs.
4. Draw in the 2D view.
5. Add another **Sculpt** for the next stroke. Each node keeps one.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| The road is thin or ragged | the view has few samples | raise **On-screen quality** to 513 or more |
| A new stroke replaced the old one | each **Sculpt** holds one stroke | add another **Sculpt** after it |

## Related

- [How nodes work](nodes.md)
- [Streets, buildings and trees in Unity](../export/unity-city.md)
