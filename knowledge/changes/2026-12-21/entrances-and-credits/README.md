# Faster entrances, real source credits

- `city.entrances` asked the street index once per wall and measured each pair in Python, which dominated an extraction
  from cache. It now queries and measures in batches with NumPy.
- The view, the photo and the exported picture always credited Sentinel-2 and Mapzen, whatever was used (only
  Copernicus had its own text). `web/src/credits.ts` reads the credits the sources returned, without links, balanced
  over the two lines there is room for.
- `scripts/real_grid.py --vector-source osm|auto|overture`.

## Checks

- Sao Paulo 2 km (9258 buildings, 950 roads): 25.6 s -> 2.5 s, same edge and street for every building.
- `web/tests/credits.test.ts`; web tests 24 passed, build OK, UI smoke test OK, pytest 424 passed.
