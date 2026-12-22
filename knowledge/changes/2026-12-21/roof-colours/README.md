# Roof colours

Every flat roof used to have the same pale tone in Unity.

- `city.json` buildings gain `roof_photo` ("#rrggbb"): the median colour of the aerial photo inside the footprint, at
  least 12 pixels. Only high-resolution photo sources (`geography.ORTHO`) fill it, and only when the map has no
  `roof_color`. Sentinel-2 (10 m) is too coarse. The format stays version 1.
- Unity tints the roof with `roof_color`, else with `roof_photo`. Haze and sky light give grey roofs a blue cast, so weak
  colours become grey and strong ones are softened; brightness goes in steps of a tenth to keep the material count low.
- Flat gravel roofs with neither colour nor material get one of six quiet tones by a hash of the id: stable, but not the
  real colour.
- Unreal and Godot do not read `roof_photo` yet.

## Checks

- `tests/test_city.py::test_roof_colours_from_an_aerial_photo`; whole suite passed (441).
- Unity 6000.6 real areas, renders compared with the previous ones: San Francisco with NAIP (3,723 of 3,746 buildings
  coloured from the photo) and São Paulo without a photo (9,237 buildings, tones by id). Synthetic city passed.
- The first Unity run was invalid: the fixture script failed and Unity checked an older area. Fixed in
  `scripts/real_grid.py` and `scripts/city_grid.py`.
