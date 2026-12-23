# Terreno montanhoso

Monte uma serra como a natureza faz: rios cortam as encostas, geleiras arredondam os vales, e floresta, rocha e neve ocupam seus lugares.

[![Assista ao vídeo](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/mountains-pt.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/mountains-pt.mp4)

## TL;DR

1. Comece com **Ruído** em 5: poucas massas grandes, sem detalhe.
2. Adicione **Erosão por rios** em 72 para desenhar as cristas e **Vales de geleira** em 30 para suavizar as dobras.
3. Adicione duas **Cor de satélite**, verde e rocha cinza, e junte as duas pela inclinação com **Camada de textura**.
4. Adicione **Neve** e use o mapa **Neve** dela para pintar os cumes de branco.
5. Junte altura e cor na **Superfície**. É esse o node que você exporta.

## O que você vai fazer {#result}

![As montanhas prontas, com o grafo embaixo](/images/ui/tutorial-mountains.webp)

## A forma {#shape}

1. Crie um projeto. Aperte `Tab` sobre o grafo, digite `Ruído 5` e aperte Enter. Apague **Cristas** e **Térmica**.
2. Na aba **Terreno**, ponha **Semente** em 33. Cada semente é outra serra: teste algumas até gostar do pico.
3. Aperte `Tab`, digite `Erosão por rios 72` e aperte Enter. Deixe **Tipo** em **Vales abertos** e ponha **Encher os vales** em 30.
4. Adicione **Vales de geleira** em 30, com **Tipo** em **Vales em U**.

::: info O que observar
Cristas longas que se dividem na descida e vales com o fundo calmo. Se as encostas parecem uma cortina dobrada, há altura demais para a largura: baixe a **Altitude máxima**.
:::

## As cores {#colour}

1. Adicione **Cor de satélite** sobre os vales de geleira, escolha **Chapada do cerrado** e baixe **Claridade** para -22.
2. Adicione outra **Cor de satélite** sobre a mesma altura, com **Serra de granito** e **Saturação** em -65: rocha cinza.
3. Adicione **Camada de textura**: verde em **A**, rocha em **B**, a altura em **C**. Ponha **Inclinação mínima** em 38 e **Suavidade** em 24, para a rocha aparecer só no terreno íngreme.

| Inclinação mínima | O que você vê |
| --- | --- |
| 20 | rocha na maioria das encostas, verde só nos vales |
| 38 | rocha nas paredes |
| 60 | quase só verde |

## A neve {#snow}

1. Adicione **Neve** sobre os vales de geleira, em 45, com **Linha da neve** em 58 e **Derretimento** em 50.
2. Em **Mapas desta simulação**, clique em **Neve**. Aparece um node de máscara.
3. Adicione **Cor de satélite** com **Borda de geleira** sobre a neve.
4. Adicione uma **Camada de textura**: a cor anterior em **A**, o gelo em **B** e o mapa da neve em **Máscara**.
5. Adicione **Superfície**, com a neve em **A** e essa última cor em **B**.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Encostas cheias de dobras fortes | o terreno é alto demais para a largura | baixe a **Altitude máxima** ou aumente **Vales de geleira** |
| Cor da neve no lugar errado | a máscara vem de outro node | conecte o mapa feito por esta **Neve** |
| Neve só como cor, sem espessura | a **Superfície** recebe a altura de antes da neve | conecte a **Neve** em **A** |

## Veja também

- [Erosão, rios e neve](../terrain/erosion.md)
- [Cor](../terrain/colour.md)
- [Cânions e desfiladeiros](canyon.md)
