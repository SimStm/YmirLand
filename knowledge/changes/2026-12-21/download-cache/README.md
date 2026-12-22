# Bounded download cache

- `<home>/cache/geography/` was never pruned, and 1 m relief tiles (4–24 MB) and ×8 aerial photos fill it fast.
  `geography.CACHE_LIMIT` (2 GB): every 64 MB written (`PRUNE_EVERY`), `prune_cache` deletes the oldest files until 90%
  of the limit remains. In-progress `.part` files are never counted or removed; a reader whose file was just pruned
  treats it as a miss.
- Feature `geography_cache` (CLI `geography-cache [--clear]`, MCP, page): files, bytes and the limit; `clear` empties
  it. Preferences ▸ App folder ▸ **Download cache** shows `files · size / 2048 MB` with **Clear cache**.
- Docs: `knowledge/product/app-folder.md` (Download cache), user guide app folder (both languages), regenerated
  reference.

## Checks

- `tests/test_keys.py::test_geography_cache_is_pruned_oldest_first` (oldest first to 90%, `.part` kept, fetch prunes
  past `PRUNE_EVERY`, the feature reports and clears). pytest: 342 passed. Web build OK, web tests 21 passed,
  `docs_reference.py --check` OK.
- UI smoke test: Preferences ▸ App folder shows `0 · 0.0 MB / 2048 MB` (new check). Real cache after the Zugspitze run:
  99 files, 22 MB.
