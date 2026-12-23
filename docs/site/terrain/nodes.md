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

1. With the pointer over the graph, press **Tab** or click **+**. Type a name or its initials and, if you like, the
   amount: `re 70` inserts **River erosion** at 70. **Enter** inserts it at the pointer, connected to the selected node.

![Insert node by name](/images/ui/quick-insert.webp)

2. An input that still needs a source is marked on the node. **Connect for me** links the free inputs to the nearest
   node of the right type.
3. The **final output** is the node with the flag; it is what the export writes. The selected node only drives the
   views. Right-click a node and choose **Use as final output** to move the flag.
4. **Export too** adds the maps of other nodes to the ZIP, in the `layers` folder.

## Compare erosion on one ridge {#first}

1. Open a new project. Set seed to 42, peak to 1600, roughness to 60 and resolution to 513.
2. Click **Ridges** and orbit to inspect the outline. Select **Thermal** and raise erosion from 4 to 20. Steep peaks shed material onto nearby slopes.
3. Switch between nodes to compare. The first output retains the original. Return to Thermal and restore 4.

## Mix terraces and ridges {#mix}

1. With **Thermal** selected, find **Terraces** in the library and click to insert. Use 8 to divide the height range into ten intervals.
2. Add **Mix**. Drag the Terraces output to **A** and Ridges to **B**. You can also pick sources in Properties.
3. Try B weights of 0, 50 and 100. Look for steps, average heights and the original ridges. One output can feed several inputs. The editor rejects cycles and incompatible types.
4. Drag nodes to organize them. Right-click to duplicate or disconnect. Double-click a height link to insert a thermal filter. Ctrl+Z undoes an edit.

## Texture only the summits {#branches}

1. Select Ridges, add **Altitude mask** and set its threshold to 65. Inspect the white areas in 2D.
2. Add **Texture** and load a PNG or JPEG in Properties. Use **Mask file** to bring your own mask.
3. Add **Surface**. Connect Ridges to A, Texture to B and Altitude mask to Mask. At full strength the image appears in white areas. **Invert mask** swaps summits for valleys.
4. For real terrain, import a map region and send it to the graph. This replaces the graph with elevation, imagery and a surface. Save first to keep both versions. Retain the geographic ZIP with credits and vectors.

## Choose quality and export {#help}

- **Resolution** controls terrain computation. **On-screen quality**, in **Display** on the view, controls the displayed mesh from 65 to 4097 samples per side, capped by resolution. Start at 129 and switch to 513 to inspect roads. Try lighting, shadows and wireframe.
- Graphs hold 64 nodes and up to 8193 samples per side ([large terrains](large-terrains.md#large-terrains)). The initial draft can change when computation finishes.
- Ctrl+S saves your project. Check that the flag is on the output you want and use Ctrl+E to export a ZIP. Height outputs include terrain and materials. Masks and textures export the corresponding raster. Draft builds use 257. Height region crops retain the original density.

## Reuse an expression {#variables}

Under **Variables and resolution**, enter base = roughness / 2. Set **Amount formula** to base + 5. At roughness 60 this gives 35. Clear the expression to restore the slider. Use one definition per line, decimal points and the operators +, -, * and /. The names seed, relief and roughness are reserved.

Choose 129 × 129 on the erosion node and 513 × 513 on the terrain. The filter receives a smaller grid and bilinear interpolation returns the output to the project grid. Recheck at final resolution because detail and transport scale change.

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
