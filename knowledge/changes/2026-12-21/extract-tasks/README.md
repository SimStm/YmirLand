# Progress, cancel and source coverage for area extracts

- `ymirland/tasks.py`: a long feature reports its stage through `ctx.task` and stops at its next check when cancelled.
  `extract_area` is the first one (`cancellable=True`): elevation, imagery, vectors, city, package. Tile stages count
  their tiles; elevation read as one file, vectors and city have no count (`total` 0).
- The page names a call with the `X-Task` header, reads `GET /api/task` and cancels with `POST /api/task/cancel`
  (`knowledge/product/server.md`). These are routes, not features: a CLI run is its own process and stops with Ctrl+C.
- A cancel answers the page at once. A download already waiting on a slow server ends in the background.
- `area_sources` (page, CLI, MCP): every elevation and image source with `possible`, `worldwide`, `max_zoom`,
  `needs_key` and `key_saved`. `possible: false` is certain; `true` only means the area touches the box of the country
  or state. It uses no network.
- The page does not use any of this yet: it is for the redesigned real-map section.

## Checks

- `tests/test_tasks.py`, `tests/test_server.py` (no network); whole suite 434 passed.
- Live run over HTTP, São Paulo, empty cache: elevation, imagery, vectors reported in order; cancel during the Overture
  query answered 409; the next extract with Overpass ran to the end (43.7 s, 42 s of them waiting for Overpass).
