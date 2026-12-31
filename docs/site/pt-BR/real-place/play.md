# Passo 4: acertar as distâncias e jogar

Escolha de quão longe aparecem as casas, as árvores e os objetos pequenos, aperte Play e ponha o mundo numa build.

## TL;DR

1. No **Terrain Builder**, abra **World**.
2. Em **Shown up to**, digite uma distância para cada grupo.
3. Salve a cena.
4. Aperte **Play** e mova a câmera.
5. Faça a build. As cenas dos blocos já estão na lista.

## Acerte as distâncias {#distances}

Uma casa importa de mais longe que um banco. Cada grupo de objetos tem uma distância, em metros.

1. Abra o **Terrain Builder** e **World**.
2. Em **Shown up to** (aparece até), digite a distância de cada grupo.
3. Salve a cena. Não é preciso atualizar os blocos.

![As distâncias do exemplo](/images/ui/place-distances.webp)

| Grupo | Um bom começo |
| --- | --- |
| **Roads** (ruas) | `0`, até onde os blocos carregam |
| **Buildings** (prédios) | `3000` |
| **Trees** (árvores) | `1000` |
| objetos pequenos seus | `200` |

| Campo | O que faz |
| --- | --- |
| **Load Distance** | metros em volta do jogador em que os blocos carregam. No exemplo, 1500 |
| **Solid Distance** | metros em que o chão é sólido |

Nenhum grupo aparece além de **Load Distance**. Depois dela, cada bloco é uma malha leve com a imagem do mapa.

## Aperte Play {#play}

1. Ponha a câmera, ou o jogador, acima do chão da cidade.
2. Aperte **Play**. Os blocos em volta da câmera carregam um por um.
3. Ande. Os blocos aparecem na sua frente e somem atrás de você.

![O exemplo rodando](/images/ui/place-play.webp)

O mundo segue a câmera principal sozinho. Se o seu jogador é outro objeto, como um carro, ponha nele o componente **PhysicsFocus**: o chão e os prédios ficam sólidos em volta dele.

Não deixe o jogador cair antes de o chão chegar. No seu script, espere o mundo:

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

## Faça a build {#build}

1. Escolha **File → Build Profiles**.
2. Confira se a lista tem a sua cena e as cenas `Tile_0_0`, `Tile_0_1` e assim por diante. O pacote pôs os blocos.
3. Ponha a sua cena em primeiro lugar.
4. Clique em **Build**.

Não ponha `Edit.unity`, `Source.unity` nem as cenas `Edit_`: elas servem só para você editar.

## Mostre os créditos {#credits}

Os dados do mapa e as imagens pedem crédito no seu jogo. As linhas estão em `terrain.json` e `city.json`. No exemplo: © OpenStreetMap contributors, Overture Maps Foundation, Sentinel-2 cloudless by EOX e os blocos de relevo da AWS. Veja [Fontes do mapa](../maps/sources.md).

## Está pronto quando {#ready}

- no **Play**, a cidade aparece em volta da câmera, e os blocos na **Hierarchy** mudam conforme você anda.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| Os blocos aparecem tarde quando você corre | eles carregam um por um | aumente **Load Distance** |
| O jogo está lento | coisas demais aparecem juntas | diminua a distância de **Buildings** e de **Trees** |
| O jogador atravessa o chão | o chão ainda não tinha carregado | espere `Settled`, como acima |
| Falta um bloco só na build | a cena dele não está na lista | acrescente as cenas `Tile_` em **Build Profiles** |
| Casas e árvores aparecem perto demais | a distância delas é curta | aumente em **Shown up to** |

## Relacionados

- [Mundos que carregam por distância](../export/unity-streaming.md)
- [Um lugar real na Unity, passo a passo](index.md)
- [Fontes do mapa](../maps/sources.md)
