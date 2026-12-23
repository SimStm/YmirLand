---
type: Change
title: Documentation split by task, tutorial videos and new pictures
description: 41 pages in English and Portuguese with a TL;DR each, six timelapse tutorials with subtitles, pictures of the app at 1920 x 1080, and the Unity package that now carries its building modules.
tags: [change, documentation, video, unity]
---

# Documentation split by task, tutorial videos and new pictures

## Documentation

- The single node guide of 47 numbered sections became 41 pages with one task each, in English and Portuguese, in the
  pattern of the other Forge and Unity asset docs: TL;DR, numbered steps, "What you see / Why / Fix", related pages.
- `docs/site/scripts/pages.mjs` is the one list of pages. `check-locales.mjs` also checks the TL;DR, steps, tables,
  links, anchors and pictures. `prepare.mjs` adds search descriptions, HowTo and VideoObject data and `llms.txt`.
- `about/arcade-road-builder.md` says what the package builds by itself (simple road meshes and modular buildings) and
  that Arcade Road Builder is a separate product, coming soon.

## Tutorial videos

`scripts/tutorials/`: mountains, river, forest with cliffs and waterfalls, canyon, a real place, and from the map to
Unity. Each one is the real app driven step by step, recorded once per language, with subtitles as
`.srt` and `.vtt` files, not burned into the picture. Films are on the CDN under `forge/media/ymirland/0.1.0/`.

The map films use USGS 3DEP, NAIP and OpenStreetMap: open data, no key, credits on screen.

## Pictures

`scripts/docs_pictures.mjs` takes every picture of the docs in both languages from a 1920 x 1080 window, as WebP.
`scripts/busy_server.py` runs the app with Overpass out of reach, for the picture of the fallback.

## Found on the way and fixed

- **Unity:** Import Modular Buildings asked for a `YmirLandKit` folder that the package never delivered. The seven
  styles are now in `engine/unity/Kit` (1.2 MB) and in the exported ZIP; a `YmirLandKit` in `Assets` still wins.
- The zoom buttons of the graph had no visible icon.
- The question for a project name had its label under the edge of the field.
- "Get it again" / "Extrair de novo" is now "Import again" / "Importar de novo", like the button it follows.
- `tests/test_keys.py` assumed the Windows sealing of keys and failed on Linux.
