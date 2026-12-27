# Rock layers

Shows the layers of the rock as steps on the slopes or as long tilted beds.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Rock layers` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Choose **Kind**, then raise **Strength**.
4. **What you see:** hard layers that stick out and soft ones that are worn back.

## How to use

![Rock layers: before on the left, after on the right](/images/nodes/bedsYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 60 | 0–100 | How much the layers cut into the terrain. |
| **Kind** | Steps (new node: Tilted sheets) | Steps, Tilted sheets | **Steps** follows the altitude on the slopes. **Tilted sheets** crosses the whole terrain, flat ground too. |
| **Relief strength** | 0 | 0–100 | Goes past the natural size: at 100 the layers reshape the terrain. |
| **Thickness** | 25 | 0–100 | Thickness of each layer. |
| **Hardness contrast** | 55 | 0–100 | Difference between hard and soft layers. |
| **Bed tilt** | 12 | 0–60° | Angle of the layers. 0 is level. |
| **Bed direction** | 60 (new node: 20) | 0–360° | Compass direction of the tilt. |
| **Folds** | 30 | 0–100 | Bends the layers, so they are not straight. |
| **Variant** | 0 | 0–999 | Another result with the same settings. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Canyons and gorges](../tutorials/canyon.md)
- [Rock](../terrain/rock.md)
- [All nodes](index.md)
