# Map tiles and project pictures (server)

- `GET /api/map`: Sentinel-2 world tiles (EOX, no key) through the download cache, so the page can offer a map to choose
  an area on before importing. Real detail ends near zoom 14: streets are not readable, and there are no place names.
- `POST` / `GET /api/thumbnail`: the page saves a picture of a project; the server keeps `thumbnail.jpg` (at most
  480×270) in its folder. `list_projects` reports it.
- Contract: `knowledge/product/server.md`. The page does not use them yet; they are for the redesign.

## Checks

- `tests/test_server.py` (no network); whole suite 436 passed. One live tile over HTTP.
