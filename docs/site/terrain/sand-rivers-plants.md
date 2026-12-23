# Sand, wandering rivers and plants

Three simulations that change the terrain and tell you where the sand, the water and the plants ended up.

## TL;DR

1. Add **Wind-blown sand**, **Meandering river** or **Plant succession** after the relief.
2. Set the **Width** of the terrain first: sizes are in metres.
3. Move the main amount until you like the shape.
4. Click a map under **Maps of this simulation** and use it as the mask of a **Texture layer**.

## Dunes, wandering rivers and plants {#dunes-rivers-plants}

Three simulations change the terrain and leave maps to colour it. Add each map as a mask under **Maps of this simulation**. Sizes and slopes are measured in metres, so the ground width of the terrain matters.

**Wind-blown sand** carries sand from the side the wind blows from.

1. Set **Wind from** with the compass: 270 is a west wind. The long side of every dune faces it.
2. **Amount of sand** goes from single dunes on bare rock to a sea of sand. **Dune size** is the distance between crests.
3. **Turning wind** makes it blow from two sides in turn, which breaks long crests into shorter, crossed ones.
4. Behind a hill the air is calm and sand piles up there. **Calm air** is that zone; **Sand** and **Dune crests** are the other maps.

**Meandering river** finds the longest river of the terrain and lets it move. Bends grow, shift downstream and are cut off.

1. **Time to move** is how long the river had. **River width** also sets the size of the bends.
2. **Firm hillsides** keeps it inside its valley. A mask on the node says where the banks may give way.
3. Maps: **River water**, **Old beds** (brighter where the river passed last), **Oxbow lakes**, **Flood plain** and **Sand bars**. On steep ground a river runs straight, so it starts to wander where the slope gets gentle.

**Plant succession** grows grass, then shrubs, young trees and old forest, each preparing the ground for the next.

1. **Steps** is the time. **Tree line**, **Water line** and **Moisture** say where plants can live; slopes that face **Sun from** are drier.
2. **Dead zones** opens gaps from storms, fire and drought. Grass comes back there first. They are also a map.
3. **Canopy height** raises the terrain under the trees. At 0 the height does not change and only the maps are made.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| Dunes too small to see | the terrain is wide | raise **Dune size** or lower **Width** |
| The river does not bend | the ground is steep | lower **Peak elevation**, or add **River erosion** with **Fill valleys** first |
| No trees | the ground is above the **Tree line**, or dry | raise **Tree line** or **Moisture** |

## Related

- [A river across a valley](../tutorials/river.md)
- [Forest, cliffs and waterfalls](../tutorials/forest.md)
- [Colour](colour.md)
