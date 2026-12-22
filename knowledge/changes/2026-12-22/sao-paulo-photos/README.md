# São Paulo aerial photo, roofs without shade

São Paulo only had Sentinel-2 (10 m), so no real roof colours and no trees from the photo.

- `imagery` gains `geosampa`: the city's 2020 orthophoto (`ORTO_RGB_2020`, WMS, no key, image zoom up to 19). It covers
  the municipality only; Sentinel-2 fills in past the border. `area_sources` reports it inside the city's box.
- The licence is CC BY-SA 4.0 (attribution and **share alike**), from the city's page on GeoSampa data:
  <https://prefeitura.sp.gov.br/web/licenciamento/w/licen%C3%A7a-para-uso-de-dados-do-geosampa>. It speaks of GeoSampa
  data in general and does not name the orthophoto. The option text and the guide state it.
- `roof_photo` now uses only sunlit pixels without foliage. Towers there shade whole blocks, and those roofs came out
  nearly black or green. A roof with less than a quarter of such pixels gets no colour, and the Unity importer picks one
  of its quiet tones. "Shade" is under half the brightness of the photo's 75th percentile, at most 70 of 255.
- A sharp photo of a dense city passed the 6,000,000 characters a graph image may have (7.9 million for 3,664 px), and
  the graph was refused as invalid. `photo_text` lowers the JPEG quality first, then the size.
- `city.json` `attribution` lists every source. It repeated OpenStreetMap and left out the photo.

No elevation raster was found at GeoSampa, so the relief there stays with a world source.

## Checks

- Whole test suite, offline; new tests for shade and trees over roofs, the photo size limit, coverage and credits.
- Sumaré/Pacaembu, 2 km, image zoom 18: 7,663 of 9,292 buildings with a colour from the photo (9,148 before, about
  1,500 of them only shade or leaves). San Francisco: 3,689 of 3,715 (3,696 before). Overlays looked at.
- 4,000 trees from the photo, which is the limit, against about 10 mapped. No ground truth there, so not measured.
- Unity 6000.6, Built-in pipeline: 9,272 buildings, 940 roads and 4,012 trees passed after reload; renders looked at.
  The import and check took about 16 minutes. Frame rate not measured.
