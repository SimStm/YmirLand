---
type: Concept
title: The app folder
description: Where every Forge app keeps its files - Documents/<App> by default, movable, with projects, samples and config - and how the pointer and overrides work.
tags: [product, files, home]
---

# The app folder

Code: `ymirland/home.py` (`Home`). Rule: `knowledge/rules/app-folder.md`. User page: `docs/site/guide/app-folder.md`.

```
<Documents>/<APP_NAME>/
  projects/<name>/<name><PROJECT_EXT>   one folder per project, with assets/, exports/ (file-format.md)
                                        and thumbnail.jpg, the page's picture of it
  samples/<name>/...                     examples copied from the app's bundled samples/ on first run
  config/settings.json                   settings the server keeps (linked Forge apps…)
  config/sources.json                    map services the user added (keys sealed, `custom_sources.py`)
  config/layouts/<name>.json             saved window layouts
  cache/geography/<sha256>               map, elevation and photo downloads (geography.fetch), kept under 2 GB
```

## Which folder

| Source (`home_source`) | How | Remembered |
| --- | --- | --- |
| `argument` | `--home DIR` (CLI, window, MCP) | no; `home_fixed` true, the page disables Change |
| `env` | `<SLUG>_HOME` | no; `home_fixed` true |
| `saved` | `location.json` → `{"home": "<path>"}` in the pointer folder | yes |
| `default` | `<Documents>/<APP_NAME>` (Windows: the real Personal shell folder, even redirected; macOS `~/Documents`; Linux `XDG_DOCUMENTS_DIR`, else `~/Documents`) | — |

The **pointer folder** is `%APPDATA%/<APP_NAME>`, `~/Library/Application Support/<APP_NAME>` or
`$XDG_CONFIG_HOME/<slug>`; `<SLUG>_CONFIG_DIR` moves it (tests). It holds only `location.json` and the window's log.

## Moving

`Home.move_to(path, copy)` (feature `set_home`, `POST /api/settings`, Preferences ▸ App folder): creates the folder
and its sub-folders, copies the current content when asked (never overwriting files already there; nothing deleted
at the old place), then writes the pointer, or deletes it when the new folder is the default. Refused for MCP and app
callers.

## Samples

`bundled_samples()` is the app's `samples/` folder (inside the PyInstaller bundle when frozen). `Home.ensure()` copies
each sample folder that is not yet in `<home>/samples/`; a sample the user changed or deleted stays as it is until
they delete the folder.

## Settings

`Home.settings` / `save_settings()`: `config/settings.json`, written atomically (`write_json`). Keys today: `apps`
(linked Forge apps: slug → path). Interface preferences stay in the browser.

## Download cache

`cache/geography/` keeps each provider response under the SHA-256 of its URL (keys left out) for a week, so a new
import of the same area needs no network. `geography.CACHE_LIMIT` (2 GB) bounds it: every 64 MB written,
`prune_cache` deletes the oldest files until 90% of the limit remains. Downloads are written to `<name>.<thread>.part`
and renamed, so pruning and readers never see half a file. Feature `geography_cache` (Preferences ▸ App folder ▸
Download cache) reports files and bytes; `clear` empties it.
