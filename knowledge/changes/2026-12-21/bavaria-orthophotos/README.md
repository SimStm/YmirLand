# Bavarian aerial photos, and Sentinel-2 past any photo border

- New imagery source `bavaria_dop`: DOP40 (40 cm digital orthophotos, CC BY 4.0, Bayerische Vermessungsverwaltung) from
  the open-data WMS `geoservices.bayern.de/od/wms/dop/v1/dop40`, layer `by_dop40c`, EPSG:3857, no key. Image zoom up to
  19. Pairs with DGM1 Bayern.
- Border fill for every WMS photo source (PDOK, IGN, NRW, Bavaria): outside their coverage the services paint pure white
  or black, which snow and white roofs can also be. When more than 0.5% of a tile is pure white/black, YmirLand asks the
  same WMS for a 128 px `image/png` with `TRANSPARENT=TRUE`; alpha 0 marks the outside. The coarse mask finds the
  border band, and inside it each photo pixel that is not near-white/black stays, so the edge follows the photo
  without a white fringe. The outside comes from Sentinel-2 (`geography.eox_tile`, children down to EOX zoom 17), which
  is then credited after the photo source. Fully empty tiles are filled the same way; an area with no photo at all
  still stops with "… covers … only".
- `_wms(...)` takes `mask=True`. API enum and text, Editor option **Bayern DOP · Bavaria, aerial**, About,
  `local-only.md`, guide section 34 (now "… and Germany", with the border paragraph), roadmap.

## Checks

- `tests/test_keys.py::test_orthophoto_border_filled_from_sentinel` (fake WMS half outside, fake mask and EOX).
  pytest: 339 passed. Web build OK, web tests 21 passed, `docs_reference.py --check` OK.
- Real probe, Zugspitze (47.416, 10.978 to 47.426, 10.993), zoom 16, detail ×4: 2756 px photo in 80 s. The service
  answers Salzburg (outside) with a flat white image and the mask PNG with alpha 0 on 24.6% of the summit tile (25.2%
  of its pixels are pure white). Snow fields inside Bavaria stay; the Austrian side comes from Sentinel-2
  (`out/dop-probe/`).
- Unity, Zugspitze with DGM1 Bayern and Bayern DOP ×4, terrain 1025: `YMIR_REAL_PASS 22 buildings, 29 road splines,
  0 trees, 22 glazed buildings on 4 terrains`. The photo shows snow, rock bands and the gullies on the relief.
