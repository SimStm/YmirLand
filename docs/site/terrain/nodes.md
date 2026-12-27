# How nodes work

A terrain is a chain of small steps called nodes: one makes mountains, the next erodes them, another gives them colour. Connect them and change any step at any time.

![Terraces and ridges connected to Mix](/images/ui/nodes.webp)

## TL;DR

1. Put the pointer over the graph and press `Tab`. Type a node name, an amount if you like, and press Enter.
2. Click a node to see its result in the views and its settings in **Properties**.
3. Drag from the dot on the right of a node to a dot on the left of another to connect them.
4. Right-click the last node and choose **Use as final output**. The export writes that node.

## Three kinds of result {#kinds}

| Kind | What it is | Examples |
| --- | --- | --- |
| Height | the shape of the ground | **Ridges**, **River erosion**, **Snowfield** |
| Mask | where something happens, from black (no) to white (yes) | **Altitude mask**, **Snow**, **River water** |
| Colour | the picture on the ground | **Satellite colour**, **Texture**, **Texture layer** |

**Surface** joins a height and a colour. It is normally the last node.

## Insert and connect nodes faster {#quick}

1. Put the pointer over the graph and press `Tab`, or click **+**.
2. Type a name or its initials. Add the amount if you like: `re 70` inserts **River erosion** at 70.
3. Press **Enter**. The node appears at the pointer, connected to the selected one.
4. If an input is marked on the node, it still needs a source. Click **Connect for me** to link the free inputs to the nearest node of the right type.

![Insert node by name](/images/ui/quick-insert.webp)

Every node has its own page, with a picture and all its settings: see [All nodes](../nodes/index.md).

## Choose what the export writes {#output}

The **final output** is the node with the flag. The selected node only changes what the views show.

1. Right-click the node you want to export.
2. Choose **Use as final output**. The flag moves to it.
3. To send the maps of other nodes in the same ZIP, turn on **Export too** in each of them. They go to the `layers` folder.

## Compare erosion on one ridge {#first}

1. Open a new project.
2. In the **Terrain** tab, set the seed to 42, the peak to 1600, the roughness to 60 and the resolution to 513.
3. Click **Ridges** and turn the 3D view to see the outline.
4. Select **Thermal**.
5. Raise the erosion from 4 to 20. The steep peaks shed material onto the slopes.
6. Click **Ridges** again. It did not change: every node keeps its own result.

## Mix terraces and ridges {#mix}

1. With **Thermal** selected, click **Terraces** in the **Library**.
2. Set it to 8. The height is cut into steps.
3. Add **Mix**.
4. Connect **Terraces** to **A** and **Ridges** to **B**. One output can feed several nodes.
5. Move the weight of B from 0 to 100. You go from the steps to the original ridges.

| To do this | Do this |
| --- | --- |
| move a node | drag it |
| duplicate or disconnect a node | right-click it |
| put a **Thermal** in the middle of a height link | double-click the link |
| undo | press `Ctrl+Z` |

## Texture only the summits {#branches}

1. Select **Ridges** and add **Altitude mask**.
2. Set its threshold to 65. In the 2D view, the summits are white.
3. Add **Texture** and load a PNG or JPEG in **Properties**.
4. Add **Surface**.
5. Connect **Ridges** to **A**, **Texture** to **B** and **Altitude mask** to **Mask**. The picture appears only on the white areas.
6. Add **Invert mask** after the mask to swap summits for valleys.

To bring a mask painted in another program, use [Mask file](../nodes/mask-file.md).

## Choose the quality {#help}

1. Work with a **Resolution** of 513 or 1025. This is the terrain that is computed and exported.
2. Open **Display** on the view and set **On-screen quality**. This is only what you see.
3. Raise the on-screen quality to 513 or more to look at roads and small details.
4. Raise the **Resolution** when the terrain is ready.

| Limit | Value |
| --- | --- |
| Nodes in a graph | 64 |
| Resolution | up to 8193 samples per side ([large terrains](large-terrains.md#large-terrains)) |
| On-screen quality | 65 to 4097 samples per side, never more than the resolution |
| Draft export | 257 samples per side |

The first picture is a quick draft and can change a little when the computation ends.

## Drive an amount with a formula {#variables}

1. Open **Variables and resolution** in **Properties**.
2. Type `base = roughness / 2`. Use one line for each variable.
3. In **Amount formula**, type `base + 5`. With a roughness of 60, the amount becomes 35.
4. Clear the formula to use the slider again.

Formulas take a decimal point and the signs `+`, `-`, `*` and `/`. The names `seed`, `relief` and `roughness` are the values of the terrain.

## Compute one node on a smaller grid {#node-resolution}

1. Select a slow node, such as an erosion.
2. Under **Variables and resolution**, choose a smaller resolution for it, such as 129 × 129.
3. Look at the result. The node works on the small grid and its result is enlarged to the size of the project.
4. Go back to the full resolution before you export, because small details and the reach of the water change with the grid.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| A warning on an input of a node | that input still needs a source | click **Connect for me** |
| A link does not stick | the types differ, or it would make a loop | connect height to height, mask to mask, colour to colour |
| The export has the wrong terrain | the flag is on another node | right-click the right one and choose **Use as final output** |

## Related

- [Organise a graph](../projects/organise.md)
- [Mountain terrain](../tutorials/mountains.md)
- [Interface tour](../guide/interface.md)
