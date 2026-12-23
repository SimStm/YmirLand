---
type: Change
title: Realistic landscapes in the templates, tutorials and pictures
description: Softer, more natural example terrains (alps, snowy peaks, glacier, river canyon, volcano, badlands), and pictures of the docs in English only.
tags: [change, templates, documentation]
---

# Realistic landscapes in the templates, tutorials and pictures

The example mountains had too many sharp folds. Two causes: 900 m of relief over 2000 m of width, and the "Natural" kind
of Mountain and Ridges, which grows on a grid of up to 257 samples and hangs like a curtain at that height.

## Templates

- Recipe: few large masses (Noise at 5 to 15), River erosion in the valleys kind at 60 to 75, then Glacial valleys or
  filled valleys, and colour by slope. Relief stays near a quarter of the width.
- Highlands, Canyon (now with a river) and Volcano are new graphs. Snowy peaks, Glacier and Badlands are new templates.
  Islands is lower and has calmer colours.
- A template can carry `terrain` (seed, relief, roughness), because a landscape depends on them. Applying one keeps the
  resolution the user chose. `GraphEdit.terrain` in `web/src/focus.ts`.

All recipes are ours, made only with YmirLand's nodes.

## Documentation

- New page `terrain/landscapes.md`: the six landscapes and what makes a terrain look real.
- The mountain and canyon tutorials follow the new recipes: text, films and subtitles.
- Pictures are taken with the interface in English only and used in both languages (`knowledge/rules/documentation.md`).
  Taking a picture again deletes the older Portuguese one.
- The sun of the pictures comes from the side of the camera, so slopes are lit.

## Checked

Every template and tutorial graph rendered in the real app at 1025 samples and looked at. `tests/test_templates.py` builds each one.
