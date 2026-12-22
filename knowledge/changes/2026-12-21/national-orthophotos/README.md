# Keyless national aerial photos

- `geography.ORTHO` holds the keyless aerial photo sources: NAIP (moved from its own branch), PDOK Luchtfoto
  (`Actueel_orthoHR`, CC BY 4.0), IGN BD ORTHO (`HR.ORTHOIMAGERY.ORTHOPHOTOS`, Licence Ouverte 2.0) and NRW DOP
  (`nw_dop_rgb`, dl-de/zero-2-0). Each is one Web Mercator request per elevation tile (WMS 1.3.0 GetMap in EPSG:3857
  for the three WMS). Image zoom up to 19. A tile with a flat colour (standard deviation below 2) counts as outside
  coverage; all flat stops with the source's coverage message.
- `fetch` also retries TLS errors (`ssl.SSLError`, such as an EOF in the handshake), seen once on the Géoplateforme.
- API enum, Editor options, About, `local-only.md`, guide section 34.

## Checks

- `tests/test_keys.py::test_wms_orthophotos_without_a_key` (three sources; flat image outside) and
  `test_fetch_retries_a_broken_tls_handshake`. pytest: 336 passed. Web build and tests and `docs_reference.py --check` pass.
- Real probes, 300 m boxes at 512 px (about 0.6 m per pixel): PDOK Maastricht 1.2 s, IGN Chamonix (after one TLS EOF),
  NRW Drachenfels 2.1 s; houses, cars, single trees visible (`out/usgs-probe/ortho-all.jpg`).
- Unity, Drachenfels 1.1 km, DGM1 z16 + NRW DOP x4, terrain 1025 (`real_grid.py 50.6600 7.2050 50.6700 7.2208 --zoom 16
  --elevation nrw --imagery nrw_dop --detail 2 --size 1025 --kits`): `YMIR_REAL_PASS 116 buildings, 342 road splines,
  621 trees on 4 terrains`. The forest canopy, rock faces, vineyards and fields now come from the photo.
