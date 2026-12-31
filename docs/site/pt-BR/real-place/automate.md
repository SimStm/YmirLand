# Os mesmos passos por comando

Faça o caminho inteiro sem o mouse, por um terminal, um assistente de IA ou uma máquina de build: baixar, exportar, importar na Unity, editar e atualizar.

## TL;DR

1. Baixe o lugar com `import-region`.
2. Grave o ZIP com `export-region`, e extraia.
3. Instale o pacote `br.dev.sims.ymirland.importer` no projeto da Unity.
4. Importe com `WorldImport.Run`, num script dentro de uma pasta `Editor`.
5. Edite com `StreamedWorld.Edit` e termine com `StreamedWorld.Update`.

## Baixe e exporte {#export}

O `ymirland-cli` vem com o app: veja [Linha de comando](../reference/cli.md). Estes são os valores do exemplo.

```sh
ymirland-cli plan-region --south 38.7798 --west -9.4139 --north 38.8157 --east -9.3678 --spacing 8 --content everything
ymirland-cli import-region --south 38.7798 --west -9.4139 --north 38.8157 --east -9.3678 --spacing 8 --content everything --name Sintra
ymirland-cli list-regions
ymirland-cli export-region <region id> --tiles 4 --tile-resolution 257
```

1. `plan-region` não baixa nada. Mostre os números dele à pessoa antes de um download grande.
2. `import-region` guarda a região na pasta do app. Rode de novo depois de uma falha: só o que falta é pedido.
3. `list-regions` dá o `<region id>`, por exemplo `sintra-1a2b3c4d5e`.
4. `export-region` responde com o caminho do ZIP. Com `--no-packed` ele grava uma pasta, que não precisa ser extraída.

Acima de 64 consultas de ruas o comando para e diz quantas são. `--confirmed` continua: pergunte antes à pessoa.

## Com um assistente de IA {#mcp}

Conecte o [servidor MCP](../mcp/index.md). As ferramentas têm os mesmos nomes, com `_`:

| Ferramenta | Argumentos do exemplo |
| --- | --- |
| `plan_region` | `south`, `west`, `north`, `east`, `spacing` 8, `content` `everything` |
| `import_region` | os mesmos, e `name` `Sintra` |
| `list_regions` | nenhum |
| `export_region` | `region`, `tiles` 4, `tile_resolution` 257 |

A parte na Unity usa o C# abaixo. Um assistente conectado à Unity pode rodá-lo, ou gravar o arquivo e chamá-lo em modo batch.

## Instale o pacote {#install}

Acrescente uma linha a `dependencies`, em `Packages/manifest.json`. Precisa do [Git](https://git-scm.com/downloads).

```json
"br.dev.sims.ymirland.importer": "https://github.com/SimStm/YmirLand.git?path=/engine/unity"
```

## Importe na Unity {#import}

1. Salve este arquivo como `Assets/Editor/BuildWorld.cs`.
2. Troque os caminhos.
3. Rode `BuildWorld.Import`.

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

Em modo batch, para uma máquina de build:

```sh
Unity -batchmode -quit -projectPath C:/Projects/MyGame -executeMethod BuildWorld.Import -logFile import.log
```

- `WorldImport.Run` com o terreno que já está na cena como terceiro argumento traz só o que falta.
- Para pintar o chão antes das ruas, rode uma vez com `RoadChoice.None`, `BuildingChoice.None` e sem dividir, chame `GroundPainter.Paint(result.grid, GroundSet.Of(result.grid))` e rode de novo com o terreno.
- Com o Arcade Road Builder, um asset à parte, `RoadChoice.ArcadeRoadBuilder` monta uma rede só. Ruas em partes precisam da janela **Import Map** dele: veja [Ruas com o Arcade Road Builder](arcade-roads.md).

## Confira cada resultado {#check}

| Depois de | Deu certo quando |
| --- | --- |
| `import-region` | `list-regions` mostra a região completa |
| `export-region` | o ZIP tem `unity/terrain.json` e `unity/city.json` |
| `BuildWorld.Import` | o log diz `Made: terrain, roads, buildings, trees, tiles. Tiles: 16` |
| `BuildWorld.Edit` | o log diz `World is: Current` |
| qualquer rodada na Unity | código de saída 0, e nenhum `error CS` ou `Exception` no log |

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| "Save the scene first" | a cena não tem arquivo | salve-a antes de `WorldImport.Run`, como no exemplo |
| "Arcade Road Builder is not in this project" | o asset não está lá. Ele é vendido à parte | use `RoadChoice.Simple` |
| "Choose an export first" | o caminho do `terrain.json` está errado | confira o caminho, com `/` e não `\` |
| `trees` não está no log | a pasta não tem prefabs, ou o mapa não tem árvores | confira a pasta. O mundo funciona sem árvores |
| O comando espera uma resposta | um download grande precisa de um sim | acrescente `--confirmed` depois de perguntar à pessoa |

## Relacionados

- [Um lugar real na Unity, passo a passo](index.md)
- [Referência da linha de comando](../reference/cli.md)
- [Configurar o servidor MCP](../mcp/index.md)
- [Regiões grandes](../maps/regions.md)
