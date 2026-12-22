# Desktop release pipeline

- `packaging/`, ported from AskrGarden: `ymirland.spec` (PyInstaller: `ymirland` window program + `ymirland-cli`, one
  shared `_internal/`, with `web/dist`, `samples/`, `engine/`, shapely's GEOS files and `LICENSE`), `ymirland.iss`
  (Inno Setup, new `AppId`, optional PATH task), `ymirland_gui.py` / `ymirland_cli.py` entry points,
  `add-to-path.cmd` / `.sh`, the bilingual user `README.md`, `ymirland.ico` (16–256) and `ymirland.icns`.
- Icons: `scripts/make_icons.py` draws `web/public/brand/app-icon.svg` once through a headless Edge / Chrome (Pillow
  cannot draw SVG) and writes both files with Pillow. No new artwork.
- `scripts/release.py` (`next`, `apply`, `notes`), adapted to the CHANGELOG's `## <version> — Unreleased` heading;
  `requirements-build.txt` (PyInstaller 6.22.3); `.gitignore` gets `/build/`, `/dist/`, `/release/`, `/smoke/`.
- `.github/workflows/release.yml`: `workflow_dispatch` only, inputs `bump` and `publish` (off by default: builds and
  keeps artifacts; on: commit, tag, GitHub release). Where builds are finally published stays an open question.
- Frozen-build fix: `build_worker.worker_command()` starts the sibling `ymirland-cli --build-worker <file>` in a frozen
  program (there is no `python -m`); `desktop.cli_main` routes that flag to `build_worker.main`.
- `knowledge/product/desktop-release.md`; roadmap `desktop-release` moved to `in-validation`.

## Checks

- Windows build: `python -m PyInstaller --noconfirm --clean packaging/ymirland.spec` OK (31 s), `dist/ymirland/` 78 MB,
  `ymirland-cli.exe` and `ymirland.exe` 5.8 MB each.
- Frozen `ymirland-cli`: `--version` (`YmirLand 0.1.0`), `--help`, `manifest` (`"kind": "installed"`),
  `generate-terrain`, `new-project`, `build-terrain` (the worker runs in the frozen CLI; the ZIP holds
  `unity/Package/`), `serve` answers `/` and `/brand/app-icon.svg` with 200 and finds the bundled sample.
- pytest: 404 passed (6 new in `tests/test_release.py`). `docs_reference.py --check` clean.
- Not done: the GUI window was not opened; Inno Setup is not installed here, so `ymirland.iss` was not compiled; the
  macOS / Linux builds, the `.dmg` and the workflow itself have not run (no remote yet).
- GPL notices (same day, later): `SOURCE.md` (where the matching source is; engine/ is MIT) and
  `scripts/notices.py`, which writes `THIRD_PARTY_NOTICES.txt` from the page's runtime packages (lockfile, without dev
  packages, licence files from node_modules) and the Python side (interpreter, numpy, Pillow, shapely with every
  licence file in their wheels), grouped by licence text. The wheels differ by system, so the release workflow writes
  it before PyInstaller on each system and Git ignores it. Test: `tests/test_release.py::test_third_party_notices_list_what_a_build_ships`.
  Two npm packages (react-compiler-runtime, react-remove-scroll-bar) ship no licence file: they get the standard MIT
  text with the author and source their package.json declares. Rebuilt on Windows: LICENSE, SOURCE.md and the notices
  are in `dist/ymirland/_internal/`, and the CLI runs.
