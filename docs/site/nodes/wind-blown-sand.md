# Wind-blown sand

Lets the wind carry sand and build dunes.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Wind-blown sand` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Set **Wind from** and raise **Amount of sand**.
4. **What you see:** dunes with a long side to the wind, and sand behind the hills.

## How to use

![Wind-blown sand: before on the left, after on the right](/images/nodes/windSandYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Amount of sand** | 45 | 0–100 | From single dunes on bare ground to a sea of sand. |
| **Steps** | 12 | 1–48 | How long the simulation runs. More steps take longer. |
| **Wind from** | 270 | 0–360° | Direction the wind comes from: 270 is a west wind. |
| **Dune size** | 35 | 0–100 | Distance between crests. |
| **Turning wind** | 0 | 0–100 | Makes the wind blow from two sides in turn, which breaks the long crests. |
| **Variant** | 0 | 0–999 | Another result with the same settings. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Maps of this simulation

Click a map in Properties to add it as a mask. It uses the same run, so nothing is computed twice.

- **Sand**
- **Calm air**
- **Dune crests**

## Related

- [Sand, wandering rivers and plants](../terrain/sand-rivers-plants.md#dunes-rivers-plants)
- [All nodes](index.md)
