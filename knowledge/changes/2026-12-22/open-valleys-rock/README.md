# Open valleys, deep snow and rock nodes

| Node | New |
| --- | --- |
| `erodeYL` | `style`: `threads` (as before) or `valleys` |
| `snowfieldYL` | `bury` smooths the relief under a thick pack; `deep` adds up to three times the snow |
| `bedsYL` | tilted, folded rock layers of uneven thickness and hardness |
| `slabsYL` | leaning blocks that break through the ground on slopes |
| `jointsYL` | a net of cracks |
| `iceCutYL` | valleys widened by ice: a V becomes a U |
| `gradientYL` | slope, cone or dome |

## Open valleys

`erosion.incise` cuts in proportion to water and slope and lays the sediment down where the ground flattens (stream power
with deposition, Davy and Lague 2009; own code). Few channels, whole hillsides lowered, clean plains, filled basins. The
**Large valleys** setting is the width of the main valleys: 60 is a fifth of the terrain's width. Grids wider than that act
less, so a small value only draws gullies.

The numbers were fitted to measured cases.

## Compatibility

Every new setting defaults to the earlier behaviour, so saved projects give the same terrain. Only
a node added from now on starts with `valleys` and `bury` 50 (`starting` in `web/src/items.ts`).

## Cost

About 1.5 s more than `threads` in a 1025 x 1025 evaluation on the development machine (6.6 s against 5.1 s in all).
