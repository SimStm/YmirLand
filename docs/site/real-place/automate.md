# The same steps by command

Do the whole path without the mouse, from a terminal, an AI assistant or a build machine: download, export, import into Unity, edit and update.

## TL;DR

1. Download the place with `import-region`.
2. Write the ZIP with `export-region`, and extract it.
3. Install the package `br.dev.sims.ymirland.importer` in the Unity project.
4. Import with `WorldImport.Run`, from a script in an `Editor` folder.
5. Edit with `StreamedWorld.Edit` and finish with `StreamedWorld.Update`.

## Download and export {#export}

`ymirland-cli` comes with the app: see [Command line](../reference/cli.md). These are the values of the example.

```sh
ymirland-cli plan-region --south 38.7798 --west -9.4139 --north 38.8157 --east -9.3678 --spacing 8 --content everything
ymirland-cli import-region --south 38.7798 --west -9.4139 --north 38.8157 --east -9.3678 --spacing 8 --content everything --name Sintra
ymirland-cli list-regions
ymirland-cli export-region <region id> --tiles 4 --tile-resolution 257
```

1. `plan-region` downloads nothing. Show its numbers to the person before a large download.
2. `import-region` keeps the region in the app folder. Run it again after a failure: only what is missing is asked for.
3. `list-regions` gives the `<region id>`, for example `sintra-1a2b3c4d5e`.
4. `export-region` answers with the path of the ZIP. With `--no-packed` it writes a folder, which needs no extracting.

Above 64 requests for roads the command stops and says how many there are. `--confirmed` goes on: ask the person first.

## With an AI assistant {#mcp}

Connect the [MCP server](../mcp/index.md). The tools have the same names, with `_`:

| Tool | Arguments of the example |
| --- | --- |
| `plan_region` | `south`, `west`, `north`, `east`, `spacing` 8, `content` `everything` |
| `import_region` | the same, and `name` `Sintra` |
| `list_regions` | none |
| `export_region` | `region`, `tiles` 4, `tile_resolution` 257 |

The part in Unity uses the C# below. An assistant connected to Unity can run it, or write the file and call it in batch mode.

## Install the package {#install}

Add one line to `dependencies` in `Packages/manifest.json`. It needs [Git](https://git-scm.com/downloads).

```json
"br.dev.sims.ymirland.importer": "https://github.com/SimStm/YmirLand.git?path=/engine/unity"
```

## Import into Unity {#import}

1. Save this file as `Assets/Editor/BuildWorld.cs`.
2. Change the paths.
3. Run `BuildWorld.Import`.

```csharp
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using YmirLand;
using YmirLand.Editor;

public static class BuildWorld
{
    const string Export = "C:/Maps/Sintra/unity/terrain.json";
    const string Scene = "Assets/Sintra/Sintra.unity";

    [MenuItem("Tools/Build World/Import")]
    public static void Import()
    {
        // The tiles go beside the scene, so it needs a file first.
        Directory.CreateDirectory(Path.GetDirectoryName(Scene));
        EditorSceneManager.SaveScene(EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects), Scene);

        var options = new WorldImport.Options
        {
            from = WorldImport.Look(Export),
            roads = RoadChoice.Simple,              // ArcadeRoadBuilder only with that asset in the project
            buildings = BuildingChoice.Modular,     // or Simple, or None
            trees = Trees("Assets/Trees"),          // null: no trees
            split = true
        };
        var result = new WorldImport.Result();
        WorldImport.Run(options, result);
        result.world.SetDistance("YmirLand City", 3000);
        result.world.SetDistance("YmirLand Vegetation", 1000);
        EditorUtility.SetDirty(result.world);
        EditorSceneManager.SaveOpenScenes();
        Debug.Log("Made: " + string.Join(", ", result.made) + ". Tiles: " + result.world.tiles.Length);
    }

    /// Every prefab of a folder, for the trees of any type.
    static CityImporter.TreePalette Trees(string folder)
    {
        var palette = new CityImporter.TreePalette();
        if (!AssetDatabase.IsValidFolder(folder)) return palette;
        foreach (string id in AssetDatabase.FindAssets("t:Prefab", new[] { folder }))
            palette.models.Add(new TreeModel
            {
                prefab = AssetDatabase.LoadAssetAtPath<GameObject>(AssetDatabase.GUIDToAssetPath(id)),
                kind = TreeKind.Any,                // or Broadleaved, Needleleaved, Palm
                share = 1                           // how often, compared with the others of its type
            });
        return palette;
    }

    [MenuItem("Tools/Build World/Edit Two Tiles")]
    public static void Edit()
    {
        EditorSceneManager.OpenScene(Scene);
        var world = Object.FindFirstObjectByType<TerrainStreamer>();
        // Tiles count from the north-west corner, row by row: 5 and 6 are in the second row.
        var grid = StreamedWorld.Edit(world, new[] { 5, 6 });

        var tile = grid.tiles.First(t => t);
        var place = tile.transform.position + new Vector3(400, 0, 400);
        place.y = tile.SampleHeight(place) + tile.transform.position.y;
        var crate = GameObject.CreatePrimitive(PrimitiveType.Cube);
        crate.name = "Crate";
        crate.transform.position = place;
        WorldOutside.Bring(grid, new[] { crate });

        EditorSceneManager.SaveOpenScenes();
        world = StreamedWorld.Update(world);        // makes the changed tiles again
        Debug.Log("World is: " + StreamedWorld.State(world));
    }
}
```

In batch mode, for a build machine:

```sh
Unity -batchmode -quit -projectPath C:/Projects/MyGame -executeMethod BuildWorld.Import -logFile import.log
```

- `WorldImport.Run` with the grid already in the scene as third argument brings only what is missing.
- To paint the ground before the roads, run once with `RoadChoice.None`, `BuildingChoice.None` and no split, call `GroundPainter.Paint(result.grid, GroundSet.Of(result.grid))`, and run again with the grid.
- With Arcade Road Builder, a separate asset, `RoadChoice.ArcadeRoadBuilder` builds one network. Roads in parts need its **Import Map** window: see [Roads with Arcade Road Builder](arcade-roads.md).

## Check each result {#check}

| After | It worked when |
| --- | --- |
| `import-region` | `list-regions` shows the region as complete |
| `export-region` | the ZIP has `unity/terrain.json` and `unity/city.json` |
| `BuildWorld.Import` | the log says `Made: terrain, roads, buildings, trees, tiles. Tiles: 16` |
| `BuildWorld.Edit` | the log says `World is: Current` |
| any run in Unity | exit code 0, and no `error CS` or `Exception` in the log |

## Troubleshooting

| What you see | Why | Fix |
| --- | --- | --- |
| "Save the scene first" | the scene has no file | save it before `WorldImport.Run`, as in the example |
| "Arcade Road Builder is not in this project" | the asset is not there. It is sold separately | use `RoadChoice.Simple` |
| "Choose an export first" | the path of `terrain.json` is wrong | check the path, with `/` and not `\` |
| `trees` is not in the log | the folder has no prefabs, or the map has no trees | check the folder. The world works without trees |
| The command waits for an answer | a large download needs a yes | add `--confirmed` after you ask the person |

## Related

- [A real place in Unity, step by step](index.md)
- [Command line reference](../reference/cli.md)
- [Set up the MCP server](../mcp/index.md)
- [Large regions](../maps/regions.md)
