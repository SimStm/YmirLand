---
type: Concept
title: UI shell (the shared look and feel of Forge apps)
description: The structure, components and behaviour every SIMSDEV Forge app shares, mapped from AskrGarden's editor.
tags: [product, ui, shell, menus, dock, dialogs, feedback, about]
---

# UI shell

Every Forge app looks and behaves like a small desktop program running in its own window: a title bar with menus, a
dock of tabbed panels, a status bar, and the same dialogs (Preferences, Keyboard shortcuts, Leave your feedback,
About). This boilerplate is the reference implementation. It was mapped from the AskrGarden editor
(`TreeGenerator/web/src`, v1.5.0, 2026-12-20): same packages, same CSS tokens, same components; the tree-specific
parts (node graph, 3D preview, export) were left out.

## Map: AskrGarden → boilerplate

| AskrGarden (`web/src`) | Boilerplate (`web/src`) | Change |
| --- | --- | --- |
| `ui.tsx` | `ui.tsx` | copied (Tip, IconBtn, Spinner, Info, Toggle, Segmented, Modal, confirmBox, promptBox) + `Tabs`, richer `toast` (kinds, title, detail, action) |
| — | `components/ProjectsDialog.tsx` | new: Open project (projects + samples) |
| `components/Dock.tsx` | `components/Dock.tsx` | copied |
| `layout.ts` | `layout.ts` | panels `explorer`, `inspector`, `log`, `editor:<n>`; file format `forge-layout` (`panels` instead of `viewports`) |
| `components/Shell.tsx` | `components/Shell.tsx` | + `ContextArea` (right-click menus from the same `Command`s), `danger` commands, generic `StatusBar` |
| `components/Dialogs.tsx` | `components/Dialogs.tsx` | Prefs (tabs: general, app folder, Forge apps, panels), Shortcuts (mouse list as a prop), About (from `brand.ts`) |
| `components/FeedbackDialog.tsx` | `components/FeedbackDialog.tsx` | copied; contact key `<slug>.feedback.contact` |
| `prefs.ts` | `prefs.ts` | same mechanism; `editors` instead of `viewports` |
| `i18n.ts` | `i18n.ts` | chrome strings only; `{app}` placeholder |
| `styles.css` | `styles.css` | tokens, base, shell, dock, menus, dialogs, fields; tree-specific blocks removed |
| `App.tsx` | `App.tsx` | same skeleton (look, presence, commands, menus, keys, dock, dialogs) around a demo document |
| `components/Graph.tsx`, `Viewport*.tsx`, `Gallery.tsx`… | `panels/Explorer.tsx`, `Editor.tsx`, `Inspector.tsx`, `Log.tsx` | demo panels showing the patterns |
| `treegen/server.py` (generic part) | `ymirland/server.py` | settings, presence, layouts, reveal, feedback, local-only, static SPA |
| `treegen/feedback.py`, `desktop.py` | `ymirland/feedback.py`, `desktop.py` | origin = slug |

## Window

```
┌ title bar ─────────────────────────────────────────────────────────────────────────────────────────────┐
│ [icon] Name  File Edit View Help │ undo redo open save │  document name · saved/unsaved •  │ 🔍 Ctrl+K ☀ EN [Main action] │
├ dock ──────────────────────────────────────────────────────────────────────────────────────────────────┤
│ [Explorer]          │ [Editor]                                   │ [Properties]                        │
│                     │                                            │                                     │
│                     ├────────────────────────────────────────────┤                                     │
│                     │ [Log]                                      │                                     │
├ status bar ────────────────────────────────────────────────────────────────────────────────────────────┤
│ ✓ Ready  ⓧ0 ⚠0  4 items · 1 selected                                        app folder   Name 0.1.0     │
└────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

- **Title bar** (`.titlebar`, 48 px): brand (icon + name), menu bar, quick icon buttons, the document block (name
  edited in place, saved / unsaved mark), the command-palette button, theme and language toggles, and **one primary
  button** for the app's main action (AskrGarden: Export). A thin progress bar runs under it while `busyText` is set.
  On narrow windows only the document block shrinks; media queries then drop labels step by step (each kept as a
  tooltip): palette shortcut ≤1500 px, palette text ≤1360, path ≤1240, app name ≤1000, primary-button text and
  open/save ≤880, undo/redo ≤720.
- **Dock**: every block is a panel in a tree of splits and tab groups (next section).
- **Status bar** (`.statusbar`, 24 px): state with a spinner while working, error / warning counters (a click opens
  the Log), app-specific text in the middle, the app folder and `Name version` on the right.

## Commands, menus, context menus, palette, keys

One `Command` object (`id, label, group, shortcut?, icon?, run, disabled?, checked?, menuOnly?, danger?`) feeds:

- the **menu bar** (`MenuBar`, Radix Menubar): `Menu = {id, label, items: MenuEntry[]}`; `MenuEntry` is a command,
  `"sep"` or a submenu `{label, items}`. A checked command shows ✓; a disabled one is dimmed.
- **context menus** (`ContextArea`, Radix ContextMenu): wraps one element; `entries` can be a function read when the
  menu opens, `onOpen` runs first (select what was clicked). Nested areas work: the innermost one wins (an item's menu
  inside the explorer's empty-area menu). `data-context=<name>` names the menu for tests.
- the **command palette** (`CommandPalette`, cmdk, Ctrl+K): every command except `menuOnly` and disabled ones,
  grouped by `group`, searchable by group, label and id.
- the **Keyboard shortcuts dialog** (F1): every command with a `shortcut`, by group, plus the mouse gestures.
- the **keyboard handler** in `App.tsx`: Ctrl+K and Ctrl+S always; while a dialog is open nothing else; while typing
  in a field only the Ctrl shortcuts that do not edit text.

Menu order in every app: **File** (new, open, save, export…, preferences), **Edit** (undo, redo, then the app's
edits), **View** (Panels ▸, new instance panel, Layout ▸, reset layout, view toggles, theme, language), **Help**
(command palette, keyboard shortcuts, Test the UI ▸, Leave your feedback…, About). Labels that open a dialog end with
"…". Destructive commands are `danger` and confirm first (`confirmBox({danger: true})`) unless the user turned the
confirmation off.

Standard keys: Ctrl+K palette, Ctrl+S save, Ctrl+O open, Ctrl+E export, Ctrl+, preferences, F1 shortcuts, Ctrl+Z /
Ctrl+Y (Ctrl+Shift+Z) undo / redo, Ctrl+N new, Ctrl+D duplicate, Ctrl+A select all, F2 rename, Del delete, Esc clear
the selection, + / - zoom, G grid.

## Dock: tabs, splits and layouts

`layout.ts` (pure, unit-tested) + `components/Dock.tsx`. The global dnd-kit `DndContext` lives in `App.tsx`, so tab
drags and other drags (explorer rows) share it; `onDragEnd` routes by `data.type`.

- **Tabs**: click activates, double-click maximises (again restores), middle-click closes, × closes, drag reorders or
  moves. A closed panel comes back from View ▸ Panels (`addPanel` puts it next to a sensible neighbour). The last
  panel cannot be closed.
- **Docking** (drag a tab): over a tab or a tab bar = join that group. Over a panel body the drop comes from the
  pointer (`dropTargetAt`): a band along the dock's edges (8 %, 36–72 px) = a new full-height column / full-width row
  at the root (25 % / 30 %); the outer 28 % of a group = split it on that side (50 / 50); the middle = join as a tab.
  A translucent block (`.dock-drop`) shows the area the panel will take.
- **Resizing**: dragging a gutter moves the block before it; the space comes from the **last** block, cascading back
  when it hits its minimum (8 %). Arrow keys on a focused gutter move 2 %; double-click equalises the two neighbours.
- **Instance panels**: `editor:<n>`, up to 6, each with its own settings in `prefs.editors[id]`; a new one copies the
  last one's settings.
- **Presets** (View ▸ Layout): Default, Editor focus, Side by side, Four editors. **Saved layouts**: Save layout as…,
  Import layout… (a `.json` from the computer, validated), Export layout (download), rename and delete; stored as
  `<app folder>/config/layouts/<name>.json` through the server:
  `{"format": "forge-layout", "version": 1, "name", "layout": <tree>, "panels": {"editor:1": {...}}}`. A bad file is
  refused with a message (format, newer version, unknown or repeated panels).
- The layout in use is in the preferences; a broken stored layout falls back to Default.

## Panels (patterns to reuse)

- **Explorer** (`panels/Explorer.tsx`): search box + "+" button in a `.panel-bar`, a `Segmented` sort, a list with
  click / Ctrl+click / Shift+click selection, drag to reorder (dnd-kit sortable, only in manual order with nothing
  filtered), double-click to rename, a context menu per row and one for the empty area, an empty state with a call to
  action.
- **Editor** (`panels/Editor.tsx`): the work area with a floating HUD toolbar of icon-only buttons (labels are
  tooltips; toggles use `active`), a HUD card at the bottom, a canvas context menu and per-tile context menus.
- **Properties** (`panels/Inspector.tsx`): header with the selection's name and actions; collapsible groups (state in
  `prefs.inspector.closed`); each field a `.param` row with an ⓘ `Info` card (or the help inline, a preference);
  values validated with Zod before they are applied (`.field-error` under the field); text fields commit on Enter /
  blur and Esc reverts; one undo step per field burst (`edit(fn, mergeKey)`, 800 ms). Several selected: a summary and
  bulk actions. Nothing selected: an empty state with tips.
- **Log** (`panels/Log.tsx`): newest first, level filter, clear; errors and warnings drive the status-bar counters; a
  line about an item selects it. (AskrGarden's "Problems" panel is the same idea for validation issues.)

## Feedback elements

- `toast(text, kind, {title?, detail?, action?, duration?})` (`ui.tsx`), kinds `info` (blue), `ok` (green, the
  `--ok` token), `warn` (amber), `error` (red): cards at the bottom right with an icon, a title, the text, an optional
  detail line and action button, a close button and a timer bar; 5 / 5 / 7 / 10 s, paused while hovered, at most 4.
  Returns an id for `dismissToast(id)`. Errors always carry the server's message as `detail`.
- `confirmBox` / `promptBox`: promise-based modals that replace `window.confirm` / `window.prompt`.
- `busyText`: the title-bar progress bar + the status-bar spinner text for a long job.
- Empty states (`.empty-state`): an icon, one sentence and, where useful, the button that fills it.
- Help ▸ Test the UI runs each of them, to check the look of a new app quickly.

## Dialogs

- **Preferences** (Ctrl+,): one tab per subject along the top (`Tabs` in `ui.tsx`, Radix Tabs): **General**
  (language, theme dark / light / system, accent, density, app toggles), **App folder** (show, change with an optional
  copy, use the default, open; disabled with a reason when the run uses `--home`), **Forge apps** (the other apps
  found, how and where; link a folder, unlink, check versions), **Panels** (per-panel sections and the layout). An app
  adds its own tabs; keep General first. "Reset everything" in the footer; "Saved in this browser."
- **Open project** (Ctrl+O, `components/ProjectsDialog.tsx`): the projects of the app folder, then the samples with
  "Use as a new project" (asks a name, calls `new_project`). File ▸ New project (Ctrl+Shift+N) starts an unsaved
  document; the first Save asks a name (`save_project` with `save_as`). The last project reopens at start.
- **Keyboard shortcuts** (F1): generated from the commands (see above).
- **Leave your feedback** (Help): `knowledge/product/feedback.md`.
- **About**: app logo, name, slogan, what it is, the privacy line ("runs offline; only feedback leaves"), the app's
  site, "Created by" with the creator's links and the Sims.dev logos (white PNGs, inverted on the light theme), the
  version and the app folder. Everything app-specific comes from `web/src/brand.ts`.

## Look

- No CSS framework: `styles.css` variables. `html[data-theme]` (dark default, light), `html[data-accent]`,
  `html[data-density]` set by `App.tsx` from the preferences (system theme follows `prefers-color-scheme` live).
- Tokens: `--bg --panel --panel2 --panel3 --line --line2 --text --muted --faint --field --accent --accent-strong
  --accent-soft --on-accent --error --warn --info --shadow --overlay --hud --radius --row --pad`, and `--c-*` for
  item / category colours. Font: Segoe UI / system-ui, 13 px (12 px compact).
- Buttons: default, `.primary` (one per area), `.danger`, `.ghost`, `.icon-btn` (26 px, `.small` 20 px, `.active`).
- Icons: lucide-react, 13–15 px in chrome. Menus, popovers, palette and tooltips share one surface style.
- `data-*` hooks on everything a test drives (`data-cmd`, `data-menu`, `data-tb`, `data-dialog`, `data-tab`,
  `data-group`, `data-panel`, `data-context`, `data-item`…); `window.__app` exposes the state and `run(commandId)`.

## Language

Portuguese (pt-BR) by default, English as the switch (title bar PT/EN, View menu, Preferences). Every visible string
of the chrome lives in `web/src/i18n.ts`; data-driven text (help that comes from a catalog) comes from the server in
both languages, as AskrGarden's node help does.
