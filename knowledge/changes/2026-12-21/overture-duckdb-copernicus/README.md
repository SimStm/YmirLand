# Overture vectors without Overpass (DuckDB) and Copernicus DEM from AWS

Two keyless sources, both kept in the app's download cache. Defaults are unchanged.

> The `vector_source` option below was replaced the same day by the ordered list `vector_sources`
> ([vector-fallbacks](../vector-fallbacks/README.md)).

## Vectors (`extract_area` `vector_source`: `osm` (default), `auto`, `overture`)

- `ymirland/overture_query.py` queries the public Overture GeoParquet with DuckDB (new runtime dependency, MIT):
  buildings, building parts, transportation segments, water, land and land use, shaped as Overpass-like elements with
  OSM tags, so `city.py` and the engines are unchanged. Segments are cut where bridge, tunnel, level, width or surface
  change. Base theme features keep their `source_tags` (the OSM tags).
- Release from the STAC catalog; its `collections.parquet` index picks the one or two files per type that meet the area.
- Cached per release, type and box in `cache/geography`; the same area needs no network for 30 days. A failed type
  stores nothing.
- `auto` is Overture first with Overpass / OSM API in reserve; a result never mixes sources.
- DuckDB downloads its `httpfs` extension once (about 28 MB) into `<app folder>/cache/duckdb`.

## Elevation (`elevation=copernicus`, zoom up to 14)

- `ymirland/copernicus.py`: a COG range reader (header, internal blocks, overviews, floating point predictor) for
  `copernicus-dem-30m`, with GLO-90 where 30 m is not released, 0 over the ocean, bicubic resampling, and the licence
  notices in the metadata and on the view. Surface model.
- `ymirland/region_cache.py`: cache entries for ranges and query results, same folder, cap, lock and atomic write.

## Also

- The building PMTiles reader now caches in `cache/geography` (it was outside the 2 GB cap).
- The on-view credit lines name Copernicus DEM when its relief is shown (they were fixed to Mapzen).

## Measured (São Paulo, Sumaré/Pacaembu, -23.550,-46.680 to -23.532,-46.660, release 2026-12-16.0, empty cache)

| Buildings only | Time | Downloaded |
| --- | --- | --- |
| PMTiles reader (`overture.py`) | 23.3 s | 4.1 MB, 8 requests |
| DuckDB with the STAC index | 7.2 s | 8.3 MB, plus the extension once |
| DuckDB over a glob of the theme | 87 s | 534 MB, 1,049 requests |

All six types: 14 to 18 s, 2.4 MB kept in the cache; again in 0.6 s with no network. Desktop build: 78 → 114 MB
(`_duckdb` 37 MB, 13 MB deflated); the frozen CLI was checked with an empty app folder.

| Same box | Overpass | Overture |
| --- | --- | --- |
| Buildings (rendered) / parts | 9,237 / 39 | 9,800 / 39 |
| Road length | 96.7 km | 96.6 km |
| Road names | 207 | 209 (1 OSM name missing) |
| Bridges / mapped trees | 7 / 10 | 7 / 10 |
| Height, roof shape, roof colour on buildings | 8,718 / 23 / 55 | 8,727 / 23 / 55 |
| Lanes | on 32% of road length | none (width differs by 1 m or more on 10.5% of it) |

Overture also has no `barrier` ways (the city model does not read them). `tree_row` was not present in this box.
Overpass took 49 s for the vectors in one try.

Copernicus vs Terrarium at zoom 14: 733.0–822.2 m vs 738.6–835.0 m, mean difference -5.7 m, RMSE 8.1 m, correlation
0.956; 2.6 MB and 3 s, then 0.05 s from the cache. The reader matches the file decoded whole (error 0).

## Checks

`tests/test_overture_query.py` (7) and `tests/test_copernicus.py` (9) use GeoParquet and COG files built locally.
Images in `out/overture-copernicus/` (not committed). Not run in Unity.
