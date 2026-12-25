---
type: Change
title: Sidewalks, street objects and the look of the country with Arcade Road Builder
description: Imports through Arcade Road Builder use its settings object, so streets get sidewalks, lamps, traffic lights and the marks of their country.
tags: [change, unity, city, roads]
---

# Sidewalks, street objects and the look of the country

The integration used the oldest import call of Arcade Road Builder, without sidewalks, lamps or traffic lights.

- `ArcadeRoads.cs` now fills `ARBImportSettings`, still by reflection. Without that type it uses the old call.
- **Street Look**: Automatic (default) finds the country from `frame.requested_bbox_4326` of `city.json`; the others set it by
  hand. `CityImporter.ArcadeLook` from scripts. Each look keeps its road types in its own folder (`Assets/Road Types Brazil`),
  because the lines are part of the type.
- **Sidewalks and Street Objects** (on by default), `CityImporter.ArcadeStreets` from scripts.
- `Countries.cs`: outlines from Natural Earth 1:110m (public domain), one decimal, only the countries with a look and the
  ones that touch them. A place in the water takes a country within about 50 km, since coasts are coarse.

## Checks

- `scripts/GroundCheck.cs` asks for the look of eleven places on five continents, and for a look set by hand.
- The centre of São Paulo imported with Arcade Road Builder `6c2d3e7`: look Brazil chosen from the map, with sidewalks and
  street objects, 291 junctions and none invalid.
- `scripts/CityGridCheck.cs`, without Arcade Road Builder: passed (streets as splines, buildings, trees, colliders).
