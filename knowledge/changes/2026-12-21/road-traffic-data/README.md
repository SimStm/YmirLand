# Direction, lanes, speed and traffic points in city.json

- `roads` gain `name`, `ref`, `oneway` (1, -1, 0), `roundabout`, `lanes`, `lanes_forward`, `lanes_backward` and
  `maxspeed_kmh`; the new `road_points` list holds traffic signals, crossings, stop and give-way signs, mini roundabouts
  and turning circles. The format stays version 1: fields are only added. Meaning of each one: `knowledge/product/city.md`.
- Unknown is 0 or empty, never a guess.
- Overture: direction from `access_restrictions`, speed from `speed_limits`; segments are also cut where those change.
  It has no lane counts, and extracts from it have no `road_points` and no roundabouts. The cached columns changed, so
  areas cached before are read again once.
- The importers do not use these fields yet. They are meant for the separate Unity road asset.

## Checks

- `tests/test_city.py`, `tests/test_overture_query.py` (no network); whole suite 427 passed.
- São Paulo 2 km, streets for cars, share of the 79.2 km: one-way 51.7 % (OSM) and 50.6 % (Overture); speed 19.1 % and
  lanes 40.2 % / none. Both sources give the same heading in 643 of 645 cells of 60 m. OSM: 74 signals, 517 crossings.
