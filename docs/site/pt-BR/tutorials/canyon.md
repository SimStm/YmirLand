# Cânions e desfiladeiros

Abra um cânion profundo com paredes em degraus, faixas de rocha vermelha e poeira levada até o fundo.

[![Assista ao vídeo](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/canyon-pt.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/canyon-pt.mp4)

## TL;DR

1. Comece com o node **Cânion** e ponha **Altitude máxima** em 450.
2. Adicione **Camadas de rocha** com **Tipo** em **Degraus**, para os patamares das paredes.
3. Adicione uma **Erosão por rios** leve, para os desfiladeiros laterais.
4. Use uma paleta seca no chão e uma vermelha nas paredes íngremes.
5. Adicione **Cor levada pela água** e **Desgaste da cor** e junte tudo na **Superfície**.

## O que você vai fazer {#result}

![O cânion pronto](/images/ui/tutorial-canyon.webp)

## O cânion {#shape}

1. Crie um projeto. Aperte `Tab` sobre o grafo, digite `Cânion 60` e aperte Enter. Apague **Cristas** e **Térmica**.
2. Na aba **Terreno**, ponha **Altitude máxima** em 450.
3. Adicione **Camadas de rocha** em 85, com **Tipo** em **Degraus**, **Espessura** em 65 e **Contraste de dureza** em 80. As camadas duras ficam como paredes e as moles recuam em patamares.
4. Adicione **Erosão por rios** em 20, com **Tipo** em **Vales abertos** e **Depósito** em 60. Ela abre desfiladeiros laterais e deixa detritos ao pé das paredes.

| Erosão por rios | O que você vê |
| --- | --- |
| 0 | degraus limpos, um cânion principal |
| 20 | desfiladeiros laterais, degraus ainda nítidos |
| 60 | vales largos, quase sem degraus |

## As cores {#colour}

1. Adicione **Cor de satélite** com **Encostas do Atlas**, uma paleta marrom e seca.
2. Adicione outra com **Sertão vermelho**, vermelho de deserto, e junte as duas com **Camada de textura**, com a altura em **C** e **Inclinação mínima** em 35.
3. Adicione **Cor levada pela água** em 60, com a cor em **A** e a altura em **B**. O vermelho escorre pelas ravinas.
4. Adicione **Desgaste da cor** em 60, com a mesma altura em **B**. As bordas gastas clareiam e as fendas escurecem.
5. Adicione **Superfície**.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Lâminas inclinadas e longas em vez de degraus | **Tipo** está em **Lâminas inclinadas** | mude para **Degraus** |
| Os degraus sumiram | a erosão é forte e vem depois deles | diminua a **Erosão por rios**, ou ponha antes das **Camadas de rocha** |
| Sem vermelho nas paredes | a **Inclinação mínima** é alta demais para este terreno | diminua, ou suba a **Altitude máxima** |

## Veja também

- [Rocha](../terrain/rock.md)
- [Cor](../terrain/colour.md)
- [Terreno montanhoso](mountains.md)
