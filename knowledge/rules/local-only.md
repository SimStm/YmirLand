---
type: Playbook
title: Local only, private by default
description: The server listens on 127.0.0.1 only and network access is limited to explicit requests.
tags: [agents, rules, security, privacy]
---

# Local only, private by default

- Do keep the page server on 127.0.0.1 with the Host / Origin checks in `server.py`; never bind to another interface.
- Do keep the MCP server over HTTP on 127.0.0.1 by default; any other host requires a bearer token
  (`knowledge/product/mcp.md`).
- Calling another Forge app runs it as a local program (`interop.md`); that is not network use.
- Keep procedural work offline. User requests may send public searches to Nominatim, tile indices to AWS/EOX, bounding boxes to USGS 3DEP, NAIP, AHN and Luchtfoto/PDOK, IGN/Géoplateforme, Geobasis NRW (relief and aerial photos) Bavaria (DGM1 tiles and aerial photos) and GeoSampa of the city of São Paulo (aerial photos) (keyless, only when chosen as Elevation or Imagery), bounds to Overpass (or the OSM API as a fallback), PMTiles byte ranges to Overture Maps (keyless, only with Buildings = OpenStreetMap + Overture), GeoParquet ranges and the STAC index of Overture Maps (keyless, only with Overture among the sources of Roads and buildings: as the main source, or as the fallback, the default, when OpenStreetMap fails; DuckDB downloads its signed httpfs extension once from extensions.duckdb.org into `<app folder>/cache/duckdb`), header and block ranges of the Copernicus DEM buckets on AWS (keyless, with Elevation = Copernicus or as the default fallback of Elevation), bounds to Earth Search and block ranges of the `sentinel-cogs` bucket on AWS (keyless, with Imagery = Sentinel-2 · AWS or as the default fallback of Imagery), tile indices or boxes to the services the user added (`custom_sources.py`) and explicit feedback to Forge. Keyed providers (MapTiler,
  OpenTopography, OpenRouter) are opt-in: only with a key the user saved, only on a user request. Document providers in About.
- An address the user writes is requested only through `custom_sources.guarded_open`, which refuses this computer and the
  local network at connection time, redirects included. A person adds it and confirms its terms; MCP and other apps cannot.
  Do not ship presets for services whose terms forbid exporting (Google Maps, Mapbox, HERE).
- Do keep API keys sealed (`ymirland/keys.py`: DPAPI on Windows) and out of every answer, log, cache name and error;
  features return a masked hint only.
- Do not add analytics, telemetry, auto-update checks or remote fonts and scripts.
- Do not let a request path leave the app folder (plus `--allow` folders for MCP) or `web/dist`.
- Do not call real external services in tests; use a local fake.
