---
type: Concept
title: Architecture
description: How a Forge app is put together - Python core and local server, React page, launchers, tests.
tags: [product, architecture]
---

# Architecture

```
ymirland/            Python package (standard library only at runtime)
  __init__.py        __version__, APP_NAME, APP_SLUG, APP_SLOGAN, PROJECT_EXT, PROJECT_FORMAT
  features.py        the feature registry: @feature → CLI command, MCP tool, /api/call, manifest, docs  (rules/features-everywhere.md)
  api.py             the app's features (app folder, projects, items, other Forge apps)
  home.py            the app folder: Documents/<App>, pointer, settings, samples                       (app-folder.md)
  project.py         project folders and the JSON document: validate, migrate, load/save            (file-format.md)
  interop.py         the Forge app contract, registry, discovery, calls to other apps                (interop.md)
  mcp_server.py      MCP over stdio and Streamable HTTP, optional bearer token                       (mcp.md)
  server.py          local HTTP server for the page: settings, /api/call, layouts, presence           (server.md)
  feedback.py        relay of Help > Leave your feedback                                              (feedback.md)
  cli.py             command line: serve, mcp, manifest, call + one command per feature
  desktop.py         entry points: the editor window and the CLI under their program names
samples/             examples copied into <app folder>/samples on first run
web/                 Vite + React 19 + TypeScript page, built to web/dist and served by server.py
  src/main.tsx       providers (Radix tooltips), App, the confirm/prompt host and the toaster
  src/App.tsx        the shell: look, presence, project + undo, commands, menus, keys, dock, dialogs
  src/brand.ts       the app's name, slogan, about text, links, icons
  src/i18n.ts        every chrome string, pt-BR and en
  src/prefs.ts       interface preferences (localStorage, Zod)
  src/layout.ts      dock layout tree: pure functions, presets, layout files
  src/items.ts       the demo document model (pure edits)
  src/api.ts         the only place that calls the server (feature() → /api/call/<name>)
  src/ui.tsx         small shared components (Tabs, toasts, modals…)
  src/components/    Shell (menus, context menus, palette, status bar), Dock, Dialogs, ProjectsDialog, FeedbackDialog
  src/panels/        demo panels: Explorer, Editor, Inspector, Log
  tests/             node --test unit tests (TypeScript by type stripping)
docs/site/           bilingual Astro Starlight documentation                                          (docs.md)
tests/               pytest
scripts/rename_app.py      turns the boilerplate into a new app
scripts/docs_reference.py  generates the CLI and MCP reference pages from the features
scripts/docs_pictures.mjs     takes the documentation pictures from the real app
scripts/docs_screenshots.mjs  visual checks of the app, one mode per run
scripts/tutorials/            records, edits and subtitles the tutorial videos
ymirland.cmd / .sh, ymirland-cli.cmd / .sh   launchers from a checkout
```

## Packages (web)

The same set as AskrGarden, so every app can use the same building blocks: `react`, `react-dom`, `radix-ui`
(menus, context menus, dialogs, popovers, tooltips, switch), `cmdk` (palette), `lucide-react` (icons), `@dnd-kit/*`
(every drag and drop: tabs, lists), `zod` (preferences, fields, files). Also installed for apps that need them, not
used by the shell: `@xyflow/react` (node graphs), `elkjs` (automatic graph layout), `three` (3D views). Dev: `vite`,
`@vitejs/plugin-react`, `typescript`, `@types/*`. AskrGarden's `gltf-validator` (glTF tests only) was left out.

## Flow

The page keeps interface state (preferences, layout, selection, undo stack) and calls the server for anything that
touches files, settings or heavy work, through the same features the CLI and the MCP server run
(`knowledge/rules/features-everywhere.md`, `knowledge/rules/one-pipeline.md`):

```
page ── POST /api/call/<f> ──┐
CLI  ── ymirland-cli <f> ────┼──> features.run(f, args, Context) ──> core (home, project, interop…) ──> files / JSON
MCP  ── tools/call <f> ──────┤
apps ── ymirland-cli call <f>┘
```

## Tests

- `python -m pytest -q`: features (every one is a command and a tool, lifecycle, refusals), MCP (both protocol eras,
  stdio, HTTP with and without a token), interop (discovery, program and source folders, calls through the contract),
  server routes, local-only checks, app folder, layouts, presence, feedback relay (fake API), CLI.
- `cd web; npm test`: dock layout rules (resize, drop targets, edge docking, presets, layout files) and the demo
  document rules.
- `cd web; npm run build`: type check + bundle.
- `python scripts/docs_reference.py --check`: the generated reference pages match the features.
- `cd docs/site; npm run build:forge`: documentation (both languages, same structure).
- CI: `.github/workflows/checks.yml` runs them on push and pull requests (jobs `verify` and `documentation`).
- A browser smoke test of the shell, `scripts/ui_smoke.mjs`, runs inside pytest (`tests/test_ui_smoke.py`; skip with `YMIRLAND_SKIP_UI_SMOKE=1`): `knowledge/roadmap/in-validation/ui-smoke-test`.
