# Editor redesign, welcome window and real map area

The editor had one panel with everything in it. It is now an app with two areas and the parts of the terrain work apart.

- **Areas**: Terrain and Real map, switched beside the menus. Nothing was removed; each setting moved to one place.
- **Panels**: 3D view, 2D view, Nodes, Explorer (Library, Notes, History), Properties (Node, Terrain, Output), Log. New
  layout **Graph first** with a floating 3D view. Old saved layouts are replaced once by the new default (`LAYOUT_REV`).
- **Selection and final output are apart.** The view follows the selection or is pinned to a node or the final output.
  `graph.output` keeps its meaning (what the export writes), so old files give the same result.
- **Display card**: style, palette, masks on the relief, sun, atmosphere, contour lines, solid block, cameras, quality,
  distance-based detail. Preferences of this computer; never in the project or the export.
- **Graph**: time of each node, error on the node, final and pinned marks, minimap, insert by name or initials with the
  amount (`Tab`), **Connect for me**, marks to export other nodes in `layers/`.
- **Real map**: address search, a box to drag and resize (mouse and keyboard), automatic zoom, sources that cover the
  place, sizes before downloading, progress and cancel, and three ways to use the area.
- **Welcome window**: recents with pictures, new, open, map, recover, templates. Can be turned off; File → Welcome.
- Templates moved to `web/src/templates.json`; new ones: canyon, volcano. `scripts/make_template_pictures.py` draws
  their pictures with the core.

Design: concepts common to node-based terrain tools; names, icons, palettes and layout are our own
(`knowledge/rules/originality.md`). Nothing from another app is in the repository.

## Checks

- `scripts/ui_smoke.mjs`: 33 checks with no page error, among them pinned views, quick insert, floating view, map area.
- Looked at: dark and light, Portuguese and English, 1440x900 and 1024x680.
- Known: at 1024 px the node list of a narrow 2D view nearly touches the 3D/2D switch.
