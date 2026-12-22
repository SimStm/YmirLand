# Build memory estimates and measurements

Run python scripts/build_memory.py from the repository root for a fresh out/build-memory.json. Run python -m pytest tests/test_history.py for saved options, queue snapshots, bypass, switches, resolution and failures. Run node scripts/docs_screenshots.mjs --interaction to check the inspector and all three reports.

The included [Windows measurements](measurements.json) cover 22 local exports. The model was adjusted using the first 16 cases. The last six use polar textures, mixed-resolution relief and snow masks. Mean absolute percentage error was 4.1% across all 22 and 6.7% across the last six, with a worst observed absolute error of 15.7%. These are sample results. Embedded files, unusually large graphs, different Python builds and host platforms may change the error. See knowledge/product/file-format.md for the measurement scope.

Windows counter layout follows [PROCESS_MEMORY_COUNTERS](https://learn.microsoft.com/en-us/windows/win32/api/psapi/ns-psapi-process_memory_counters).
