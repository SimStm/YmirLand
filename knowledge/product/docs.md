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
  guide/ tutorials/ real-place/ terrain/ view/ maps/ export/ projects/ apps/ mcp/ reference/ help/ about/
  nodes/                              one generated page for each node, and the list of all of them
  nodes.toml                          the hand-written text of the node pages, in both languages
  pt-BR/...                           the same files in Brazilian Portuguese
  public/images/ui/                   pictures (English interface, for both languages), WebP
  public/images/ui-pt/                older Portuguese pictures, no new ones
  public/videos/                      subtitles of the tutorials: <name>-<en|pt>.vtt and .srt
  scripts/pages.mjs                   only for YmirLand: the list of pages (groups, order, sidebar titles), what each kind of
                                      page may skip, the video players and public/llms.txt
  scripts/check-locales.mjs           en and pt-BR have the same files, headings, steps, tables, code and images; every
                                      page has a TL;DR of 3 to 7 steps, troubleshooting and related pages; every link,
                                      anchor and picture exists. Same file in every Forge app: change it in forge-boilerplate
  scripts/prepare.mjs                 Markdown → src/content/docs (git-ignored): {#id} anchors, ::: info / warning,
                                      relative links, Portuguese pictures, search descriptions, HowTo data. Also shared
  src/styles/docs.css                 the colours of the app, the box of the TL;DR, the video player
  astro.config.mjs                    Starlight; base /<slug>/docs/, locales root (en) + pt-br
```

Pages are plain Markdown with a `# Title` line (no front matter), so they read well on GitHub too. The first paragraph
is the description of the page for search engines. Images are written once as `/images/ui/<name>.webp` in both
languages; `prepare.mjs` points the Portuguese page at `ui-pt/` while an older Portuguese picture exists. Taking the English
picture again deletes it.

A new page goes in `scripts/pages.mjs` and in both languages. One task per page: a page that needs a second TL;DR is two
pages.

A tutorial video is one line, `[![Watch the video](<cdn>/<name>-en.jpg)](<cdn>/<name>-en.mp4)`: a picture that links to
the film on GitHub, a player with subtitles on the site. The films live on the CDN
(`forge/media/ymirland/<version>/`), not in the repository.

## Generated parts

| What | Command | Source |
| --- | --- | --- |
| `reference/cli.md`, `mcp/tools.md` (en + pt-BR) | `python scripts/docs_reference.py` (`--check` in CI) | the feature registry |
| `nodes/*.md` (en + pt-BR), `scripts/nodes.json` | `python scripts/docs_nodes.py` (`--check` in CI) | `nodes.toml` for the text; the node list, labels, inputs, defaults and ranges come from the code |
| `public/images/nodes/*.webp` | `python scripts/docs_node_pictures.py [--only a,b]` | the core draws each node before and after, with no window and no graphics card |
| `public/images/ui/*.webp` | `node scripts/docs_pictures.mjs [--only a,b]`, then `--net` (map data) and `--busy` (Overpass out of reach) | the real app in a 1920 × 1080 headless window, with a scratch app folder; user paths replaced by `C:/Users/you` |
| tutorial films | `node scripts/tutorials/record.mjs --only <name> --lang en\|pt --obs <hub>/tools/demo_capture.py`, then `python scripts/tutorials/edit.py` | the real app, driven step by step; `--rehearse` takes one picture per step instead of recording |
| the Unity part of the films | `python scripts/tutorials/unity_film.py <Unity.exe>` | the package imports the exported city in a scratch project |

`edit.py` runs the waits faster, burns the captions into the picture and writes the same text as `.srt` and `.vtt`. Do
not run anything heavy while recording: the app slows down and steps can miss.

A new panel or dialog gets a picture: one block in `SHOTS` of `docs_pictures.mjs`. `docs_screenshots.mjs` keeps the
visual checks of the interface, which write to `out/visual`.

## Writing

The model is the documentation of Arcade Weather Physics. Every hand-written page has, in this order: what it is for in
one or two sentences; a TL;DR of three to seven numbered steps; a table to choose, when there is a choice; one `##`
section for each task, with one action in each step and the picture after the steps; tables for values and limits; what
can go wrong (table: what you see, why, fix); related pages. A guide does not list every setting of a node: it links to
the page of the node. The person
is the subject ("Click", not "the user can click"); words of everyday use; no story of how the feature was made or
tested. Keep command, feature, tool, argument, field and file names in English in both languages; name menus
and buttons as the interface shows them in that language. Keep `limitations.md` honest.

## Build and publish

`cd docs/site; npm ci; npm run build:forge` (= check-locales + prepare + astro build → `dist/`). CI's `documentation`
job runs it on every pull request. The Forge site (`simsdev-forge`: `scripts/docs.mjs` apps map, `optionalOnCdn`,
`sync-releases.yml` options) builds it under `https://forge.sims.dev.br/<slug>/docs/`, or takes the `docs.tar.gz` a
release uploads.
