---
type: Concept
title: Local server, desktop window and command line
description: The Python side every Forge app shares - routes, folders, settings, presence, security and launchers.
tags: [product, server, python, desktop, cli]
---

# Local server, desktop window and command line

`ymirland/server.py` (standard library `ThreadingHTTPServer`) serves the built page (`web/dist`) and a JSON API, on
127.0.0.1 only. Single user, no accounts, no remote hosting.

## Programs

| Program | From a checkout | Does |
| --- | --- | --- |
| editor window | `ymirland.cmd` / `ymirland.sh` → `python -m ymirland.desktop` | starts the server on port 8800 (any free port if taken), opens a chromeless Edge/Chrome `--app` window (else the default browser) and **stops when the window is closed**; a second start opens a window on the running server |
| command line | `ymirland-cli.cmd` / `ymirland-cli.sh` → `ymirland.cli.main` | `serve [--port] [--open] [--app]`, `mcp` (`mcp.md`), `manifest` / `call` (`interop.md`), one command per feature (`knowledge/rules/features-everywhere.md`), global `--home DIR` and `--version` |
| dev page | `cd web; npm run dev` | Vite on 5173 with `/api` proxied to 127.0.0.1:8800 (run `ymirland-cli serve` beside it) |

Installed builds are `<slug>.exe` (window) and `<slug>-cli.exe` (command line) in one program folder
([`desktop-release.md`](./desktop-release.md)). Every CLI run, window start and MCP start writes the app's entry in the
Forge registry (`interop.md`).

## Folders

The **app folder** holds everything the app keeps (`app-folder.md`): `projects/`, `samples/`, `config/settings.json`,
`config/layouts/`. Request paths are confined to it (`State.resolve`). Interface preferences (theme, layout in use,
last project…) stay in the browser's `localStorage` (`<slug>.prefs`), validated with Zod on load.

## Routes

| Route | Does |
| --- | --- |
| `GET /api/settings` | `{name, slug, version, project_extension, home, home_default, home_exists, home_fixed, home_source, folders…, settings_file, platform, features}` |
| `POST /api/settings` | `{home, copy?}` moves the app folder (`""` = back to the default); same as the `set_home` feature |
| `POST /api/call/<feature>` | runs any feature (`features-everywhere`) with the JSON body as arguments, caller `ui`; errors answer `{error}` with the feature's status |
| header `X-Task: <id>` on `/api/call` | for cancellable features (`extract_area`, `import_region`, `export_region`): the page picks an id (8 to 64 letters, digits, dashes) and can follow or cancel that call; ignored by the others |
| `GET /api/task?id=` | `{checklist, stage, stages, done, total, seconds, cancelled}` of the running call; `checklist` has every stage from the start: `{stage, state, done, total, seconds, error}`, with `state` one of waiting, running, done, failed, skipped. The CLI writes the same stages to stderr, and MCP over stdio sends them as `notifications/progress` to a client that gives a `progressToken`; `total` 0 = the stage has no count; 404 once it ended (the call brings the result). `extract_area` stages: elevation, imagery, vectors, city, package |
| `POST /api/task/cancel` | `{id}`: the call answers 409 `{error, cancelled: true}` at once. A download already waiting on a slow server ends in the background and only reaches the cache |
| `GET /api/map?z=&x=&y=` | one 256 px Web Mercator tile (JPEG) of the Sentinel-2 world image, through the download cache, for choosing an area; zoom 0 to 17 (real detail ends near 14); 502 when the provider fails. The page must show the EOX credit (`geography.CREDIT`) |
| `POST /api/thumbnail` | `{project, image}` (base64 PNG or JPEG, up to 8 MB) → `thumbnail.jpg` in the project folder, at most 480×270 |
| `GET /api/thumbnail?project=` | that picture, 404 when there is none. `list_projects` gives `thumbnail` (its time, or null): add it to the address to refresh the image |
| `POST /api/reveal` | `{path}` shows a folder in the system's file manager |
| `POST /api/pick` | `{mode: open\|save\|folder, title, dir?, name?, ext?}` opens the system's own dialog (`nativepick.py`: Windows comdlg32/shell32 through ctypes, macOS osascript, Linux zenity or kdialog) → `{path}` (null = cancelled); 501 where there is none or `YMIRLAND_NO_NATIVE_PICK` is set (tests), and the page asks for the path as text |
| `GET /api/layouts` | `{dir, layouts: [{name, file, modified, data}]}` (unreadable files skipped; the page validates `data`) |
| `POST /api/layouts` | `{name, layout}` → `config/layouts/<name>.json` (overwrites) → `{name, file, created}` |
| `POST /api/layouts/delete`, `/rename` | `{name}` (404 if missing) / `{name, to}` (409 if `to` exists; the `name` inside the file follows) |
| `POST /api/feedback` | relays Help ▸ Leave your feedback (`feedback.md`) |
| `POST /api/heartbeat`, `/api/bye` | the page is open (every 15 s) / closing (`pagehide`) |
| anything else | static files from `web/dist`, SPA fallback to `index.html`; 503 with a hint when `web/dist` is missing |

Names given by the user become safe file stems (`project.safe_name`: no `<>:"/\|?*` or control characters, no
reserved Windows names, ≤ 60 characters). Errors answer `{error}` with 400 / 403 / 404 / 409 / 413 / 500, and close
the connection (a refusal may leave the request body unread).

**Adding something:** app work is a **feature** (`api.py`), reached by the page through `/api/call/<name>` and
`feature()` in `web/src/api.ts`: no new route. Only page-specific plumbing (like layouts or presence) gets a route:
`def r_thing(st, q, body) -> dict` in `ROUTES`, `ApiError(status, message)` for refusals, a test, a line in this
table and a method in `web/src/api.ts`.

## Security

- Binds to 127.0.0.1 (refuses any other host at start).
- Refuses requests whose `Host` is not local or that carry a non-local `Origin` (403): protects against DNS rebinding
  and other web pages calling the server.
- Request bodies over 64 MB: 413. Static files never leave `web/dist`.
- The only outgoing request is the feedback relay, and only when the user presses Send.
- The MCP server over HTTP has its own checks (Origin, Host, optional bearer token; a token is required off
  127.0.0.1): `mcp.md`.

## Presence (desktop window)

`Presence.gone()`: the server stops when the page said goodbye and no heartbeat followed within 10 s (a reload beats
again at once), when no heartbeat came for 150 s (background windows throttle timers), or when no page ever came
180 s after the start. Only the desktop program watches it (`serve(exit_when_closed=True)`); `ymirland-cli serve` ignores
it. A windowed program has no console: its output goes to `<pointer folder>/<slug>.log` (`%APPDATA%/<APP_NAME>`…).
