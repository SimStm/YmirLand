# Hybrid Unity exports

Use python -m pytest tests/test_tiles.py for the reference comparison and border checks, python scripts/measure_tiles.py for cold worker measurements and python scripts/unity_grid.py --refine to prepare the 4097 example. Use the [Unity procedure](../unity-tiles/README.md) for import and scene reload. Check for 4097 samples per side in the Unity log. The full 32769 option is a configuration limit and has no native validation.

The global graph keeps its base resolution. The independent stage adds optional detail and interpolates colour in global coordinates. One tile and a strip of scratch arrays are resident at a time in addition to the base data. Memory in the receiving engine can still grow with the entire grid.

[Measured export peaks](measurements.json) with a 513-sample source and 1025 samples per tile were 64.8 MiB at 4097 and 64.5 MiB at 8193. The Unity 6.6 test used the 4097 package.
