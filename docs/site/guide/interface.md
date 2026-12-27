# Interface tour

The window has a menu bar at the top, panels in the middle and a status bar at the bottom. Two buttons beside the
menus switch between the two areas of the app: **Terrain**, where you build the graph, and **Real map**, where you
choose a place in the world.

![The YmirLand window: 3D and 2D views above the nodes, library on the left, properties on the right](/images/ui/main.webp)

## TL;DR

1. Use **Terrain** to build with nodes and **Real map** to import a place.
2. Click a node: the views and **Properties** follow it.
3. Press `Tab` over the graph to add a node, and `Ctrl+K` to find any command.
4. Lost a panel? Use **View → Panels**.

## Welcome window {#welcome}

The app starts on a window with your recent projects, a new project, a place on the map, and the terrain templates.
Each saved project shows a picture of its terrain in 3D, with the map seen from above in the corner.

![The welcome window](/images/ui/welcome.webp)

Untick **Show the welcome window at start** to go straight to the last project. **File → Welcome** opens it again.

## Panels {#panels}

| Panel | What it shows |
| --- | --- |
| **Explorer** | **Library** (templates and nodes), **Notes** (the items of the project) and **History** (saved versions and builds) |
| **3D view**, **2D view** | the terrain; the list at the top says which node the view shows |
| **Nodes** | the graph |
| **Properties** | three tabs: **Node** (the selected node), **Terrain** (size, seed, resolution) and **Output** (what the export writes) |
| **Log** | what the app did (opened, saved, exported) and every warning and error |

Drag a panel by its tab to move it, drag the border between panels to resize them, double-click a tab to maximise it.
Closed panels come back from **View → Panels**.

**View → Layout** has ready arrangements and saves, imports and exports yours. **Graph first** gives the whole middle
to the nodes and leaves a small 3D view over them, which you can move, resize or hide.

![The Graph first layout](/images/ui/layout-graph.webp)

## Views {#views}

- A view follows the selected node. Choose another entry in the list at its top to keep it on one node or on the
  **final output** while you edit elsewhere.
- **3D** and **2D** switch the same view. The buttons at the bottom turn the terrain, take pictures and download files.
- **Display** opens the look of the views: style (realistic, clay, data or mesh), colours, sun, atmosphere, contour
  lines, cameras and on-screen quality. It never changes the terrain or the export.

![The Display card](/images/ui/display.webp)

### See more of the terrain {#closeup}

- **On-screen quality** goes up to 4097 × 4097 points. Far parts then use fewer triangles and near ones keep every point,
  so turning the view stays smooth. Overhangs from a displacement stop at 1025.
- **Light between slopes** lets a lit wall brighten the shade in front of it, with its own colour. 0 turns it off.
- **Fog in the valleys** fills the low ground. **Fog height** says how far up it reaches, and **Sun rays in the fog**
  shows the shadows of the mountains inside it.
- The footprints button walks on the terrain: `W` `A` `S` `D` or the arrows move, dragging looks around, `Shift` runs and
  `Esc` returns to the earlier camera. **Eye height**, in **Display**, is in metres.

## Real map {#map}

Search for an address, or drag the box on the map and its corners. The panel at the side shows the sources that cover
the place, the size of the relief and of the photo, and the progress of the download, which you can cancel. When the
area is ready, use it as a new project, add it to the graph or replace the graph.

![The Real map area](/images/ui/real-map.webp)

By keyboard: focus the box, move it with the arrows and resize it with `+` and `−`. [Map sources](../maps/sources.md) explains each source.

## Menus and the command palette {#menus}

Every command is in a menu, has a shortcut when it is common, and can be found by name in the command palette
(`Ctrl+K`).

![The File menu](/images/ui/menu-file.webp)

![The command palette](/images/ui/palette.webp)

| Shortcut | Command |
| --- | --- |
| `Ctrl+Shift+N` | **File → New project** |
| `Ctrl+O` | **File → Open project** |
| `Ctrl+S` | **File → Save** |
| `Ctrl+E` | **File → Export** |
| `Ctrl+,` | **File → Preferences** |
| `Ctrl+Z`, `Ctrl+Y` | **Edit → Undo**, **Edit → Redo** |
| `Ctrl+N`, `F2`, `Ctrl+D`, `Del` | **New item**, **Rename**, **Duplicate**, **Delete** |
| `Tab` over the graph | **Insert node** by name |
| `F1` | **Help → Keyboard shortcuts** (the full list) |

## Preferences {#prefs}

**File → Preferences** (`Ctrl+,`) has one tab per subject:

| Tab | What you set there |
| --- | --- |
| **General** | language, theme, the welcome window and how the editor behaves |
| **App folder** | where projects, examples and settings are kept ([The app folder](app-folder.md)) |
| **Forge apps** | the other Forge apps this one can use ([Other Forge apps](../apps/index.md)) |
| **Panels** | the panels and the layout |

![Preferences, General tab](/images/ui/prefs-general.webp)

## Notices {#notices}

Short notices appear at the bottom right: blue for information, green for success, amber for a warning and red for
an error. Errors stay longer and keep the detail; hover a notice to keep it open, or close it with its **×**.

![Notices: information, success, warning and error](/images/ui/toasts.webp)

## Help {#help}

**Help → About** shows the version, the app folder and who made the app. **Help → Leave your feedback** sends a
message to the authors. Real maps also contact external services on request.

![The About dialog](/images/ui/about.webp)

![The feedback form](/images/ui/feedback.webp)

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| A panel is gone | it was closed | **View → Panels**, or **View → Layout → Reset to the default layout** |
| A notice went away before you read it | notices close by themselves | read the last lines of the **Log** panel |
| The view does not follow the selected node | the view is pinned | choose the selected node in the list at the top of the view |

## Related

- [How nodes work](../terrain/nodes.md)
- [Display and light](../view/display.md)
- [Your first real map](first-map.md)
