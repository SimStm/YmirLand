# Do mapa para a Unity

Leve Russian Hill, um bairro real de San Francisco, para uma cena da Unity: terreno, malhas de ruas simples, prédios modulares e árvores.

[![Assista ao vídeo](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/unity-pt.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/unity-pt.mp4)

## TL;DR

1. Em **Mapa real**, importe 1 km do lugar com **Incluir ruas e prédios** ligado.
2. Clique em **city.json** para salvar ruas, prédios e árvores, e depois em **Novo projeto**.
3. Na aba **Saída**, ponha **Blocos Unity** em **2 × 2** e aperte `Ctrl+E`.
4. Na Unity, instale o pacote que está em `unity/Package/package.json` no ZIP.
5. Use **Tools → YmirLand** nesta ordem: **Import Terrain Grid**, **Import Road Splines**, **Import Modular Buildings**, **Import Vegetation**.
6. Salve a cena.

## O que você vai fazer {#result}

![Russian Hill na Unity, importado pelo pacote do YmirLand](/images/ui/unity-city.webp)

O pacote monta um mapa para dirigir ou andar, não uma cópia da rua real: as ruas são malhas simples que acompanham o chão, e os prédios são feitos de módulos dentro dos contornos reais.

## No YmirLand {#app}

1. Abra **Mapa real**, busque `Russian Hill, San Francisco` e ponha **Lado (m)** em 1000.
2. Escolha **USGS 3DEP** e **NAIP**, com **Detalhe da imagem** em ×2.
3. Ligue **Incluir ruas e prédios** e **Árvores vistas na foto**, e clique em **Importar área**.
4. Clique em **city.json** e salve o arquivo. Ele leva ruas, prédios e árvores, com os créditos.
5. Clique em **Novo projeto**.
6. Em **Propriedades**, abra **Saída** e ponha **Blocos Unity** em **2 × 2**.
7. Aperte `Ctrl+E` e extraia o ZIP inteiro em uma pasta que não vai mudar de lugar.

## Na Unity {#unity}

O filme usa o menu, um comando por vez. O [Terrain Builder](../real-place/import.md) agora faz o mesmo numa janela só.

1. Abra **Window → Package Manager**, clique em **+** e escolha **Install package from disk**. Selecione `unity/Package/package.json`. Ele também instala [pelo GitHub](../export/unity-terrain.md#install).
2. Escolha **Tools → YmirLand → Import Terrain Grid** e abra `unity/terrain.json`. O chão aparece com a foto aérea.
3. Selecione o objeto novo da grade. Escolha **Import Road Splines** e abra o `city.json`.
4. Com a grade selecionada, escolha **Import Modular Buildings** e abra o mesmo arquivo.
5. Escolha **Import Vegetation**, indique um modelo de árvore e abra o mesmo arquivo. As árvores do filme vêm do [AskrGarden](https://forge.sims.dev.br/br/askrgarden/).
6. Salve a cena.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| "Building modules not found" | o pacote foi copiado sem a pasta `Kit` | extraia o ZIP inteiro e instale o pacote de novo |
| "Select the terrain exported from the same geographic area" | o `city.json` e o terreno vêm de importações diferentes | exporte os dois da mesma importação, sem recorte |
| Prédios flutuam ou afundam perto das ruas | eles vieram antes das ruas | desfaça e importe as ruas primeiro |

## Relacionados

- [Um lugar real na Unity, passo a passo](../real-place/index.md)
- [Ruas, prédios e árvores na Unity](../export/unity-city.md)
- [Terreno na Unity](../export/unity-terrain.md)
- [Arcade Road Builder, em breve](../about/arcade-road-builder.md)
