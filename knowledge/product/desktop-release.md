---
type: Concept
title: "Desktop programs and the release workflow"
description: "ymirland and ymirland-cli built with PyInstaller, the frozen layout, the package worker, the Windows installer and macOS disk image, and the manual GitHub Actions release."
tags: [desktop-app, packaging, pyinstaller, installer, inno-setup, dmg, release, github-actions, versioning]
---

# Desktop programs and the release workflow

Same design as AskrGarden's (sibling repository `TreeGenerator`), adapted to YmirLand's data files and CHANGELOG.

## The two programs

| Program | Entry point | Console | What it does |
| --- | --- | --- | --- |
| `ymirland` | `ymirland/desktop.py` `gui_main` (`packaging/ymirland_gui.py`) | no (windowed) | starts the local server and opens the window; stops when it is closed |
| `ymirland-cli` | `ymirland/desktop.py` `cli_main` (`packaging/ymirland_cli.py`) | yes | `ymirland/cli.py` under the program name `ymirland-cli`; `--version` prints `YmirLand <version>` |

Window lifecycle (single instance, presence, the log of a windowed program) is in [`server.md`](./server.md).

## Frozen layout

`packaging/ymirland.spec` builds both programs into one folder (`dist/ymirland/`) sharing `_internal/`. Every path the
core resolves from its own file (`Path(__file__).parent.parent`) lands in `_internal`, so the lookups did not change:

| Data | Read by |
| --- | --- |
| `web/dist` | `server.WEB_DIST` (**build it first**: `npm ci; npm run build` in `web/`) |
| `samples/` | `home.bundled_samples()` (via `sys._MEIPASS`) |
| `engine/` | `bridges.ROOT`, `tiles.py` (the Unity package and the Unreal / Houdini / Blender helpers inside a terrain ZIP) |
| shapely's GEOS library and data | collected with `collect_all("shapely")` |
| wgpu's native library (about 9 MB) and headers, for the graphics card (`gpu.py`) | collected with `collect_all("wgpu")` |
| DuckDB (about 36 MB, 13 MB compressed) | PyInstaller's own hook; its `httpfs` extension is not bundled: downloaded on first Overture use into `<app folder>/cache/duckdb` |
| `LICENSE`, `SOURCE.md` and `THIRD_PARTY_NOTICES.txt` (written by `scripts/notices.py` on each system before the build; not in Git) | shipped in `_internal/` |

Pillow and numpy stay (terrain images, all of the maths); `tkinter`, `pytest`, `matplotlib`, `scipy` and similar are
excluded. Icons: `packaging/ymirland.ico` (7 sizes, 16–256) and `ymirland.icns`, made by `scripts/make_icons.py` from
`web/public/brand/app-icon.svg` (the page's own icon).

**The package worker.** `build-terrain` writes each ZIP in a second process so the peak memory is measured per job
(`build_worker.py`). A frozen program has no `python -m`, so `build_worker.worker_command()` starts the sibling
`ymirland-cli` with `--build-worker <file>`, which `desktop.cli_main` hands to `build_worker.main`. From a checkout it
is still `python -m ymirland.build_worker`.

Local build (build-time dependencies in `requirements-build.txt`, PyInstaller 6.22.3; output in `dist/` and `build/`,
both git-ignored, with `release/` and `smoke/`):

```powershell
cd web; npm ci; npm run build; cd ..
.venv\Scripts\python -m pip install -r requirements-build.txt
.venv\Scripts\python -m PyInstaller --noconfirm --clean packaging\ymirland.spec
dist\ymirland\ymirland-cli.exe --version
```

## Release workflow (`.github/workflows/release.yml`)

Manual only (`workflow_dispatch`; inputs `bump`: patch / minor / major, and `publish`, off by default).

1. **version** (`scripts/release.py next`): no `v*` tag yet → the version in `ymirland/__init__.py`; otherwise the
   highest tag bumped. Fails if the tag exists.
2. **build** on Windows, Linux and macOS (arm64): `release.py apply <v>` writes the version into
   `ymirland/__init__.py`, `engine/unity/package.json` and the CHANGELOG; Node builds `web/dist` and runs `npm test`;
   pytest (Windows and Linux, with `YMIRLAND_SKIP_UI_SMOKE=1`); PyInstaller; a smoke test of the build (`--version`,
   `manifest`, `new-project`, and a `build-terrain` that runs the frozen worker and checks the Unity package inside the
   ZIP); the installer (below), installed and checked; the program folder zipped with `packaging/README.md` and the
   add-to-PATH script. Everything is kept as a workflow artifact for 7 days.
3. **release**, only with `publish` ticked and every build passed: commit `Release v<v>` to the branch, annotated tag,
   push, then `gh release create` with the zips, installers, `SHA256SUMS.txt`, the Unity package zip and the CHANGELOG
   section as notes, without links to change bundles and line breaks inside a paragraph. It needs the `RELEASE_DEPLOY_KEY` secret (a deploy key that may push to the protected branch).
   Where builds are published for good is still open (roadmap item `desktop-release`).

`scripts/release.py apply` turns the `## <version> — Unreleased` section of `CHANGELOG.md` into
`## <version> — <date>` and leaves a fresh `## Unreleased` / `Nothing yet.` on top (an empty one becomes
"Maintenance release"). Tests: `tests/test_release.py`.

## Installers

| System | File | Made by |
| --- | --- | --- |
| Windows | `ymirland-<v>-windows-x64-setup.exe` | Inno Setup 6 (`packaging/ymirland.iss`; installed with Chocolatey on the runner when missing): per-user by default, Start menu, optional desktop icon, uninstaller, English or Portuguese wizard, optional PATH entry, fixed `AppId` so a newer installer replaces the old version |
| macOS | `ymirland-<v>-macos-arm64.dmg` | `hdiutil` from `dist/YmirLand.app` (the spec's `BUNDLE`), with an `Applications` link and the PATH script |
| Linux | zip only | |

The command line reaches the PATH through the installer task, `add-to-path.cmd` (Windows zip) or `add-to-path.sh`
(macOS and Linux zip, and the `.command` copy inside the disk image); the workflow adds and removes it on the runner.

## File type and Explorer preview (Windows)

The installer task `associate` registers `.ymirland` (icon, open with a double-click) and
`ymirland_preview.dll`, a small `IThumbnailProvider` (`packaging/preview/`, C++, no dependency). It reads the `preview`
picture at the start of the file through the stream Explorer gives it; it never starts the app or the network.
`packaging/preview/build.cmd` needs the Visual C++ tools. `scripts/check_preview.py <dll> <file>` calls the DLL without
registering it, which is also what `tests/test_preview_handler.py` does when a build exists. The release workflow
builds it, passes it to Inno Setup as `PreviewDir` and checks the registry after install and uninstall.

A double-click starts `ymirland.exe <file>`; the file is handed to the page through a one-time name (`/?open=`), so
no path is ever in the address. Never register the DLL on a developer's machine from a test.

## Open points

Code signing (SmartScreen and Gatekeeper warnings) and where builds are published (GitHub releases or the Forge CDN)
are the owner's to decide. Not done: a thumbnail provider for macOS (a Quick Look extension
needs a signed app bundle) and Linux (a `.thumbnailer` entry plus MIME type, once there is a package), a Linux package,
auto-update, and running the macOS and Linux
builds (the workflow has not run yet; this repository has no remote or commits).
