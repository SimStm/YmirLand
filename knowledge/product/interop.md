---
type: Concept
title: Forge apps working together
description: The Forge app contract (manifest, call), the registry every app writes, how an app finds the others (installed program or source folder) and how it calls them.
tags: [product, interop, cli]
---

# Forge apps working together

Code: `ymirland/interop.py`. Rule: `knowledge/rules/interop.md`. User page: `docs/site/apps/index.md`.

## The contract

Every Forge app's CLI answers, with JSON on stdout (UTF-8) and exit code 0, or `{"error", "status"}` and exit 1:

| Command | Answer |
| --- | --- |
| `<cli> manifest` | `{format: "forge-app-manifest", version: 1, slug, name, app_version, kind, root, features: [{name, command, group, title{en,pt}, summary{en,pt}, input_schema, read_only}]}` |
| `<cli> call <feature> --args JSON` | the feature's result (`--args @file.json` reads a file) |
| `<cli> --version` | `<Name> <version>` (also used to probe apps without the contract) |

Both come from the feature registry, so a new feature is callable by other apps with no extra work.

## Registry

Each CLI run, window start and MCP start calls `register_self(home)`, which writes (only when something changed)
`<registry>/<slug>.json`:

```json
{"format": "forge-app-registration", "version": 1, "slug": "ymirland", "name": "YmirLand", "app_version": "0.1.0",
 "kind": "installed", "root": ".../Programs/YmirLand", "cli": [".../ymirland-cli.exe"], "gui": [".../ymirland.exe"],
 "contract": true, "home": ".../Documents/YmirLand", "updated": "..."}
```

`<registry>` is `%APPDATA%/SIMSDEV Forge/apps`, `~/Library/Application Support/SIMSDEV Forge/apps` or
`$XDG_CONFIG_HOME/simsdev-forge/apps`; `FORGE_APPS_DIR` overrides it (tests). A source checkout registers `kind:
source` with `cli: [<.venv python>, -m, <package>]`.

## Finding an app

`discover()` merges, first found wins per slug (`found_by`):

1. `linked`: paths in `config/settings.json` → `apps` (Preferences ▸ Forge apps, `link_app`).
2. `registry`: the registration files above (entries whose program is gone are skipped).
3. `path`: `<slug>-cli` on `PATH`.
4. `installed`: `%LOCALAPPDATA%/Programs/<Name>`, `%ProgramFiles%/<Name>`, `/Applications/<Name>.app/Contents/MacOS`,
   `~/.local/share/<slug>`, `/opt/<slug>`, for every name in `KNOWN_APPS` and in the registry.
5. `sibling`: folders next to this app's source checkout, by slug, name or alias.

`recognise(path)` accepts a **program folder** (`<slug>-cli[.exe]`, with `<slug>[.exe]` as the window), a **CLI
program** itself, or a **source folder** (a package with `__main__.py` and a `.venv`; slug from a `*-cli.cmd|.sh`
launcher, else from `KNOWN_APPS[...].packages`). Source apps run as `<.venv python> -m <package>` with `PYTHONPATH`
set to the checkout, so the user never has to point at the source when the installed program is there.

## Calling

`call(app, feature, arguments)` runs `<cli> call …` and parses the JSON; `call(app, argv=[...])` runs plain
arguments for apps without the contract. Children get `PYTHONIOENCODING=utf-8`, the app's root as working folder, a timeout
(`CALL_TIMEOUT` 600 s; probes 30 s) and output capped at `OUTPUT_LIMIT` characters. Failures raise `InteropError`
(404 not found, 409 no contract or no CLI, 504 timeout, 500 cannot run, or the child's own `status`) with the child's
stderr as `log`.

## Adding a sibling app

Add `{slug: {name, packages, aliases}}` to `KNOWN_APPS` in every app that should find it before it ever ran, and, in
the new app, keep the contract (it comes with the boilerplate). Apps built before the contract (AskrGarden ≤ 1.1,
PBrokkR ≤ 1.1) are found and can be run with `argv`; adopting the contract there is tracked in the owner's hub.
