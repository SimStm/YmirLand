# Hydraulic checkpoints

YL-022 adds persistent fluid snapshots, portable phase replay and inspector controls for seven operators. Existing graphs start without history. The local cache retains up to 512 MiB with best-effort eviction. Older editors may ignore history.

Run `python -m pytest tests/test_checkpoints.py` to compare saved and replayed grids with continuous simulation. Build web and run `node scripts/docs_screenshots.mjs --erosion` to exercise save, reopen, continue, revert and reset. See the two screenshots in the nodes tutorial.
