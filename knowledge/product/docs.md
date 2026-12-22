---
type: Concept
title: Documentation site
description: How the bilingual Astro Starlight documentation is laid out, generated, illustrated, checked and published on the SIMSDEV Forge site.
tags: [product, documentation]
---

# Documentation site

Rule: `knowledge/rules/documentation.md`. Same scheme as AskrGarden and PBrokkR, so the Forge site builds every app's
docs the same way.

## Layout

```
docs/site/
  index.md, limitations.md            English pages (site root)
  guide/ apps/ mcp/ reference/        English sections (sidebar groups in astro.config.mjs)
  pt-BR/...                           the same files in Brazilian Portuguese
  public/brand/app-icon.svg           favicon
  public/images/ui/, ui-pt/           screenshots (English / Portuguese interface)
  public/videos/                      short demo videos, when a flow needs one
  scripts/check-locales.mjs           en and pt-BR have the same files, headings, code blocks and images
  scripts/prepare.mjs                 Markdown → src/content/docs (git-ignored): {#id} anchors, ::: info / warning,
                                      relative links, Portuguese screenshots, sidebar order
  astro.config.mjs                    Starlight; base /<slug>/docs/, locales root (en) + pt-br
```

Pages are plain Markdown with a `# Title` line (no front matter), so they read well on GitHub too. Images are written
once as `/images/ui/<name>.png` in both languages; `prepare.mjs` points the Portuguese page at `ui-pt/` when that file
exists.

## Generated parts

| What | Command | Source |
| --- | --- | --- |
| `reference/cli.md`, `mcp/tools.md` (en + pt-BR) | `python scripts/docs_reference.py` (`--check` in CI) | the feature registry |
| `public/images/ui*/*.png` | `node scripts/docs_screenshots.mjs [--only a,b] [--lang en\|pt\|both]` | the real app in headless Edge/Chrome over CDP, with a scratch app folder; user paths replaced by `C:/Users/you` |
| videos | hub `tools/demo_capture.py` (OBS) | a recorded run of the real app |

When an app adds panels or dialogs, add shots to `SHOTS` in `docs_screenshots.mjs` (each gets a fresh page with the
sample project open and item `i1` selected).

## Writing

Every hand-written page: what it is for in one or two sentences, a picture, numbered steps, the matching command, an
example to copy. Keep command, feature, tool, argument, field and file names in English in both languages; name menus
and buttons as the interface shows them in that language. Keep `limitations.md` honest.

## Build and publish

`cd docs/site; npm ci; npm run build:forge` (= check-locales + prepare + astro build → `dist/`). CI's `documentation`
job runs it on every pull request. The Forge site (`simsdev-forge`: `scripts/docs.mjs` apps map, `optionalOnCdn`,
`sync-releases.yml` options) builds it under `https://forge.sims.dev.br/<slug>/docs/`, or takes the `docs.tar.gz` a
release uploads.
