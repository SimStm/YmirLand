---
type: Change
title: Features everywhere, MCP, app folder, projects, interop and bilingual docs
description: Version 0.1.0 makes every feature a CLI command, an MCP tool and a call other Forge apps can make, keeps every file in a movable app folder with JSON projects, finds other Forge apps installed or from source, and documents the app in English and Portuguese.
tags: [boilerplate, features, cli, mcp, interop, files, docs, ui]
date: 2026-12-20
status: done
---

# Features everywhere, MCP, app folder, projects, interop and bilingual docs

## Why

The owner set standard rules for every Forge app: an MCP server with one tool per feature (stdio or HTTP, with or
without authorization), the same features on the command line, data saved as JSON under the app's own extension in
project folders, one app folder per app (default `Documents/<App>`, movable), apps that use each other whether
installed or from source (AskrGarden could only use PBrokkR from its source folder), and documentation in English and
Portuguese with screenshots. Also: Preferences split into tabs, and bigger, clearer notices with a green success.

## What

- **Feature registry** (`ymirland/features.py`, `api.py`): one `@feature` declaration becomes the CLI command, the MCP
  tool, `POST /api/call/<name>`, an entry of `manifest` and of the generated reference. Demo features: app info, app
  folder, projects, items, assets, other Forge apps. Rule `features-everywhere.md`.
- **CLI** (`cli.py`): one command per feature plus `serve`, `mcp`, `manifest`, `call`; global `--home`; JSON output,
  always UTF-8 (Windows pipes defaulted to cp1252); errors as `{error, status}` with exit 1.
- **MCP** (`mcp_server.py`): stdio and Streamable HTTP, optional bearer token (`--token` / `YMIRLAND_MCP_TOKEN`,
  required off 127.0.0.1), modern (2026-07-28) and legacy protocol versions, sessions, Origin / Host checks, file
  access confined to the app folder plus `--allow`. `product/mcp.md`.
- **App folder** (`home.py`): `Documents/<App>` with `projects/`, `samples/`, `config/`; pointer `location.json`;
  `--home` / `YMIRLAND_HOME` for one run; move with optional copy. Replaces the old "user folder" and `--library` /
  `--root`. `product/app-folder.md`, rule `app-folder.md`.
- **Projects** (`project.py`, `samples/welcome/`): a folder with `<name>.ymirland` (JSON envelope with `format`,
  `version`, migration chain), `assets/`, `exports/`. `product/file-format.md`.
- **Interop** (`interop.py`): the Forge app contract (`manifest`, `call`), a registry every app writes in
  `%APPDATA%/SIMSDEV Forge/apps`, discovery (linked → registry → PATH → install folders → sibling checkouts), program
  folders and source folders both accepted, raw `argv` for apps without the contract. Verified against the installed
  AskrGarden 1.1.1 and PBrokkR 1.0.2 and a PBrokkR source checkout. `product/interop.md`, rule `interop.md`.
- **Page**: Open project dialog (projects + samples), New / Open / Save / Export on the features, last project
  reopened, Preferences in tabs (General, App folder, Forge apps, Panels), notices with kinds info / ok (green) /
  warn / error, title, detail, action, close and timer.
- **Docs** (`docs/site/`): Astro Starlight, English + pt-BR with the same structure (check-locales), 9 hand-written
  pages, CLI and MCP reference generated from the features (`scripts/docs_reference.py`), screenshots from the real
  app in both languages (`scripts/docs_screenshots.mjs`). `product/docs.md`, rule `documentation.md`.
- **Repository**: launchers renamed `ymirland.cmd` / `ymirland-cli.cmd` (+ `.sh`); `rename_app.py` renames files and
  folders and now also rewrites `.mjs` / `.js` and the lock files' own names; CI jobs `verify` (adds the reference
  check) and `documentation`; `CODEOWNERS`, PR template, `CONTRIBUTING.md`, `SECURITY.md`.
- **Fix**: the page and MCP servers close the connection after a refusal, so an unread body is not parsed as the next
  request.

## Checks

`pytest` 55 passed; `npm test` 18 passed; `npm run build` OK; `docs_reference.py --check` OK; docs `build:forge`
OK (23 pages, all internal links resolve); a full rename to `MeshForge` in a copy leaves no `ymirland` behind and
passes the same checks. Page checked in the browser: notices, Preferences tabs, Open dialog, sample → new project →
add item → save → export, reopen at start; no console errors.
