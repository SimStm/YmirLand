# Roads by Arcade Road Builder when it is installed

Owner's decision (2026-12-22): with the Arcade Road Builder (ARB) asset in the Unity project, its network takes the
roads of `city.json`; without it, the package keeps drawing its own splines. A simplified ARB shipped with YmirLand is
planned for later and is not part of this change.

## What changed

- `engine/unity/Editor/ArcadeRoads.cs`: finds three public static methods of ARB by reflection (`ARBMap.Read`,
  `ARBDefaults.CreateNetwork`, `ARBImportWindow.Import`). The asset lives in `Assets`, not in a package, so neither a
  reference nor a version define can be used. If one of them is missing or has another signature, ARB counts as absent.
- `CityImporter.Import(path, grid, roads: true)` returns the network. `TerrainGrid.roadNetwork` keeps it: while it
  exists, our own levelling under roads stays off and a second import is refused.
- Only the selected grid counts: other terrains are disabled during the call, because ARB takes the corner of all the
  active ones. Areas that are not square stretch the road points as the buildings already do.
- The terrain is part of the undo step. ARB before bf64ca2 did not give the relief back when the whole network
  went at once.
- Menu options for this Editor session: Use Arcade Road Builder (on), Footways in Arcade Road Builder (on).

ARB is closed source. Never copy it into this repository or the installer.

## Checks

Unity 6000.6, ARB working copy of 2026-12-22, areas exported by YmirLand. Order: terrain, roads, buildings, trees.

| Area | Roads | Junctions | Invalid | Import of the roads |
| --- | --- | --- | --- | --- |
| Rural, 4 km | 242 | 208 | 0 | 3 s |
| Ouro Preto, 2 km | 380 | 255 | 0 | 3 s |
| Highway interchange, 3.3 km | 719 | 621 | 0 | 7 s |
| Central São Paulo, 2 km | 1,455 | 545 | 0 | 11 s |
| Curitiba, 5 km | 4,423 | 2,691 | 0 | 48 s |

- With footways (ARB bf64ca2): Ouro Preto 0 of 367 invalid, central São Paulo 0 of 811. The table is without them.
- Deleting the network by hand (ARB bf64ca2): relief back, 0 m left.
- Undo: terrain back to the measured heights (0 m left after moving up to 23 m). Option off: the YmirLand roads and
  levelling come back.
- Without ARB: the synthetic city check passes unchanged.
- URP 17.6: ARB shaders draw, checked by eye. Not run in HDRP, which ARB does not support.
- A map with half the depth in the file lands on the same place as the square one.
