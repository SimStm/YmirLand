# Passo 3: editar o mundo

Abra alguns blocos do mundo dividido, mude o chão, ponha os seus objetos e leve as mudanças para o jogo.

## TL;DR

1. Abra a cena e escolha **Tools → YmirLand → Terrain Builder**.
2. Clique nos blocos que você quer, no mapa.
3. Em **World**, clique em **Edit Selected Tiles**.
4. Mude o chão, as ruas e os objetos.
5. Se houver objetos seus na lista, clique em **Bring In**.
6. Clique em **Update Tiles**.

## Abra alguns blocos {#open}

1. No mapa da janela, clique num bloco. `Ctrl` ou `Cmd` acrescenta outro.
2. Leia a linha abaixo dos botões: ela diz o que vai abrir.
3. Clique em **Edit Selected Tiles**. Os blocos abertos ficam verdes no mapa e aparecem na vista **Scene**.

![Dois blocos abertos para editar](/images/ui/place-part.webp)

Para mudar tudo, clique em **Edit Whole World**. Dois blocos do exemplo abrem em cerca de 5 segundos.

| Você quer… | Abra |
| --- | --- |
| pôr objetos, ou mudar algumas ruas ou casas | alguns blocos |
| usar os pincéis de terreno da Unity | alguns blocos |
| usar **Heights**, **Seams**, **Textures** ou **Import** | o mundo inteiro |

## Mude {#change}

- **Chão**: selecione um bloco e use os pincéis do componente **Terrain**.
- **Objetos**: mova, apague ou acrescente na vista **Scene**, como em qualquer cena.
- **Ruas simples**: selecione uma rua e mova os pontos do **Spline Container** dela.
- **Ruas do Arcade Road Builder**: use as ferramentas do asset, se você o tem.

## Ponha os seus objetos {#objects}

1. Arraste os seus prefabs para a cena, sobre o chão.
2. Ponha-os dentro de um objeto vazio com um nome claro, como `My Props`. O nome vira um grupo com [distância própria](play.md#distances).
3. Em **World**, veja a lista de objetos que estão sobre o terreno sem fazer parte dele.
4. Marque os que pertencem ao mundo e clique em **Bring In**.

Os objetos que você não trouxer ficam carregados o tempo todo. Deixe de fora o jogador, as câmeras e o sol.

## Leve as mudanças para o jogo {#update}

1. Clique em **Update Tiles**. Ele salva, e refaz só os blocos que mudaram.
2. Leia **World**: deve dizer, em verde, **The tiles are up to date**.

![Blocos em laranja: mais antigos que o mundo editável](/images/ui/place-older.webp)

| Cor do bloco | O que quer dizer | O que fazer |
| --- | --- | --- |
| nenhuma | o jogo tem as suas últimas mudanças | nada |
| verde | aberto para editar | trabalhe nele |
| laranja | mais antigo que o mundo editável | clique em **Update Tiles** |

Para parar sem atualizar, clique em **Close Without Updating**. As mudanças salvas esperam, e os blocos ficam em laranja até você atualizar.

## Está pronto quando {#ready}

- nenhum bloco está em laranja, e **World** diz **The tiles are up to date**.

A seguir: [Passo 4: acertar as distâncias e jogar](play.md).

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| **Edit Selected Tiles** está cinza | nenhum bloco está selecionado, ou o mundo só abre inteiro | clique num bloco, ou leia o motivo abaixo dos botões |
| Abrem mais blocos do que você escolheu | as mesmas ruas moldam todos eles | siga em frente: só o que você muda é atualizado |
| A minha mudança não está no jogo | os blocos são mais antigos que o mundo editável | clique em **Update Tiles** |
| O meu objeto aparece sem chão em volta | ele está fora do mundo | abra o bloco dele, marque-o e clique em **Bring In** |

## Relacionados

- [Editar um mundo dividido](../export/unity-edit-tiles.md), com todas as regras
- [Um lugar real na Unity, passo a passo](index.md)
- [Terrain Builder na Unity](../export/unity-builder.md)
