# Facades for untyped buildings, concrete pavements (Unity)

- 93% of the rendered buildings in the San Francisco test are only `building=yes`, so nearly all used the generic grey
  kit. `Facades.Guess` picks a style from size: up to 250 m2 and 4 floors `house`, up to 1,500 m2
  `residential_lowrise`, 7 floors or more `residential_tower`, larger low buildings stay generic. Building parts and
  mapped types are not guessed.
- Guessed buildings get one of six wall colours from a hash of the id (half of the low-rise and tower blocks keep the
  kit's own finish). `building:colour` and `building:material` still win.
- `terrace`, `semidetached_house`, `bungalow` and `cabin` use the house kit.
- Footways, pedestrian areas and steps with no surface, `paved`, `concrete` or `paving_stones` use `trim_concrete`
  instead of asphalt, darkened because the facade trim is near white.
- Optional, off by default: **Tools > YmirLand > Pitched Roofs on Untagged Houses** puts gables on houses (up to
  250 m2 and 4 floors) whose roof the map does not describe. `city.json` gained `roof_source` (`tag` or `none`), and
  small untagged roofs now carry their `roof_frame`. Older files have no `roof_source` and stay flat.
- This is a guess about looks, made at import. `city.json` keeps the source values. Unreal and Godot do not have it.

## Checks

- Unity, San Francisco 1.4 km: `YMIR_REAL_PASS 3746 buildings, 1302 road splines`; styles: 3270 house, 446
  residential_lowrise, 20 generic, 10 commercial_mixed. Untagged footways are checked to be concrete. Renders looked at.
- Same area with the option on (`YMIR_PITCHED=1`): 2559 gables; off: 0.
- `tests/test_city.py::test_untagged_small_roofs_keep_a_frame`.
- Synthetic city: `YMIR_CITY_PASS`.
