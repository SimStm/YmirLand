# Rock slabs

Breaks the slopes into rock slabs that come out of the ground.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Rock slabs` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Raise **Number of blocks** and **Block size**. Raise **Cover the terrain** for ledges everywhere.
4. **What you see:** tilted blocks on the steep ground.

## How to use

![Rock slabs: before on the left, after on the right](/images/nodes/slabsYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Strength** | 60 | 0–100 | Height of the slabs. |
| **Block size** | 40 | 0–100 | Size of each slab. |
| **Number of blocks** | 45 | 0–100 | How many places have slabs. |
| **Cover the terrain** | 0 | 0–100 | Breaks the whole terrain into ledges, not only the steep places. |
| **Bed direction** | 60 | 0–360° | Compass direction the slabs lean to. |
| **Variant** | 0 | 0–999 | Another result with the same settings. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [Rock](../terrain/rock.md)
- [All nodes](index.md)
