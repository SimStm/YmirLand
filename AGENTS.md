# AGENTS.md — YmirLand (ymirland)

Agent-facing guide for this repository. Read it whole before changing anything. `CLAUDE.md` only imports this file
(`@AGENTS.md`), so edits go here.

**What it is:** Local terrain authoring tool. Keep terrain math in ymirland/terrain.py.
Keep the procedural path offline.
Only user-initiated geographic operations may contact the documented providers, with attribution and bounded requests.

**Language:** code, identifiers, comments, JSON keys, `knowledge/`, `CHANGELOG.md` and `README.md` are in
**English**. The UI is bilingual: Portuguese (pt-BR, default) and English. Chat with the owner may be in Portuguese.

## Before you start

1. Read this file.
2. Read every `knowledge/rules/*.md` file **except** `knowledge/rules/README.md`.
3. Read `knowledge/product/ui-shell.md` before touching the page, `server.md` before touching the server,
   `mcp.md` / `interop.md` before touching those, and `docs.md` before touching `docs/site/`.
4. For planned work, ask the owner: the roadmap and the research are not in this public repository
   (`knowledge/rules/roadmap.md`).

## Stack

| Layer | Choice |
| --- | --- |
| Server, CLI, MCP | Python 3.12+ (developed on 3.13), NumPy and Pillow for terrain processing; `http.server` on 127.0.0.1; MCP over JSON-RPC (stdio / Streamable HTTP) |
| Page | Vite + React 19 + TypeScript; radix-ui, cmdk, @dnd-kit, zod, lucide-react (also installed: @xyflow/react, elkjs, three) |
| Tests | pytest (`tests/`); `node --test` in `web/tests/` (TypeScript by type stripping) |
| Docs | Astro Starlight in `docs/site/` (English + pt-BR) |
| CI | `.github/workflows/checks.yml`: `verify` (pytest, reference check, `npm ci`, build, `npm test`) and `documentation` (docs build) |
| Lint / format | none configured; 120-column lines, double quotes in Python, Prettier defaults in `web/` |

## Project structure

```
ymirland/            features.py (registry), api.py (the features), home.py (app folder), project.py (file format),
                     interop.py (other Forge apps), mcp_server.py, server.py, feedback.py, cli.py, desktop.py,
                     __init__.py (name, slug, version, project extension)
samples/             examples copied into the app folder on first run
web/                 the page (see knowledge/product/architecture.md)
  src/components/    shared shell: Shell (menus, context menus, palette, status bar), Dock, Dialogs, ProjectsDialog,
                     FeedbackDialog
  src/panels/        demo panels (replace them in a real app)
  src/brand.ts       the app's name, slogan, about text, links, icons
  tests/             node tests
docs/site/           user documentation, English at the root, Portuguese in pt-BR/
tests/               pytest
scripts/             rename_app.py, docs_reference.py (CLI and MCP reference pages), docs_nodes.py (a page for
                     each node) and docs_node_pictures.py (their pictures), docs_pictures.mjs,
                     docs_screenshots.mjs (visual checks), tutorials/ (videos), release.py
                     (versions and release notes), make_icons.py (packaging icons from the app icon)
packaging/           PyInstaller spec, Windows installer script, entry points, add-to-PATH scripts, user README, icons
ymirland.cmd ymirland.sh ymirland-cli.cmd ymirland-cli.sh   launchers from a checkout
knowledge/
  rules/             short always-on rules (any agent)
  product/           durable knowledge: architecture, app-folder, file-format, interop, mcp, server, ui-shell,
                     feedback, docs, providers, verification
  changes/           OKF change bundles
```

Generated, never committed: `.venv/`, `.cache/`, `out/`, `build/`, `dist/`, `release/`, `smoke/`, `web/node_modules/`, `web/dist/`, `docs/site/node_modules/`,
`docs/site/dist/`, `docs/site/src/content/docs/`. Committed although generated: `docs/site/reference/cli.md`,
`docs/site/mcp/tools.md` (and pt-BR) and the screenshots in `docs/site/public/images/`.

## Conventions that matter

- **One shell for every Forge app** (`knowledge/rules/ui-shell.md`): every action is a `Command`; menus, context
  menus, palette, shortcuts list and keys come from it. Improve the shell here first, then carry it to the apps.
- **Every feature everywhere** (`knowledge/rules/features-everywhere.md`): declare a feature once in `api.py`; it is
  the CLI command, the MCP tool, `/api/call/<name>`, part of the manifest and of the reference pages.
- **One headless pipeline** (`knowledge/rules/one-pipeline.md`): the page does not compute what the core computes.
- **One app folder** (`knowledge/rules/app-folder.md`): every file in `Documents/<App>` (movable); a project is a
  folder with a JSON document under the app's extension, versioned and migrated.
- **Forge apps work together** (`knowledge/rules/interop.md`): keep `manifest` / `call`; accept program folders and
  source folders alike.
- **Documentation** (`knowledge/rules/documentation.md`): English and Portuguese with the same structure, step by
  step, screenshots, original names kept.
- **Local only** (`knowledge/rules/local-only.md`): 127.0.0.1, Host / Origin checks, MCP over HTTP off this
  computer only with a token, external requests are limited to feedback and requested geographic data.
- **Bilingual UI** (`knowledge/rules/bilingual-ui.md`): every string in `web/src/i18n.ts`, pt-BR default.
- **Pure, tested state rules**: layout (`layout.ts`) and document edits (`items.ts`) are pure functions with node tests;
  undo works because edits return new documents.
- **Feedback origin**: the feedback API accepts only registered origins; a new app's slug must be registered by the
  owner (`knowledge/product/feedback.md`).

## Commands

Windows (PowerShell, from the repo root):

```powershell
py -3.13 -m venv .venv
$env:PIP_CACHE_DIR = "$PWD\.cache\pip"
.venv\Scripts\python -m pip install -r requirements.txt
cd web; npm install; npm run build; cd ..
.venv\Scripts\python -m pytest -q          # server tests
cd web; npm test; cd ..                     # page tests
.venv\Scripts\python scripts\docs_reference.py   # regenerate the CLI / MCP reference pages (--check in CI)
.venv\Scripts\python scripts\docs_nodes.py       # regenerate the node pages from docs/site/nodes.toml (--check in CI)
node scripts\docs_pictures.mjs              # retake the documentation pictures (needs web/dist)
cd docs\site; npm ci; npm run build:forge; cd ..\..   # build the documentation
.venv\Scripts\python -m pip install -r requirements-build.txt   # then the desktop programs (knowledge/product/desktop-release.md)
.venv\Scripts\python -m PyInstaller --noconfirm --clean packaging\ymirland.spec   # -> dist\ymirland\ (needs web/dist)
.\ymirland.cmd                              # the app in its own window
.\ymirland-cli.cmd serve --open             # or the server + default browser (http://127.0.0.1:8800)
.\ymirland-cli.cmd mcp                      # the MCP server on stdio (--transport http, --token, --allow)
.\ymirland-cli.cmd <feature> ...            # any feature (--help lists them)
cd web; npm run dev                         # page with hot reload on :5173 (run ymirland-cli serve beside it)
```

macOS / Linux: the same with `python3.13 -m venv .venv`, `.venv/bin/python`, `./ymirland.sh`, `./ymirland-cli.sh`.

## Definition of done

- [ ] `pytest -q`, `npm test`, `npm run build`, `docs_reference.py --check`, `docs_nodes.py --check` and the docs
      build pass.
- [ ] A new capability is a feature (CLI + MCP + page), documented in English and Portuguese, with screenshots when
      it has UI.
- [ ] New UI text in both languages in `i18n.ts`; new actions are `Command`s with a menu, palette or key entry.
- [ ] Docs in `knowledge/product/` updated when behaviour changed.
- [ ] Change bundle in `knowledge/changes/<yyyy-MM-dd>/<name>/` and a `CHANGELOG.md` line.

## CHANGELOG.md

One macro entry per feature or fix set (English, newest first).

- Never break a line inside a paragraph or an item: one paragraph, one line. The screen that shows it wraps the text.
- An item ends with its bundle in parentheses, when it has one: `- What changed. ([bundle-name](knowledge/changes/<date>/<bundle-name>/README.md))`. No `OKF:` lines at the top of a version.
- Release notes are written for the people who download the app: `scripts/release.py notes` takes the version's section without the bundle links and without broken lines. A release text written by hand follows the same two rules.

## Do not

- Do not commit or push without the owner asking.
- Keep procedural generation deterministic. Test geographic providers with local fixtures.
- Do not hard-code colours, strings or the app's name (use CSS tokens, `i18n.ts`, `brand.ts` / `APP_NAME`).
- Do not install anything globally or call real external services in tests.
