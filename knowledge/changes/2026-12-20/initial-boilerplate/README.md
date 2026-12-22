---
type: Change
title: Initial boilerplate for SIMSDEV Forge apps
description: Python local server and React shell mapped from AskrGarden, with a demo document and panels that exercise menus, context menus, tabs and dialogs.
tags: [boilerplate, ui, server]
date: 2026-12-20
status: done
---

# Initial boilerplate

## Why

The owner wants every app of the SIMSDEV Forge to share AskrGarden's look and behaviour (menus, buttons, tabs, About,
Feedback) without copying it by hand each time.

## What

- `ymirland/`: the generic part of AskrGarden's server (settings, user folder, presence, layouts, reveal, feedback
  relay, static page, local-only checks), the CLI and the desktop entry points.
- `web/`: the same packages as AskrGarden (minus `gltf-validator`), the shell (`ui.tsx`, `components/Dock.tsx`,
  `Shell.tsx`, `Dialogs.tsx`, `FeedbackDialog.tsx`, `layout.ts`, `prefs.ts`, `i18n.ts`, `styles.css`) and a demo
  document (`items.ts`) with Explorer, Editor, Properties and Log panels. Help ▸ Test the UI runs toasts, confirm,
  prompt, busy state and log levels.
- `scripts/rename_app.py` to turn the boilerplate into a new app.
- `knowledge/`: rules, product docs (`ui-shell.md` is the map of the shell), roadmap.
- CI: `.github/workflows/checks.yml`.

## Checks

`pytest` 31 passed; `npm test` 18 passed; `npm run build` OK; the page checked by hand with Playwright (default
layout, item context menu, Duplicate + unsaved mark, Help menu, About; no console errors or warnings).
