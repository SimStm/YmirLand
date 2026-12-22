# Heights from the footprint for untagged buildings

Buildings with neither `height` nor `building:levels` used fixed defaults by use: 9 m for `building=yes`. Footprints
traced from imagery (Google, Microsoft, through Overture) never carry a height, so a neighbourhood of single-storey
houses came out as three-storey boxes.

`city.building(tags, area)` now guesses floors from the footprint for generic uses (`yes`, `residential`, `house`,
`detached`, `semidetached_house`, `terrace`, `bungalow`): one floor under 150 m², two under 400 m², three under
1,200 m², otherwise four. House types stop at two floors. The height is 3 m per floor plus any roof height, and
`height_source` is `footprint`. Typed uses (apartments, industrial, garage…) and buildings without a footprint keep the
old defaults. Tagged heights and levels always win.

## Checks

- `tests/test_city.py::test_untagged_heights_follow_the_footprint`. pytest: 323 passed.
- Goiânia block with Overture (`real_grid.py -16.7030 -49.3230 -16.6990 -49.318822 --overture --kits`): 166
  single-storey, 67 two-storey and 9 three-storey buildings instead of 242 at 9 m. `YMIR_REAL_PASS 242 buildings, 24 road
  splines`. Render: `out/RealGrid/RealCity.png`.
- `CityGridCheck`: `YMIR_CITY_PASS`.
