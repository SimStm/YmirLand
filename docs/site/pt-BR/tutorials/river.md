# Um rio cortando um vale

Faça um vale largo e verde com um rio que serpenteia de um lado para o outro, e pinte a água.

[![Assista ao vídeo](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/river-pt.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/river-pt.mp4)

## TL;DR

1. Comece com **Cristas** naturais e **Altitude máxima** baixa, 180 m.
2. Adicione **Erosão por rios** com **Encher os vales** e **Depósito** altos, para ter um fundo plano.
3. Adicione **Rio sinuoso**. Ele acha a parte baixa e escava as curvas.
4. Clique em **Água do rio** em **Mapas desta simulação** para ter a máscara da água.
5. Pinte solo e água com **Camada de textura** e junte tudo na **Superfície**.

## O que você vai fazer {#result}

![O vale pronto, com o rio](/images/ui/tutorial-river.webp)

## O vale {#valley}

1. Crie um projeto, apague **Térmica** e mude o **Tipo** das **Cristas** para **Natural (cristas e vales)**.
2. Na aba **Terreno**, ponha **Altitude máxima** em 180. Um rio precisa de terreno suave para serpentear.
3. Adicione **Erosão por rios** em 60, com **Depósito** em 70 e **Encher os vales** em 80.

::: info O que observar
Um vale com o fundo largo e quase plano. Se estiver estreito, suba **Encher os vales**.
:::

## O rio {#river}

1. Adicione **Rio sinuoso** em 70. A intensidade é o tempo que o rio teve para se mover.
2. Ponha **Largura do rio** em 60. Ela também define o tamanho das curvas.
3. Em **Mapas desta simulação**, clique em **Água do rio**.

| Tempo de movimento | O que você vê |
| --- | --- |
| 20 | uma linha suave que segue o vale |
| 70 | curvas largas e alguns leitos antigos |
| 100 | voltas fechadas, algumas cortadas como lagos |

## As cores {#colour}

1. Adicione **Cor de satélite** sobre o node do rio com a paleta **Campo de altitude**.
2. Adicione **Paleta linear** sobre a mesma altura e escolha dois azuis, por exemplo `#134a63` e `#23718c`.
3. Adicione **Camada de textura**: o prado em **A**, os azuis em **B**, o mapa do rio em **Máscara**.
4. Adicione **Superfície**, com o node do rio em **A** e a cor em **B**.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| O rio está quase reto | ali o terreno é íngreme | baixe a **Altitude máxima** ou suba **Encher os vales** |
| Azul sobre os morros | a máscara está em outra entrada | conecte **Água do rio** em **Máscara**, não em **C** |
| O rio sai pelo lado errado | ele segue o caminho baixo mais longo deste terreno | mude a **Semente** |

## Veja também

- [Areia, rios sinuosos e plantas](../terrain/sand-rivers-plants.md)
- [Erosão, rios e neve](../terrain/erosion.md)
- [Floresta, paredões e quedas d'água](forest.md)
