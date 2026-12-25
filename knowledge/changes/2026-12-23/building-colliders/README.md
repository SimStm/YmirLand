---
type: Change
title: Solid buildings around the players
description: Imported buildings get colliders that switch on only near registered players, with a scripting API that also fits servers.
tags: [change, unity, city, physics]
---

# Solid buildings around the players

A car drove through every building: the importer made no colliders.

- **Tools → YmirLand → Building Colliders**: Near Players (default), Everywhere, None. `CityImporter.Colliders` from scripts,
  and `CityImporter.AddColliders(city, mode)` for a city already in the scene.
- `CityColliders` (runtime, on the city root) keeps one MeshCollider per building mass and per foundation, disabled, and
  enables those within `radius` (150 m) of a focus. They stay on for `margin` (40 m) more. A grid of 64 m cells finds them.
- A focus is a `PhysicsFocus` component or `CityColliders.AddFocus(transform, radius)`. Any number of them. Without one, the
  main camera counts. With neither, nothing changes, so a server has to register its players.
- A focus only counts for cities in its own physics scene, so one server process can run several matches.
- Positions are compared in the local space of the city, so moving the whole world back to the origin changes nothing.
- The visual counterpart already existed: two levels of detail per building ([building-lods](../../2026-12-22/building-lods/README.md)).

## Checks

- `CityGridCheck` in Unity 6000.6.10f1: nothing solid without a player, solid around one and two players, kept within the
  margin, released behind, everywhere and back, removed.
- Central São Paulo, 1.1 km, 2,353 colliders, a car on 3.7 km of streets: at most 278 on at a time.

## Limits

- Bots, projectiles or rays far from every focus pass through buildings: give them a focus or use Everywhere.
- Sloped roofs and facade modules have no collider.
