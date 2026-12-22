# Grid lighting and erosion materials

The preview samples object normals and horizon visibility independently of mesh density. The alluvial preset combines hydraulic height with normalized transport masks. Identical single-pass branches up to 1025 samples share the last solve. Wear and deposits replay saved phases because fluid checkpoints omit the exchange history.

Run pytest on tests/test_shading.py and tests/test_alluvial.py. Capture with node scripts/docs_screenshots.mjs --lighting and --materials separately. Run python scripts/unity_grid.py --alluvial and UnityGridCheck.Run in out/AlluvialGrid/Check. The native check verifies height and colour seams after reload, not matching scene illumination.

Broad erosion uses the first phase at quarter resolution. Only the interpolated delta modifies the fine bed. Run node scripts/docs_screenshots.mjs --erosion --broad and --materials separately to check the slider and branch synchronization.
