# Fractures

Opens cracks in the rock and can shift the blocks between them.

## TL;DR

1. Put the pointer over the graph, press `Tab`, type `Fractures` and press **Enter**.
2. Connect the terrain to change to **A**.
3. Set **Cells per side** for the number of cracks, then raise **Shifted blocks**.
4. **What you see:** a net of cracks, with some blocks lower or tilted.

## How to use

![Fractures: before on the left, after on the right](/images/nodes/jointsYL.webp)

Before on the left and after on the right. It gives a **height**. Connect it to another height node, or to **A** of **Surface**.

| Input | What to connect |
| --- | --- |
| **A** (height) | The terrain to change. |
| **Mask** | Optional: where it acts. White is the full effect and black is none. |

## Settings

| Setting | Default | Range | What it does |
| --- | --- | --- | --- |
| **Depth** | 45 | 0–100 | Depth of the cracks. |
| **Cells per side** | 9 | 2–60 | Number of large blocks along one side. |
| **Crack width** | 25 | 0–100 | Width of the cracks. |
| **Shifted blocks** | 0 (new node: 35) | 0–100 | How much each block sinks and tilts on its own. |
| **Folds** | 45 | 0–100 | Bends the cracks, so they are not straight. |
| **Variant** | 0 | 0–999 | Another result with the same settings. |

**Variables and resolution** and **Bypass effect** are the same in every node: see [How nodes work](../terrain/nodes.md#variables).

## Related

- [Rock](../terrain/rock.md)
- [All nodes](index.md)
