# Floresta, paredões e quedas d'água

Corte degraus de rocha no caminho de um rio, para ele cair de um para o outro, e deixe as plantas cobrirem o chão onde conseguem crescer.

[![Assista ao vídeo](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/forest-pt.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/forest-pt.mp4)

## TL;DR

1. Comece com **Cristas** naturais, com 420 m de altura, e uma **Erosão por rios** leve.
2. Adicione **Rio sinuoso** antes da rocha, para a água já ter o caminho.
3. Adicione **Camadas de rocha** com **Tipo** em **Degraus**. Cada degrau que o rio cruza vira uma queda d'água.
4. Adicione **Vegetação em cadeia** e pinte de verde o mapa **Floresta madura**.
5. Ponha granito nas paredes íngremes, azul no rio e branco onde o rio é íngreme.
6. Junte tudo na **Superfície**.

## O que você vai fazer {#result}

![A floresta pronta, com paredões e quedas d'água](/images/ui/tutorial-forest.webp)

## O chão e o rio {#ground}

1. Crie um projeto, apague **Térmica**, mude o **Tipo** das **Cristas** para **Natural (cristas e vales)** e ponha **Altitude máxima** em 420.
2. Adicione **Erosão por rios** em 45, com **Encher os vales** em 60.
3. Adicione **Rio sinuoso** em 60, com **Largura do rio** em 70 e **Profundidade** em 60.

## Os degraus de rocha {#rock}

1. Adicione **Camadas de rocha** em 85 e mude **Tipo** para **Degraus**.
2. Ponha **Espessura** em 70, **Contraste de dureza** em 70, **Inclinação das camadas** em 4 e **Dobras** em 45.

::: info O que observar
Paredes e patamares nas encostas. Siga o rio: ele cai sempre que cruza uma parede.
:::

## As plantas {#plants}

1. Adicione **Vegetação em cadeia** em 75. Ponha **Limite das árvores** em 100, **Umidade** em 85, **Zonas mortas** em 0 e **Altura das copas** em 60.
2. Em **Mapas desta simulação**, clique em **Floresta madura**.
3. Adicione duas **Cor de satélite**: **Campo de altitude** para o campo aberto e **Morros tropicais** para as árvores.
4. Junte as duas com **Camada de textura**, com o mapa da floresta em **Máscara**.

## Rocha, água e espuma {#water}

1. Adicione **Cor de satélite** com **Serra de granito** e uma **Camada de textura** que recebe a altura em **C**, com **Inclinação mínima** em 62.
2. Selecione **Rio sinuoso** e clique em **Água do rio**. Ponha uma **Paleta linear** azul sobre a cor, com essa máscara.
3. Ponha uma **Paleta linear** branca por cima, com a mesma máscara, a altura em **C**, **Inclinação mínima** em 62 e **Suavidade** em 10. O branco só aparece onde a água é íngreme: as quedas.
4. Adicione **Superfície** com a altura em **A** e a última cor em **B**.

As quedas d'água fazem parte do relevo e da cor. Para ver água em movimento, adicione na engine, por exemplo com um sistema de partículas sobre as áreas brancas.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Nenhuma queda d'água | o rio corre ao longo dos degraus, sem cruzar | mude a **Semente** ou a direção das camadas |
| Árvores nas paredes | a **Altura das copas** as esconde, ou o granito começa íngreme demais | baixe a **Inclinação mínima** do granito |
| Tudo é floresta | a **Umidade** é alta em todo lugar | baixe a **Umidade** ou suba **Zonas mortas** |

## Veja também

- [Rocha](../terrain/rock.md)
- [Areia, rios sinuosos e plantas](../terrain/sand-rivers-plants.md)
- [Um rio cortando um vale](river.md)
