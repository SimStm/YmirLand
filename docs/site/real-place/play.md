# Step 4: set the distances and play

Choose from how far away houses, trees and small objects show, press Play, and put the world in a build.

## TL;DR

1. In the **Terrain Builder**, open **World**.
2. Under **Shown up to**, type a distance for each group.
3. Save the scene.
4. Press **Play** and move the camera.
5. Build the game. The scenes of the tiles are in the list already.

## Set the distances {#distances}

A house matters from farther away than a bench. Each group of objects has a distance, in metres.

1. Open the **Terrain Builder** and **World**.
2. Under **Shown up to**, type the distance of each group.
3. Save the scene. The tiles do not need an update.

![The distances of the example](/images/ui/place-distances.webp)

| Group | A good start |
| --- | --- |
| **Roads** | `0`, as far as tiles load |
| **Buildings** | `3000` |
| **Trees** | `1000` |
| small props of yours | `200` |

| Field | What it does |
| --- | --- |
| **Load Distance** | metres around the player where the tiles load. In the example, 1500 |
| **Solid Distance** | metres where the ground is solid |

No group shows farther than **Load Distance**. Beyond it, each tile is a light mesh with the picture of the map.

## Press Play {#play}

1. Put the camera, or the player, above the ground of the town.
2. Press **Play**. The tiles around the camera load one by one.
3. Move. Tiles appear in front of you, and leave behind you.

![The example in Play mode](/images/ui/place-play.webp)

The world follows the main camera by itself. If your player is another object, such as a car, add the **PhysicsFocus** component to it: ground and buildings are then solid around it.

Do not let the player fall before the ground is there. In your script, wait for the world:

```csharp
using System.Collections;
using UnityEngine;
using YmirLand;

public class WaitForWorld : MonoBehaviour
{
    public Rigidbody player;

    IEnumerator Start()
    {
        var world = FindFirstObjectByType<TerrainStreamer>();
        player.isKinematic = true;
        yield return null;
        while (!world.Settled) yield return null;
        player.isKinematic = false;
    }
}
```

## Build the game {#build}

1. Choose **File → Build Profiles**.
2. Check that the list has your scene and the scenes `Tile_0_0`, `Tile_0_1` and so on. The package added the tiles.
3. Put your scene first.
4. Click **Build**.

Do not add `Edit.unity`, `Source.unity` or the `Edit_` scenes: they are only for you to edit.

## Show the credits {#credits}

The map data and the pictures ask for credit in your game. The lines are in `terrain.json` and `city.json`. For the example: © OpenStreetMap contributors, Overture Maps Foundation, Sentinel-2 cloudless by EOX and the terrain tiles of AWS. See [Map sources](../maps/sources.md).

## You are ready when {#ready}

- in **Play**, the town appears around the camera, and the tiles in the **Hierarchy** change as you move.

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| Tiles appear late when you go fast | they load one by one | raise **Load Distance** |
| The game is slow | too much shows at once | lower the distance of **Buildings** and **Trees** |
| The player falls through the ground | the ground was not loaded yet | wait for `Settled`, as above |
| A tile is missing only in the build | its scene is not in the list | add the `Tile_` scenes in **Build Profiles** |
| Houses and trees appear too close | their distance is short | raise it under **Shown up to** |

## Related

- [Worlds that load by distance](../export/unity-streaming.md)
- [A real place in Unity, step by step](index.md)
- [Map sources](../maps/sources.md)
