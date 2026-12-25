# Terreno na Unity

Exporte o terreno como Terrains nativos da Unity que se encaixam, já com cores, colisores e vizinhos.

## TL;DR

1. Em **Propriedades → Saída**, ponha **Blocos Unity** em **2 × 2** ou mais e aperte `Ctrl+E`.
2. Extraia o ZIP inteiro em uma pasta que não vai mudar de lugar.
3. Na Unity, abra **Window → Package Manager**, clique em **+**, escolha **Install package from disk** e aponte `unity/Package/package.json`.
4. Escolha **Tools → YmirLand → Import Terrain Grid** e abra `unity/terrain.json`.
5. Salve a cena. O terreno deve aparecer com as cores.

## Conectar vários Terrains na Unity {#unity-grid}

![Configuração de blocos para Unity](/images/ui/unityTiles.webp)

1. Selecione uma saída de altura ou superfície. Use 513 amostras e largura de 2000 m. Em **Blocos Unity**, escolha **4 × 4** com a área inteira. Exporte e extraia o ZIP. Cada um dos 16 blocos cobre 500 m com 129 amostras por lado. A última amostra de cada bloco é compartilhada com o vizinho.
2. Instale o importador uma vez pelo Package Manager da Unity. Escolha **Install package from disk** e abra **unity/Package/package.json**. Mantenha a pasta do pacote em um local estável fora de Assets.
3. Na cena de destino, abra **Tools → YmirLand → Import Terrain Grid** e selecione **unity/terrain.json**. Salve a cena. Mova o objeto raiz para reposicionar o conjunto. Mantenha a escala em um.
4. Confira o componente TerrainGrid. **Reconnect Terrains** refaz as conexões. Uma nova importação cria outra pasta de assets e outra grade. Desfazer remove os objetos da cena e preserva os assets.

![Grade conectada após reabrir a cena na Unity](/images/ui/unityGrid.webp)

![Mesmos blocos afastados para inspeção](/images/ui/unitySplit.webp)

A segunda imagem afasta os blocos temporariamente para inspeção. A altura e a cor coincidem nas bordas. Cada Terrain recebe um collider e uma camada de cor pré-calculada. Recortes fora das dimensões padrão podem passar por reamostragem. Aumentar o número de blocos divide o detalhe existente. A grade de origem vai até 8193 amostras por lado.

## Refinar a grade da Unity {#refinement}

![Resolução e detalhe procedural por bloco](/images/ui/refinedTiles.webp)

1. Comece com uma grade de 513 amostras e escolha **4 × 4** blocos. Defina **Amostras por bloco** como 1025. As bordas compartilhadas resultam em 4097 amostras por eixo. Em um terreno de 2000 m, o espaçamento fica em cerca de 0,49 m.
2. Deixe **Detalhe procedural** em zero para interpolar os dados de elevação. Para criar cristas sintéticas nas encostas, experimente 42. O controle aparece quando a saída tem pelo menos o dobro dos intervalos da origem. Mantenha a semente para reproduzir o resultado. Para um DEM medido, mantenha o detalhe em zero.
3. Exporte e importe como na seção anterior. O grafo de base, a malha genérica e os pacotes dos outros motores mantêm suas próprias resoluções. As texturas da Unity usam cores interpoladas.

![4097 amostras distribuídas por 16 Terrains na Unity](/images/ui/refinedUnity.webp)

O exportador grava um bloco por vez. O tamanho sem compressão considera apenas altura e RGB. Reserve memória e disco extras para carregar todos os Terrains na Unity. A maior grade selecionável tem 32769 amostras por eixo. Comece com uma grade pequena para conferir o projeto de destino.

## Conectar regiões exportadas separadamente {#world}

1. Selecione **Cristas** ou **Ruído** no grafo. No painel de propriedades, abra **Terreno** e ative **Grade de mundo**. Digite a coluna, a linha e a largura em metros. Pressione Enter para confirmar cada campo. Os índices representam regiões procedurais. Para coordenadas geográficas use **Mapa real**.
2. Exporte a região inteira para Unity com uma grade 2 × 2. Use a seta para a direita para ir uma coluna a leste e exporte de novo. Mantenha os mesmos parâmetros, semente, largura, resolução e refinamento. Cada região terá quatro Terrains.

![Coordenadas de mundo no editor](/images/ui/world.webp)

3. Instale o pacote uma vez ([como](#unity-grid)) e importe cada `unity/terrain.json`. As raízes começam sobrepostas. Na Hierarchy, selecione as raízes, deixando por último a que deve ficar parada. Use **Tools → YmirLand → Join Selected World Cells**. Salve a cena. Para acrescentar uma região, selecione também as raízes já conectadas.

![Três regiões com 12 Terrains na Unity](/images/ui/worldUnity.webp)

O importador confere as bordas antes de mover os terrenos. Uma linha a sul corresponde ao eixo Z negativo da Unity. A posição é calculada pela diferença entre índices inteiros. Mantenha a região carregada perto da origem local. Não há carregamento automático de regiões distantes. Se um filtro ou erosão alterar as bordas, exporte todo o relevo de uma vez com vários blocos.

## Texturas de solo vistas de perto {#ground}

A foto do terreno fica boa de longe e borrada debaixo dos pés do jogador. O pacote pode pôr no lugar dela texturas que se repetem, com normal map, e escolhe onde vai cada uma.

![O mesmo lugar com a foto e com texturas de solo](/images/ui/groundUnity.webp)

1. Selecione a raiz da grade na Hierarchy.
2. Escolha **Tools → YmirLand → Ground Textures → Landscape** para natureza, ou **Town** para cidade.
3. Olhe o terreno de perto. Não gostou? Escolha **Back to the Picture**.
4. Importe ruas, prédios e árvores depois deste passo, não antes.

| Opção | O que ela pinta |
| --- | --- |
| **Landscape** | grama, grama seca, terra, pedras soltas e neve pela cor da foto; rocha onde o chão passa de uns 40° |
| **Town** | concreto, e grama onde a foto é verde |

- O shader **Ymir/Terrain** esconde a repetição das texturas, projeta de lado nos paredões e deixa as pedras aparecerem onde duas camadas se encontram. Funciona em URP, HDRP e no pipeline Built-in da Unity 6. Em URP ou HDRP anterior à 17, as texturas usam o shader de terreno do pipeline, e a repetição aparece.
- O resultado é um terreno comum da Unity: pinte por cima com a ferramenta **Paint Texture**. O material é o `Ground.mat`, na pasta do terreno.
- Um terreno que você pintou com camadas suas não é alterado.
- O HDRP desenha no máximo oito camadas. Esta ferramenta usa até seis.

Em um script de editor: `Ground.Dress(grid, Ground.Kind.Landscape)` e `Ground.Restore(grid)`, em `YmirLand.Editor`.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| **Tools → YmirLand** não aparece | o pacote não está instalado, ou o projeto tem erro de compilação | instale pelo disco e confira o Console |
| Linhas entre os blocos | os blocos perderam os vizinhos | clique em **Reconnect Terrains** na grade |
| "The roads already shaped and painted this terrain" | as texturas de solo vêm antes das ruas | desfaça ou apague as ruas, escolha as texturas e importe as ruas de novo |
| O pacote sumiu | a pasta extraída foi movida ou apagada | mantenha em um lugar fixo fora de `Assets` |

## Veja também

- [Ruas, prédios e árvores na Unity](unity-city.md)
- [Terrenos grandes e a placa de vídeo](../terrain/large-terrains.md)
- [Rocha: paredões com saliência](../terrain/rock.md#cliff)
