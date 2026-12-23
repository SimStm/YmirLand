# Cânions e desfiladeiros

Abra um cânion profundo com camadas de rocha nas paredes, desfiladeiros laterais e um rio no fundo.

[![Assista ao vídeo](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/canyon-pt.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/canyon-pt.mp4)

## TL;DR

1. Comece com o node **Cânion** em 30, ponha **Altitude máxima** em 480 e use **Misturar** com um pouco de **Ruído**.
2. Adicione **Camadas de rocha** com **Tipo** em **Degraus**, para os patamares das paredes.
3. Adicione **Erosão por rios** em 60, para os desfiladeiros laterais, e **Lago** em 14, para o rio.
4. Use uma paleta clara no platô e uma mais vermelha nas paredes íngremes.
5. Pinte a água pela altitude e junte tudo na **Superfície**.

## O que você vai fazer {#result}

![O cânion pronto](/images/ui/tutorial-canyon.webp)

## O cânion {#shape}

1. Crie um projeto. Aperte `Tab` sobre o grafo, digite `Cânion 30` e aperte Enter. Apague **Cristas** e **Térmica**.
2. Na aba **Terreno**, ponha **Altitude máxima** em 480.
3. Adicione **Ruído** em 30 e depois **Misturar** em 25, com o cânion em **A** e o ruído em **B**. O platô deixa de ser plano e a água acha o caminho até o cânion.
4. Adicione **Camadas de rocha** em 100, com **Tipo** em **Degraus**, **Espessura** em 60 e **Contraste de dureza** em 95. As camadas duras ficam como paredes e as moles recuam em patamares.
5. Adicione **Erosão por rios** em 60, com **Tipo** em **Vales abertos**, **Rocha macia** em 10 e **Ângulo de repouso** em 100. Ela abre desfiladeiros laterais e mantém as paredes íngremes.
6. Adicione **Lago** em 14 sobre a rocha com erosão. O nível ocupa o fundo e vira o rio.

| Erosão por rios | O que você vê |
| --- | --- |
| 20 | degraus limpos, um cânion principal |
| 60 | desfiladeiros laterais, camadas perto do fundo |
| 90 | vales largos, quase sem camadas |

## As cores {#colour}

1. Adicione **Cor de satélite** sobre a rocha com erosão, com **Deserto de pedra** e **Saturação** em -30, para o platô.
2. Adicione outra com **Encostas do Atlas**, mais vermelha, e junte as duas com **Camada de textura**: a altura em **C**, **Inclinação mínima** em 20 e **Suavidade** em 18.
3. Adicione **Desgaste da cor** em 60, com a mesma altura em **B**. As bordas gastas clareiam e as fendas escurecem.
4. Para a água, adicione **Cor de satélite** com **Mata boreal** e **Claridade** em -25. Depois uma **Camada de textura**: água em **A**, rocha em **B**, a altura com erosão em **C**, **Altitude mínima** em 14, **Suavidade** em 1 e **Borda irregular** em 0.
5. Adicione **Superfície**, com o lago em **A** e essa cor em **B**.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Lâminas inclinadas e longas em vez de degraus | **Tipo** está em **Lâminas inclinadas** | mude para **Degraus** |
| O rio se parte em lagoas | o nível está abaixo das partes altas do fundo | aumente o **Lago** e a **Altitude mínima** no mesmo valor |
| Cor de água nas margens | os dois níveis são diferentes | use o mesmo número em **Lago** e **Altitude mínima** |

## Veja também

- [Rocha](../terrain/rock.md)
- [Cor](../terrain/colour.md)
- [Terreno montanhoso](mountains.md)
