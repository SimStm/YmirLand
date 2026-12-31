# Troubleshooting

Start here when something does not look right. Each page of this documentation also has its own table.

## TL;DR

1. Read the last lines of the **Log** panel: every warning and error is there.
2. Find what you see in the tables below.
3. Press `Ctrl+Z` if it started after a change.
4. If nothing helps, use **Help → Leave your feedback** and say what you did.

## The app {#app}

| What you see | Why | Fix |
| --- | --- | --- |
| A panel is gone | it was closed | **View → Panels**, or **View → Layout → Reset to the default layout** |
| My project is not in the list | the app uses another app folder | **Preferences → App folder** |
| Work lost after a crash | the project was not saved | **Recover draft** in the welcome window |
| Two windows, one lost change | the last save wins | keep one window per project |

## The terrain {#terrain}

| What you see | Why | Fix |
| --- | --- | --- |
| The view does not follow my node | the view is pinned | choose the selected node in the list at the top of the view |
| The terrain is flat or spiky | **Peak elevation** does not match **Width** | for mountains, try a peak of 20 to 45% of the width |
| No colour | the view or the export uses a height node | select **Surface** and use it as the final output |
| The app asks to reduce the resolution | not enough memory | a smaller size, or fewer nodes with textures |

## Maps {#maps}

| What you see | Why | Fix |
| --- | --- | --- |
| **does not cover this area** | the source is national | [choose another source](../maps/sources.md) |
| Terrain without streets | the street service is busy | [use a fallback](../maps/buildings.md) |
| "Reduce the area" | streets and buildings go up to 0.1° per side | choose a smaller **Side (m)** |

## Unity {#unity}

| What you see | Why | Fix |
| --- | --- | --- |
| **Tools → YmirLand** is missing | the package is not installed | [install it from disk](../export/unity-terrain.md) |
| `city.json` is refused | it comes from another import | export it again with the terrain, without a crop |
| No trees | no tree model was given | drag a tree prefab into the list, with the type **Any** |

## Related

- [Limitations](../limitations.md)
- [Interface tour](../guide/interface.md)
