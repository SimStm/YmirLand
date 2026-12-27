# Cells

Divides the ground into cells: peaks, cracks or plates.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Cells` and press **Enter**.
2. Choose **Shape**, then set **Cells per side**.
3. **What you see:** one peak, one crack or one flat step for each cell.

## How to use

![Cells](/images/nodes/cellsYL.webp)

It has no terrain input, so it can be the first node of the graph. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Height** | 60 | 0–100 | Height of the cells, as a share of **Peak elevation**. |
| **Cells per side** | 8 | 2–64 | Number of cells along one side. |
| **Shape** | Peaks | Peaks, Cracks, Plates | A peak in each cell, cracks between cells, or one flat height per cell. |
| **Irregularity** | 100 | 0–100 | 0 is a regular grid and 100 is irregular. |
| **Variant** | 0 | 0–999 | Another result with the same settings. |

**Variables and resolution** is the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Erosion, rivers, snow and ice](../terrain/erosion.md)
- [All nodes](index.md)
