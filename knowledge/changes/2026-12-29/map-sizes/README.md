---
type: Change
title: Sides and area on the map
description: The world map says the sides, the area and the land of the chosen square, and a documentation page compares places.
tags: [change, map, documentation]
---

# Sides and area on the map

"68.21 × 68.21 km" was read as an area and compared with the 1,545 km² of Oahu, so the map looked wrong. It was right, and unclear.

- `sizeOf(side, lang)` in `web/src/mercator.ts` writes sides and area together, in the numbers of the language. The rectangle, the panel, the bar and the plan of a region use it.
- `land_area` (page, CLI, MCP; `ymirland/landcover.py`) measures the land of a box on the coarse copies of ESA WorldCover, at most 768 samples a side. Class 80 and "no file" are water. It is read 0.7 s after the box rests, and cancelled when the box moves.
- `web/src/panels/AreaSize.tsx` shows sides, square and land in a card, with a note and a link to `maps/sizes`.
- The heads of the WorldCover files come together: a country has dozens, most of them only sea.
- `--gap-1` to `--gap-4` in `web/src/styles.css` are the spaces of every panel: inside a control, between a control and its text, between controls, between groups. New panels use them instead of numbers.
- Typed coordinates that are not a square are now drawn and measured as the square that comes. Before, the size counted only their width.
- `docs/site/maps/sizes.md` has the comparison, from Manhattan to Japan. Squares are the smallest that hold each place; land areas are rounded.

## Checks

`tests/test_landcover.py`, `web/tests/mercator.test.ts`, and the page of Oahu in English and Portuguese in a real browser.

| Square around | Land measured | Usual figure | First time |
| --- | --- | --- | --- |
| Oahu | 1,549 km² | 1,545 km² | 2.7 s |
| Ibiza | 567 km² | 572 km² | 5.1 s |
| Isle of Man | 570 km² | 572 km² | 3.7 s |
| Gran Canaria | 1,561 km² | 1,560 km² | 2.5 s |

All of Japan took 42 s.
