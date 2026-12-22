# Optional keyed sources and the API key manager

Real-map extracts stay keyless by default. Users may add keys for three optional providers:

- **MapTiler**: Terrain-RGB elevation (512 px WebP, area-averaged to the 256-sample grid) and Satellite imagery.
- **OpenTopography**: Copernicus GLO-30 DEM as a GeoTIFF in EPSG:4326. It is resampled bilinearly (pixel-is-area) into
  the same Web Mercator frame, so imagery, `city.json` and `frame_id` stay aligned.
- **OpenRouter**: `generate_texture` (`ymirland/ai_textures.py`) calls `POST /api/v1/images` (default model
  google/gemini-3.1-flash-image). It cross-fades the result with a half-tile roll to make it seamless, derives a
  wrapping normal map from luminance and writes `textures/<name>/albedo.png`, `normal.png` and `source.json`. The
  source file has no key. Tested with a local fake only; a real call is billed.

`ymirland/keys.py` seals keys with Windows DPAPI (CurrentUser, no UI) in `config/keys.json`. Other systems use a 0600
file. `YMIRLAND_KEY_<PROVIDER>` overrides a saved key and is never written. `list_keys`, `save_key`, `test_key` and
`delete_key` return a masked hint (`••••` plus the last four characters), the source and the last test. They never
return the key. `save_key` checks the key with the provider first, and a refused key (HTTP 401/403) is not saved. An
unreachable provider saves the key with the `error` status. `geography.fetch` leaves the key out of cache names and
error messages.

`extract_area` gains `elevation` (terrarium | maptiler | opentopography), `imagery` (eox | maptiler) and
`imagery_detail` (0–3). Imagery detail fetches deeper zooms, so the texture side is up to 8× the height grid. The limit
is 64 image tiles per extract. `metadata.sources` and `metadata.credits` follow the chosen providers.

Preferences gained an **API keys** tab. The Real map panel offers a keyed source only when its key is present and
not refused.

## Checks

- `pytest`: 310 passed. `tests/test_keys.py` covers sealing, masking, refusal, the environment override, probes
  against a local fake, Terrain-RGB decoding, GeoTIFF georeferencing and resampling, and an extract with keyed sources
  and 2× imagery.
- `npm run build` and `npm test` (21) pass. `scripts/docs_reference.py` regenerated the CLI and MCP pages.
- `node scripts/docs_screenshots.mjs --only prefs-keys` uses a placeholder key from the environment.
- These checks made no real provider calls and used no real key.
