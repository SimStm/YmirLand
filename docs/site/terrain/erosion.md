# Erosion, rivers, snow and ice

Water, ice and gravity turn a plain noise into a landscape. These nodes do that work and leave maps you can paint with.

## TL;DR

1. Add **River erosion** after a landform and keep **Kind** on **Open valleys**.
2. Raise the amount until the valleys join. Around 60 works for most mountains.
3. Raise **Fill valleys** for flat valley floors.
4. Add **Snowfield** and move **Snow line** for snow on the summits.
5. Under **Maps of this simulation**, click a map to use it as a mask.

## Which one do I need? {#choose}

| You want… | Node |
| --- | --- |
| valleys that join like a river system | **River erosion** |
| loose stones at the foot of cliffs | **Rockslide**, kind **Scree slopes** |
| rain marks, puddles and mud in detail | **Hydraulic erosion** |
| U-shaped valleys | **Glacial valleys** |
| snow, avalanches, drifts | **Snowfield** |
| a glacier that reaches the sea | **Glacier and sea** |

## Erode with rivers {#rivers}

1. Add **River erosion** after a landform.
2. Keep **Kind** on **Open valleys** for clean plains, or choose **Fine gullies** for many small cuts.
3. Raise the amount until the valleys join.
4. Raise **Downcutting** for deeper rivers.
5. Raise **Fill valleys** for flat valley floors.
6. Change **Variant** to get other rivers with the same settings.

All the settings are in [River erosion](../nodes/river-erosion.md).

::: info Landforms that already have valleys
**Mountain**, **Ridges**, **Volcano**, **Canyon** and **Archipelago** have a **Kind**. **Natural (ridges and valleys)** raises the ground while rivers cut it, so the shape starts with connected valleys. **Classic** is the earlier shape: saved projects keep it, and a **World grid** always uses it.
:::

## Pile stones below the cliffs {#scree}

1. Add **Rockslide** after the erosion.
2. Set **Kind** to **Scree slopes**. The crests stay sharp and the stones stop below them.
3. Move **Angle of repose** to choose how steep the piles are.

**Rest at the angle** is the other kind: it settles every slope at that angle and fills the creases with fine debris. See [Rockslide](../nodes/rockslide.md).

## Cover the summits with snow {#snow}

1. Add **Snowfield**.
2. Move **Snow line** until the snow starts where you want.
3. Raise **Avalanches** to clear the steep slopes.
4. Raise **Melting** to take more snow from the sunny side.
5. Raise **Wind** to pile it up on the sheltered side.
6. Raise **Bury detail** and **Deep snow** for a thick pack that hides the ground.

All the settings are in [Snowfield](../nodes/snowfield.md).

## Use the water and the snow as masks {#maps}

1. Select **River erosion** or **Snowfield**.
2. In **Properties**, find **Maps of this simulation**.
3. Click a map, such as **Flow** or **Deposits**. A new mask node appears.
4. Connect it to the **Mask** of a colour or of another node.

The mask uses the same simulation, so nothing is computed twice.

These nodes are numerical models tuned for looks. They do not predict a real place.

## Erode a slope with rain {#rain}

1. Add **Hydraulic erosion** and connect **Mountain** to **A**.
2. Set 12 steps, rain 50 and evaporation 4.
3. Look at the small channels, and at the mud that settles in the low places.
4. Set 24 steps and compare.
5. To make a spring, paint a **Brush mask** and connect it to **Mask**. The rain falls only there, and the water can run out of it.

![Hydraulic erosion with rain and evaporation](/images/ui/hydroYL.webp)

The edges of the terrain are closed: the water does not leave the map.

## See where the water and the mud go {#water-maps}

1. Add the node of the map you want, from the table.
2. Connect the **original** mountain to it, not the eroded one.
3. Copy the settings and the mask of the erosion node.

| Node | What it shows |
| --- | --- |
| [Cumulative discharge](../nodes/cumulative-discharge.md) | how much water passed in each place |
| [Erosion maps](../nodes/erosion-maps.md) | the mud still in the water, the flow, the worn ground or the deposits |
| [Flood](../nodes/flood.md) | the surface of the water |

Plants can grow on the same terrain: see [Species competition](../nodes/species-competition.md) and [Plant colonization](../nodes/plant-colonization.md).

## Stop the erosion and continue later {#checkpoints}

1. Select **Hydraulic erosion** and set 12 steps with rain 50.
2. Click **Save pass**.
3. Set the rain to 0 and raise the evaporation.
4. Click **Continue**. The water and the mud that were left keep moving, with the new settings.
5. Click **Save pass** again to keep this part too.

![Saved state after 12 steps](/images/ui/erosionSaved.webp)

![Continuing with another 12 steps](/images/ui/erosionResume.webp)

In **12 + 12**, the first number is the saved steps and the second is the steps you are editing.

| Button | What it does |
| --- | --- |
| **Save pass** | keeps the result so far |
| **Continue** | runs more steps from the saved result |
| **Revert to saved** | drops the steps you are editing |
| **Reset** | erases the passes and starts again from the input |

Each node holds up to 12 passes or 240 steps, and a project up to 480 steps. The passes are saved with the project. If you change the input, the mask or the resolution, YmirLand runs them again, and the export does the same.

## Build a polar island {#polar}

1. Save your project, because a preset replaces the graph.
2. Click the **Polar** preset in the **Library**.
3. Select **Glacier and sea**.
4. Lower the snow line for more ice.
5. If the ice ends above the coast, raise the sea level.
6. Raise **Steps** and **Drift** to send the floes away.
7. Change **Current** to choose their direction: 0° is east and 90° is south.
8. Click **Copy settings to polar outputs**. The colour now follows the same ice.
9. Select **Surface** to see everything together.

![Polar terrain and the two branches of its graph](/images/ui/polarPreset.webp)

## Get a mask of the ice floes {#floes}

1. Add **Ice floes**.
2. Connect the original mountain to **A**.
3. Select **Glacier and sea** and click **Copy settings to polar outputs** again.
4. Use the new mask to mix two textures, or export it.

The ice is computed on up to 257 × 257 cells and enlarged to the size of the terrain. The steps have no real duration.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| Erosion looks different at another resolution | the water follows the grid | choose the final **Resolution** before fine tuning |
| Soft river banks | the terrain is tall for its **Width** | raise **Width** or lower **Peak elevation** |
| A map does not match the terrain | the map comes from another simulation | make it again under **Maps of this simulation** of the right node |

## Related

- [Mountain terrain](../tutorials/mountains.md)
- [Rock](rock.md)
- [Large terrains and the graphics card](large-terrains.md)
