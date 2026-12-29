---
type: Change
title: Sides and area on the map
description: The rectangle of the world map says its sides and its area, and a documentation page compares places.
tags: [change, map, documentation]
---

# Sides and area on the map

"68.21 × 68.21 km" was read as an area and compared with the 1,545 km² of Oahu, so the map looked wrong. It was right, and unclear.

- `sizeOf(side, lang)` in `web/src/mercator.ts` writes sides and area together, in the numbers of the language. The rectangle, the panel, the bar and the plan of a region use it.
- The panel says that the square counts the sea and that 1 unit in Unity is 1 metre, with a link to `maps/sizes`.
- Typed coordinates that are not a square are now drawn and measured as the square that comes. Before, the size counted only their width.
- `docs/site/maps/sizes.md` has the comparison, from Manhattan to Japan. Squares are the smallest that hold each place; land areas are rounded.

## Checks

`web/tests/mercator.test.ts`, and the page of Oahu in English and Portuguese in a real browser.
