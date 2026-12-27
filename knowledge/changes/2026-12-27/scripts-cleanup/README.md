---
type: Change
title: "Old check scripts moved out"
description: "Manual measurements and Unity fixtures from early development left scripts/."
tags: [scripts, repository]
---

# Old check scripts moved out

- Removed from `scripts/`: `build_memory.py`, `measure_tiles.py`, `check_mesh.py`, `city_grid.py`, `unity_grid.py`, `world_grid.py`, `CityGridCheck.cs`, `UnityGridCheck.cs` and `WorldGridCheck.cs`. No test, workflow, documentation page or other script used them.
- They are kept outside this repository, with the other development notes. Older change bundles still name them as the checks that were run at the time.
- `scripts/real_grid.py` with `RealGridCheck.cs` stays: it imports a real place into Unity. `scripts/city_fixture.py` stays too: `scripts/docs_screenshots.mjs --city` uses it.
