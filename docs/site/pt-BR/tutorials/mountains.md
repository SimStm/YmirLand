# Terreno montanhoso

Monte uma serra com cristas que se dividem, vales abertos por rios, floresta, granito exposto e neve nos cumes.

[![Assista ao vídeo](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/mountains-pt.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/mountains-pt.mp4)

## TL;DR

1. Comece com **Cristas** e mude o **Tipo** para **Natural (cristas e vales)**.
2. Adicione **Erosão por rios** para abrir os vales.
3. Adicione duas **Cor de satélite**, floresta e granito, e junte as duas pela inclinação com **Camada de textura**.
4. Adicione **Neve** e use o mapa **Neve** dela para pintar os cumes de branco.
5. Junte altura e cor na **Superfície**. É esse o node que você exporta.

## O que você vai fazer {#result}

![As montanhas prontas, com o grafo embaixo](/images/ui/tutorial-mountains.webp)

## A forma {#shape}

1. Crie um projeto. Ele abre com **Cristas** e **Térmica**. Selecione **Térmica** e aperte `Del`.
2. Selecione **Cristas**. Em **Propriedades**, mude **Tipo** para **Natural (cristas e vales)**. As cristas passam a se dividir como as reais.
3. Na aba **Terreno**, ponha **Altitude máxima** em 900 e **Semente** em 21.
4. Com o ponteiro sobre o grafo, aperte `Tab`, digite `Erosão por rios 62` e aperte Enter. Deixe **Tipo** em **Vales abertos**.

::: info O que observar
Vales que se encontram e ficam mais largos na descida, com o fundo limpo.
:::

## As cores {#colour}

1. Adicione **Cor de satélite** sobre o terreno com erosão e escolha a paleta **Morros tropicais**.
2. Adicione outra **Cor de satélite** sobre a mesma altura, com **Serra de granito**.
3. Adicione **Camada de textura**: floresta em **A**, granito em **B**, a altura com erosão em **C**. Ponha **Inclinação mínima** em 46, para a rocha aparecer só no terreno íngreme.

| Inclinação mínima | O que você vê |
| --- | --- |
| 20 | rocha na maioria das encostas, floresta só nos vales |
| 46 | rocha nas paredes |
| 60 | quase só floresta |

## A neve {#snow}

1. Adicione **Neve** sobre o terreno com erosão, em 60, com **Linha da neve** em 55.
2. Em **Mapas desta simulação**, clique em **Neve**. Aparece um node de máscara.
3. Adicione **Cor de satélite** com **Borda de geleira** sobre a neve.
4. Adicione uma **Camada de textura**: a cor anterior em **A**, o gelo em **B** e o mapa da neve em **Máscara**.
5. Adicione **Superfície**, com a neve em **A** e essa última cor em **B**.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Cor de neve no lugar errado | a máscara vem de outro node | conecte o mapa feito por esta **Neve** |
| Neve só como cor, sem espessura | a **Superfície** recebe a altura de antes da neve | conecte **Neve** em **A** |
| Cristas moles, derretidas | a erosão está forte demais para a altura | diminua a erosão, ou suba a **Altitude máxima** |

## Veja também

- [Erosão, rios e neve](../terrain/erosion.md)
- [Cor](../terrain/colour.md)
- [Floresta, paredões e quedas d'água](forest.md)
