# Continuous world cells

YL-014 adds integer cell addressing and explicit Unity grid joining. Direct Ridges and Noise outputs share a global lattice and elevation scale. Local simulation and region cropping remain independent.

Run `python -m pytest tests/test_world.py` and after building web run `node scripts/docs_screenshots.mjs --world`. Run `python scripts/world_grid.py` to prepare the isolated project in out/WorldGrid/Check. Only use that scratch project for Unity -batchmode -executeMethod WorldGridCheck.Run -quit. It replaces WorldCheck.unity there. With graphics on, copy out/WorldGrid/World.png to out/visual/worldUnity.png for the gallery.

Unity 6000.6.10f1 passed both headless and graphics runs. The fixture places three cells near indices 999999 and -999999. It rejects duplicate addresses, verifies 12 Terrains and 1028 height comparisons on shared edges, saves and reopens the scene and repeats the checks. Local logs are world.log and world-render.log under out/WorldGrid. No runtime streaming or automatic origin shifts.
