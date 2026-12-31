# Passo 2: importar o lugar na Unity

Traga a exportação para a Unity com uma janela só: terreno, ruas, prédios e árvores, divididos em blocos que carregam por distância.

## TL;DR

1. Instale o pacote de `https://github.com/SimStm/YmirLand.git?path=/engine/unity`.
2. Salve uma cena vazia.
3. Escolha **Tools → YmirLand → Terrain Builder**, clique em **Choose Export…** e abra `unity/terrain.json`.
4. Escolha as ruas e os prédios, e arraste prefabs de árvores para **Trees**.
5. Em **When it ends**, escolha **Split into Tiles**.
6. Clique em **Import World**.

## Instale o pacote {#install}

Uma vez por projeto. O pacote é grátis.

1. Instale o [Git](https://git-scm.com/downloads) e reabra a Unity.
2. Escolha **Window → Package Manager**.
3. Clique em **+** e escolha **Install package from git URL…**.
4. Cole este endereço e clique em **Install**:

```text
https://github.com/SimStm/YmirLand.git?path=/engine/unity
```

![O pacote no Package Manager](/images/ui/place-package.webp)

Sem Git ou sem internet, escolha **Install package from disk…** e abra `unity/Package/package.json`, na pasta da exportação.

## Prepare a cena {#scene}

1. Escolha **File → New Scene** e uma cena com câmera e luz.
2. Salve-a numa pasta só dela, por exemplo `Assets/Sintra/Sintra.unity`. Os blocos ficam ao lado.

## Escolha a exportação {#choose}

1. Escolha **Tools → YmirLand → Terrain Builder**.
2. Abra **Import** e clique em **Choose Export…**.
3. Abra `unity/terrain.json`, na pasta que você extraiu. As ruas, os prédios e as árvores da mesma exportação são achados sozinhos.

## Escolha o que construir {#options}

Passe pelas caixas numeradas, de cima para baixo.

![Import, com as escolhas do exemplo](/images/ui/place-import.webp)

| Caixa | Escolha | Observação |
| --- | --- | --- |
| **1. Terrain** (terreno) | nada | diz quantos blocos há |
| **2. Roads** (ruas) | **Simple** | malhas lisas sobre o chão. **Arcade Road Builder** é um asset à parte: veja [Ruas com o Arcade Road Builder](arcade-roads.md) |
| **2. Roads**, **Level the Ground** | ligado | deixa o chão plano na largura das ruas |
| **3. Buildings** (prédios) | **Modular** | paredes com janelas, portas e telhados. **Simple** é mais leve, para áreas maiores que uma cidade |
| **3. Buildings**, **Colliders** | **Near Players** | os prédios só são sólidos perto do jogador |
| **4. Trees** (árvores) | os seus prefabs | veja [Ponha as árvores](#trees) |
| **5. When it ends** (no fim) | **Split into Tiles** | os blocos de perto carregam com o jogo rodando. **One Scene** deixa tudo numa cena |

Deixe **Load Distance** e **Far Detail** em `0`: o pacote escolhe.

## Ponha as árvores {#trees}

O mapa diz onde fica cada árvore, a altura e, quando alguém anotou, o tipo. Você escolhe os modelos.

1. Arraste os seus prefabs de árvores para **Drag tree prefabs here**, quantos quiser. Uma pasta também serve.
2. Veja **Type** (tipo) em cada linha. Ele é lido do nome do prefab, e você pode trocar.
3. Em **How Often** (com que frequência), acerte quanto cada modelo é usado entre os do mesmo tipo.

![A lista de árvores, com vários modelos de cada tipo](/images/ui/place-trees.webp)

| **Type** | Que árvores do mapa usam o modelo |
| --- | --- |
| **Broadleaved** | árvores de folha larga, como carvalho e bétula |
| **Needleleaved** | coníferas, como pinheiro e abeto |
| **Palm** | palmeiras |
| **Any** | árvores cujo tipo não tem modelo próprio, ou não está no mapa |

- Deixe pelo menos um modelo do tipo **Any**. Muitas árvores não têm tipo no mapa, e sem ele ficam de fora.
- Dois modelos do mesmo tipo em 100% e 50% dão 67% e 33%: o número ao lado do controle é a parte real.
- O tamanho de cada árvore vem do mapa, seja qual for o tamanho do prefab.
- O mesmo mapa com a mesma lista dá sempre as mesmas árvores.
- Não tem prefabs? Deixe a lista vazia, ou exporte alguns de graça do [AskrGarden](https://forge.sims.dev.br/askrgarden/).

## Importe {#import}

1. Clique em **Import World**.
2. Se ele perguntar sobre o tempo, clique no botão para continuar.
3. Espere. A barra diz qual etapa está rodando. **Cancel** para e mantém as etapas prontas.
4. Quando acabar, salve a cena.

**World** agora diz **Split into 16 tiles**. A cena fica quase vazia de propósito: os blocos estão em `Assets/Sintra/YmirLand Terrain Streamed` e carregam quando o jogo roda.

![Uma rua do exemplo, com ruas simples](/images/ui/place-street.webp)

## Opcional: pinte o chão {#paint}

Por padrão o chão mostra a imagem de satélite, que de perto é borrada. Você pode pôr grama, chão de floresta e rocha. Faça isso **antes das ruas**, porque o trabalho é no chão inteiro.

1. Em **Import**, escolha **None** em **Roads** e em **Buildings**, deixe **Trees** vazia e escolha **One Scene**.
2. Clique em **Import World**. Só o terreno vem.
3. Abra **Textures** e clique em **Paint All**.
4. Volte a **Import** e escolha as ruas, os prédios, as árvores e **Split into Tiles**.
5. Clique em **Import What Is Missing**.

![Textures, com o resultado no mapa](/images/ui/place-painted.webp)

De longe o chão continua com as cores da imagem. Para trocar as texturas, veja [Terrain Builder](../export/unity-builder.md).

## Está pronto quando {#ready}

- **World** diz **Split into 16 tiles** e, em verde, **The tiles are up to date**;
- ao apertar **Play**, a cidade aparece.

A seguir: [Edite o mundo](edit.md), ou [Acerte as distâncias e jogue](play.md).

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| **Install package from git URL** falha | o Git não está instalado, ou a Unity estava aberta quando você o instalou | instale o Git e reabra a Unity |
| "Save the scene first" | os blocos vão para uma pasta ao lado da cena | salve a cena e clique de novo |
| **Arcade Road Builder** está cinza | o asset não está no projeto. Ele é vendido à parte | escolha **Simple** |
| "No city.json of this area was found" | o arquivo mudou de lugar, ou a exportação não tem ruas | extraia o ZIP de novo, ou clique em **Choose city.json…** |
| "… trees will be left out" | nenhum modelo tem o tipo delas | acrescente um modelo do tipo **Any** |
| A cena está vazia depois da importação | o mundo está em blocos | aperte **Play**, ou clique em **Edit Whole World** |
| Árvores ou casas acima ou abaixo do chão | elas vieram antes das ruas | apague-as e clique em **Import What Is Missing** |

## Relacionados

- [Um lugar real na Unity, passo a passo](index.md)
- [Terrain Builder na Unity](../export/unity-builder.md)
- [Ruas, prédios e árvores na Unity](../export/unity-city.md)
- [Mundos que carregam por distância](../export/unity-streaming.md)
