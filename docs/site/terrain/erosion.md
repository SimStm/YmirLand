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

## Erode with rivers and cover with snow {#rivers}

1. **River erosion** cuts connected valleys. **Kind** chooses **Open valleys**, with clean plains and filled basins, or
   **Fine gullies**. **Large valleys** and **Fine valleys** set the scale, **Downcutting** how
   deep the rivers go, **Deposition** how much settles, and **Angle of repose** how steep the banks stay. Change
   **Variant** for another drainage with the same settings. **Fill valleys** spreads the sediment over the valley floors
   as nearly level ground. For debris below cliffs, add **Rockslide** and set **Kind** to **Scree slopes**: the crests
   stay sharp and the material rests at the **Angle of repose**. **Rest at the angle** settles every slope at that
   angle and fills the creases with fine debris.
2. **Snowfield** adds snow above the **Snow line**. **Avalanches** moves it off steep slopes, **Melting** takes more from
   the side facing the sun, and **Wind** piles it up in the lee. **Bury detail** lets a thick pack hide the relief, and
   **Deep snow** adds up to three times as much.
3. Both have **Maps of this simulation** in Properties: flow, wear and deposits, or snow and avalanches. One click
   inserts the map as a mask that uses the same run, so nothing is computed twice.
4. **Levels** changes the range and curve of a height, **Combine heights** joins two with nine modes, and **Cells**
   makes peaks, cracks or plates.
5. For rock, **Rock layers** cuts tilted steps, **Rock slabs** breaks blocks through the slopes (raise **Cover the
   terrain** to break all of it into ledges), and **Fractures** opens cracks. **Glacial valleys** carves as ice does:
   **U-shaped valleys** or a **Wide ice sheet**. **Ramp** makes a slope, a cone or a dome to start from.
6. **Mountain**, **Ridges**, **Volcano**, **Canyon** and **Archipelago** have a **Kind**. **Natural (ridges and valleys)**
   raises the ground while rivers cut it, so the shape starts with connected valleys. **Classic** is the earlier shape;
   saved projects keep it, and tiled worlds always use it.

These nodes are numerical models tuned for looks. They do not predict a real place.

## Erode a slope with rain {#rain}

![Hydraulic erosion with rain and evaporation](/images/ui/hydroYL.webp)

1. Connect **Mountain** to input A on **Hydraulic erosion**. Set 12 steps, rain 50 and evaporation 4%. Compare with 24 steps. Moving water picks up soil and deposits some of it downstream.
2. Connect **Brush mask** to Mask for a local spring. This controls rainfall location. Water can cross the painted boundary. Terrain edges are closed.
3. Connect **Cumulative discharge** and **Suspended sediment** to the original mountain in separate branches. Match settings and masks. Use **Flood** for the water surface. The depth mask saturates at 12% of vertical range.
4. In **Species competition**, vary moisture and sea level. The seed controls initial distribution. This produces a texture. **Plant colonization** outputs a coverage mask. Steps are model units without a physical time scale.

## Resume hydraulic erosion {#checkpoints}

1. Connect the height output of **Mountain** to **Hydraulic erosion**. Select the erosion node and use 12 steps with rain at 50. Click **Save pass** and save the project.
2. Reopen the project. The preview shows the bed after 12 steps. Set rain to zero and raise evaporation. Click **Continue** to see how the remaining water and sediment move.

![Saved state after 12 steps](/images/ui/erosionSaved.webp)

3. In **12 + 12**, the first number counts saved steps and the second counts editable steps. **Revert to saved** drops the preview. **Save pass** incorporates it. **Reset** clears the node history and runs from the input with current settings.

![Continuing with another 12 steps](/images/ui/erosionResume.webp)

This also works with sediment, flooding, depth, runoff, channels and pigment. Each node holds up to 12 passes or 240 steps. The project holds 480 saved steps. The local cache speeds up resuming. Changing input, mask, texture or resolution replays the passes on the new grid. Export also replays the passes. Save the project to take the history to another machine.

## Build a polar island {#polar}

![Polar terrain and the two branches of its graph](/images/ui/polarPreset.webp)

1. Save the current graph before choosing **Polar** in the library. A mountain feeds **Glacier and sea** for elevation and **Polar palette** for colour. Select the final surface to see them together.
2. Select the glacier. Lower the snow line to increase accumulation. Set sea ice to zero to isolate calving. If the glacier ends above the coast, raise the sea or lower the snow line. A source mask limits new ice. Fragments can travel beyond the mask.
3. Increase steps and drift, then compare a current of 0° (east) with 90° (south). Choose **Copy settings to polar outputs** to align nodes with the same terrain and mask inputs. This copies the sliders once. Select the surface again.
4. Add **Ice floes** and connect the same original mountain to A. Copy settings from the glacier again. Select the new mask for export or use it to mix two textures.

The simulation uses up to 257 × 257 cells. Higher output resolutions interpolate the result. Rigid fragments can stop against each other or the coast. Steps are artistic controls without a fixed duration.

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
