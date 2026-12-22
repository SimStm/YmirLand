# Parallel tile downloads

- `geography.fetch` held one global lock for the whole request, so every download ran one after another, even across
  server threads. The lock now guards only the cache entry (one lock per URL: the same file is never downloaded twice at
  once), cache files are written to a `.part` file and renamed, and Nominatim and Overpass still take one request at a
  time (`POLITE`), as their usage policies ask.
- `geography.parallel(fn, items)`: up to 6 downloads at once, results in order, first error raised. Used for the
  Bavarian DGM1 tiles, the WMS aerial photos (with their masks and Sentinel-2 fill), Terrarium / MapTiler elevation tiles
  and EOX / MapTiler imagery tiles.

## Checks

- `tests/test_keys.py::test_fetch_downloads_tiles_in_parallel_but_polite_hosts_one_at_a_time` (fake `urlopen`: tiles
  overlap, repeats come from the cache, Overpass peaks at one request, no `.part` left). pytest: 341 passed.
- Real, cold cache, Zugspitze (47.416, 10.978 to 47.426, 10.993): DGM1 Bayern z16 + Bayern DOP ×4 went from 79.5 s to
  21.1 s, same heights (2170.5–2961.6 m); Terrarium z15 + EOX ×4 takes 5.3 s.
