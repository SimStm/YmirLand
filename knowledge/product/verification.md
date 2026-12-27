---
type: Reference
title: Terrain verification
description: Commands that check the terrain features before a release.
tags: [tests, verification, terrain]
---

# Terrain verification

How to check the terrain features before a release. Run from the source root after building `web`, with the Python
environment active.

    python -m pytest -q
    npm --prefix web test
    python scripts/smoke_graphs.py
    node scripts/docs_screenshots.mjs --gallery
    python scripts/visual_gallery.py

`scripts/docs_screenshots.mjs` also takes one interface area at a time: `--interaction`, `--extensions`, `--erosion`,
`--world`, `--library`, `--cliff`, `--photo` and `--city`. After `--photo`, run `python scripts/check_photo.py`.

Open `out/visual/index.html` to compare the operators with the editor and Unity captures. A picture shows one example:
for build formats, cache, numbers and errors, read the tests.

Older change bundles cite numbers such as `YL-016`: items of a planning checklist kept outside this repository.
