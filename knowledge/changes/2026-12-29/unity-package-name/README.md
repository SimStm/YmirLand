---
type: Change
title: Unity package name and folder
description: The package is br.dev.sims.ymirland.importer, installs from GitHub, and writes in Assets/SIMSDEV/YmirLand.
tags: [change, unity]
---

# Unity package name and folder

- **Name.** `com.simsdev.ymirland` became `br.dev.sims.ymirland.importer`: packages of these apps are called `br.dev.sims.<app>.<asset>`.
- **Install.** `https://github.com/SimStm/YmirLand.git?path=/engine/unity` in the Package Manager, with `#vX.Y.Z` to stay on a version. The export still brings `unity/Package`.
- **Coming from 1.1.0.** Unity sees two packages, so the old one has to go first. File GUIDs, assemblies and shader names did not change: scenes, materials and scripts keep working.
- **Folder.** `Places.Output` is `Assets/SIMSDEV/YmirLand`; imports go to `Terrain`, `Roads` and `City` in it, numbered when the name is taken. Before, each import made a folder at the top of `Assets`. Old ones stay where they are.
- `Places.Package` asks Unity where the package is, instead of writing its path: a renamed or copied package finds its textures and modules.
- An own kit of modules goes in `Assets/SIMSDEV/YmirLand/Kit`; `Assets/YmirLandKit` is still read.

## Checks

- The package and its tests compile with the compiler of Unity 6000.6.
- `PlacesTests.cs` (the package finds its files, and every import gets a folder of its own) and the install from GitHub: not run in the Editor yet.
