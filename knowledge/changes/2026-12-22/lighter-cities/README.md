# Lighter city imports in Unity

Modular buildings for 2 km of São Paulo (9,272 buildings, 750,000 wall modules) took 12 minutes and wrote a 25 GB file.

- `Meshes.asset` is binary even in projects that save assets as text (the Unity default): its main object is now
  `CityMeshes`, marked `PreferBinarySerialization`.
- Facade meshes use 32 bytes per vertex instead of 48, and 16-bit indices when they fit.
- `FacadeBudget.cs` drops what nobody sees: the back and hidden sides of each module, and the windows of walls that
  touch a neighbour, up to its roof.
- Window frames and sills stay on the three storeys nearest the street; higher ones, and walls less than 3 m from a
  neighbour, use the kit's simple window (LOD 1). **Tools > YmirLand > Full Facade Detail** keeps frames everywhere.
- Tinted finishes share the textures of their plain finish instead of copying and importing them per colour.
- Materials become assets together at the end. Creating one halfway made Unity look through every mesh made so far.

Distant buildings got their own level of detail in [building-lods](../building-lods/README.md).

## Checks

- São Paulo (Sumaré/Pacaembu, 9,272 buildings, 940 roads, 4,012 trees) in Unity 6000.6.10f1: `RealGridCheck` passes.
  `Meshes.asset` went from 25.1 GB to 2.4 GB.
- Seconds are indicative only: other programs kept the processor near 100% in some runs. Making the buildings took 724 s
  before and 340 s in the final run (104 s and 84 s in runs with a freer machine). Saving and reopening ranged from 36 to 345 s,
  too noisy to claim a gain. Roads ranged from 13 to 118 s with unchanged code.
- Renders compared by eye: the city looks the same from the air. Close up, windows above the third storey have no frame.
- Synthetic city: all checks pass (entrances, roofs, night windows, finishes, trees). Whole Python suite: 553 passed.
- `RealGridCheck` logs the seconds of each step (`YMIR_REAL_TIMES`). A building walled in by neighbours may keep only its
  door, so the check for a recess behind the glass accepts that.
