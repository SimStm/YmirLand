# Connected Unity terrain tiles

Export tiles independently of the other engine targets. The MIT package in engine/unity includes a menu importer and a runtime grid component. Each import creates fresh terrain, texture and layer assets. No changes to existing Terrains.

Run python -m pytest tests/test_tiles.py. Run python scripts/unity_grid.py to create an isolated test project in out/UnityGrid/Check and extract the example in out/UnityGrid/Fixture. Use --tarball to validate the UPM archive instead of the extracted package. Use this scratch project only. The test replaces its Grid.unity scene. Launch the Unity editor with -batchmode -projectPath pointing at the check project, -executeMethod UnityGridCheck.Run -quit and a log path. Look for YMIR_GRID_PASS and a successful process exit. With graphics enabled Grid.png and Split.png are created beside the project. Split is an unsaved diagnostic view.

Unity 6000.6.10f1 verified a 4 × 4 import in batch mode, including a scene save and reload. The test checks neighbor identity, positions, resolution, north orientation, height and texture seams, colliders, layer coverage and persistent alpha map subassets. Save TerrainData before assigning layers to preserve the alpha maps on reload. Remaining limits include one baked colour layer per tile, a full-grid evaluation before splitting and no in-place refresh.
