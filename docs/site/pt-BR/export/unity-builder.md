# Terrain Builder na Unity

Importe um mundo, molde, texturize, divida em blocos e confira, em uma janela só do Editor da Unity. Todos os blocos são tratados como uma superfície.

## TL;DR

1. Na Unity, escolha **Tools → YmirLand → Terrain Builder**.
2. Em **Import**, clique em **Choose Export…**, escolha as ruas, os prédios e as árvores, e clique em **Import World**.
3. Clique em blocos no mapa para trabalhar em alguns, ou em nenhum para trabalhar em todos.
4. Em **Textures**, clique em **Preview on Map** e depois em **Paint All**.
5. Em **Report**, clique em **Check Terrain**.

## A janela {#window}

As seções ficam à esquerda e o mapa dos blocos à direita. A lista em cima do mapa muda o que ele mostra: a foto, as classes do chão, o resultado das regras de textura, a altura ou a inclinação.

![Janela do Terrain Builder](/images/ui/unityBuilder.webp)

- Um clique seleciona um bloco, `Ctrl` ou `Cmd` acrescenta outro, e `Shift` pega o retângulo até ele.
- **Field Descriptions** escreve embaixo de cada campo o que ele faz. O **?** de uma seção explica a seção.
- `Ctrl+Z` desfaz tudo o que a janela faz no chão, com alturas e pintura.

## Importar um mundo {#import}

1. Exporte o terreno com **Blocos Unity**. Para um lugar real, deixe o `city.json` ao lado do `terrain.json` ou uma pasta acima.
2. Em **Import**, clique em **Choose Export…** e escolha `unity/terrain.json`. A janela mostra o que há dentro.
3. Em **Roads**, **Buildings** e **Trees**, escolha o que vem, e como.
4. Em **When it ends**, escolha **One Scene**, ou **Split into Tiles** para um mundo grande demais para a memória.
5. Leia o tempo ao lado do botão e clique em **Import World**.

![Import, no Terrain Builder](/images/ui/place-import.webp)

- As partes vêm na ordem certa: as ruas moldam o chão, e depois os prédios e as árvores ficam em cima dele.
- Depois de um **Cancel**, ou para acrescentar algo mais tarde, clique em **Import What Is Missing**. O que já está na cena não vem de novo.
- As árvores precisam de modelos seus: arraste quantos prefabs quiser para **Trees**, cada um com o seu tipo. Sem nenhum, nenhuma árvore vem. Veja [Ponha as árvores](../real-place/import.md#trees).
- Com o Arcade Road Builder no projeto, **Roads** também oferece ele. [Ruas, prédios e árvores](unity-city.md) explica cada escolha.

Um mundo dividido tem uma seção só dele, **World**: veja [Editar um mundo dividido](unity-edit-tiles.md).

## Importar um heightmap de outro programa {#heightmap}

1. Em **Heightmap**, digite a largura da área em metros, em **Width**.
2. Digite a altura de um pixel preto em **Lowest** e a de um pixel branco em **Highest**. Para um EXR ou TIFF de 32 bits com alturas reais, ligue **Meters** no lugar disso.
3. Escolha o número de blocos em **Tiles**. Blocos de 1 a 2 km servem para dirigir.
4. Clique em **Import Heightmap** e escolha um arquivo RAW, R16, PNG, TIFF ou EXR.

- Um arquivo RAW tem que ser quadrado, com 16 bits por amostra. **Big Endian** e **South First** são para programas que gravam desse jeito.
- Sem uma foto, o chão ganha cores pela altura e pela inclinação.

## Mudar as alturas {#heights}

1. Selecione os blocos no mapa.
2. Em **Heights**, escolha uma ferramenta: **Move**, **Scale**, **Flatten**, **Smooth** ou **Replace** com um heightmap.
3. Ajuste **Fade**: a distância em que a mudança some na direção dos blocos que você não selecionou.
4. Clique em **Apply**.

Nenhuma ferramenta abre emenda: as bordas dos outros blocos ficam onde estão. Quando o chão novo passa da faixa de alturas do terreno, todos os blocos ganham uma faixa maior, nas mesmas alturas.

Faça isto antes de importar as ruas. As ruas moldam o chão embaixo delas e não acompanham uma mudança posterior.

## Juntar blocos que não se encontram {#seams}

Blocos editados um por um, ou feitos por outra ferramenta, podem deixar frestas. Em **Seams**, **Check** mede todas as bordas e **Weld Seams** junta as alturas e a pintura. **Fade** espalha a correção por alguns metros.

## Pintar texturas por regras {#textures}

1. Abra **Textures**. As regras do pacote cobrem grama, grama seca, floresta, solo, areia, neve, cidade e rocha.
2. Clique em **Preview on Map** para ver o que elas pintariam.
3. Clique em **…** em uma regra para mudar as classes, a cor, as alturas ou as inclinações, ou ponha nela uma Terrain Layer sua.
4. Clique em **Paint All**, ou em **Paint Selected** para os blocos marcados no mapa.

![Fuji pintado pelas classes do chão](/images/ui/unityBuilderPaint.webp)

| Campo | O que faz |
| --- | --- |
| **Source** | as classes do chão, ou as cores da foto quando o terreno não tem [classes](../maps/land-classes.md) |
| **Spacing** | metros entre os pontos pintados. Um bloco tem no máximo 1024 pontos por lado |
| **Border**, **Ragged** | o quanto a linha entre duas texturas é suave e irregular |
| **Picture Far**, **Picture Near** | quanto da foto do mapa cobre as texturas ao longe e perto da câmera |
| **Picture From**, **Picture To** | as distâncias entre as quais ela cresce de um valor para o outro |
| **On Top** | cobre as outras onde a altura e a inclinação servem: rocha em chão inclinado |
| **Break Repeat** | gira pedaços da textura para a repetição não aparecer. Desligue para tábuas e outras texturas com direção |
| **Keep Hand Work** | deixa como estão os lugares que você pintou com o pincel da Unity |

De perto você vê as texturas e, ao longe, a foto do mapa: uma floresta vista de longe tem a cor das árvores, não a do solo. **Only the Look** aplica esses valores sem pintar de novo. Num terreno inventado, ponha os dois em 0 para ver só as texturas.

Para usar cores suas: escolha **Colours**, ponha uma foto em **Picture** e pegue com o conta-gotas a cor que pede cada textura.

As regras são um asset, `Ground Textures`, ao lado do terreno. **Copy From** traz as regras de outro terreno.

## Conferir o resultado {#report}

**Check Terrain** mede o tamanho, a faixa de alturas, as bordas entre os blocos, as texturas e a distância entre as ruas e o chão. Uma linha com **Look** diz o que fazer.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| "A road network of Arcade Road Builder shapes this terrain" | a rede é dona das alturas embaixo dela | mude o chão antes e importe as ruas depois |
| "This city.json is of another area" | ele não é da mesma exportação que o terreno | escolha os dois arquivos da mesma exportação |
| Falta **Classes** no mapa | o terreno veio sem as classes do chão | exporte de novo com as [classes](../maps/land-classes.md), ou use as cores |
| A repetição das texturas aparece | URP ou HDRP anterior à 17 | atualize o pipeline: o shader precisa da Unity 6 |
| Camadas rosa ou faltando no HDRP | o HDRP desenha oito camadas | desligue regras até sobrarem oito |

## Relacionados

- [Um lugar real na Unity, passo a passo](../real-place/index.md)
- [Terreno na Unity](unity-terrain.md)
- [Mundos que carregam por distância](unity-streaming.md)
- [Editar um mundo dividido](unity-edit-tiles.md)
- [Classes do chão](../maps/land-classes.md)
