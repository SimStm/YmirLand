# Satellite colours, river erosion and snow

New nodes, all deterministic, with their settings in `ymirland/node_settings.json` (one table for the core, the page and
the validation). New fields are optional: a graph saved before gives the same bytes.

| Node | Does | Code |
| --- | --- | --- |
| `rampYL` | colours a height, slope, flow, hollows or a mask with one of 40 ramps | `surface.py`, `ramps.json` |
| `layerYL` | puts one colour over another by altitude and slope, 8 blend modes | `surface.py` |
| `weatherYL`, `carryYL` | dirt, worn edges and streaks; colours carried by water | `surface.py` |
| `rangeYL` | mask by altitude, slope and direction | `surface.py` |
| `erodeYL` | connected valleys at several scales, with deposition | `erosion.py` |
| `snowfieldYL` | snow line, avalanches, melting, wind | `erosion.py` |
| `tapYL` | flow, wear, deposits, snow or slip of the simulation above, without running it again | `memo.py` |
| `levelsYL`, `mergeYL`, `cellsYL` | range and curve, nine ways to combine, cells | `heights.py` |

The ramps were measured by `scripts/make_ramps.py` on Sentinel-2 cloudless 2016 (EOX, CC BY 4.0); the credit is shown in
the picker and goes with the project. They were not taken from another tool.

These are numerical models tuned for looks, not a prediction of a real place.
