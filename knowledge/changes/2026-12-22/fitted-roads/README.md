# Guessed road widths respect the buildings

Few streets carry a width tag, so most widths are guessed from the lanes or the class. In real cities that put asphalt
under house fronts. `fit_widths` in `ymirland/city.py` narrows a guessed road where a building stands closer: half a
metre is left at the wall, and never less than 65 % of the guess. Tagged widths, bridges, tunnels, buildings raised 4 m
or more, and buildings at the end of a road are left alone. `width_source` becomes `buildings`.

Extract an area again to update an existing city.json.

## Checks

Buildings with asphalt over their footprint, streets only, same maps before and after:

| Area | Before | After |
| --- | --- | --- |
| Ouro Preto | 84 | 44 |
| Highway interchange | 832 | 198 |
| Central São Paulo | 144 | 69 |
| Curitiba | 369 | 163 |

The rest stands closer to the line than the narrowest width allows, which is how the map draws it. Roads drawn through a
building (170 in the four areas) are not changed.
