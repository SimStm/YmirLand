# Paisagens realistas

Seis modelos da biblioteca montam paisagens como a natureza faz. Abra um deles ou copie a ideia para o seu grafo.

## TL;DR

1. Na biblioteca, clique em **Serra**, **Picos nevados**, **Geleira**, **Cânion**, **Vulcão** ou **Terras erodidas**.
2. Na aba **Terreno** de Propriedades, mude a **Semente** até gostar da forma.
3. Aumente a **Resolução** quando a forma estiver certa: as cristas ficam mais finas e a forma continua a mesma.

## O que deixa o terreno real {#why}

| Faça | Por quê |
| --- | --- |
| Comece com poucas massas grandes: **Ruído** de 5 a 15 | a erosão desenha as cristas; detalhe na base vira bagunça |
| Mantenha **Altitude máxima** perto de um quarto da largura | terreno mais alto dobra como uma cortina |
| Use **Erosão por rios** com **Tipo** em **Vales abertos**, de 60 a 75 | as cristas se dividem na descida, como as reais |
| Termine com **Vales de geleira** ou **Encher os vales** | os vales ganham fundo calmo e as dobras ficam suaves |
| Deixe a inclinação escolher a cor, com **Camada de textura** | a rocha fica nas paredes e o verde no terreno suave |

::: info Bom saber
**Natural (cristas e vales)**, nas formas de partida, já vem com vales. Serve bem para morros baixos. Para montanhas altas, comece pelo **Ruído** e deixe o trabalho para a **Erosão por rios**.
:::

## Serra {#highlands}

![Vales verdes sob uma serra nevada](/images/ui/land-highlands.webp)

**Montanha** misturada com **Ruído**, erosão por rios com **Encher os vales** em 40 e vales de geleira leves. Neve só acima de dois terços da altura.

## Picos nevados {#snowy-peaks}

![Picos agudos cobertos de neve](/images/ui/land-snow.webp)

A mesma receita sem a montanha na base, mais alta, com **Linha da neve** em 40. A neve desliza das paredes e mostra a rocha.

## Geleira {#glacier}

![Vales cheios de gelo](/images/ui/land-glacier.webp)

**Vales de geleira** em 55 abrem calhas largas. Na **Neve**, **Cobrir o detalhe** em 65 e um **Ângulo de repouso** baixo deixam o gelo ocupar essas calhas.

## Cânion {#canyon}

![Um cânion com um rio no fundo](/images/ui/land-canyon.webp)

**Camadas de rocha** antes da erosão e **Lago** para o rio. [Cânions e desfiladeiros](../tutorials/canyon.md) monta um passo a passo.

## Vulcão {#volcano}

![Um vulcão com cratera nevada e floresta na base](/images/ui/land-volcano.webp)

**Vulcão** com um pouco de **Ruído**, para o cone não ficar perfeito. A erosão por rios fica em 38, com **Rocha macia** em 80: ravinas sem dobras fundas.

## Terras erodidas {#badlands}

![Morros secos cortados por ravinas](/images/ui/land-badlands.webp)

Erosão por rios forte em terreno baixo e depois **Camadas de rocha** em 45. A altitude máxima é só 320.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| As montanhas parecem uma cortina dobrada | o terreno é alto demais para a largura | diminua **Altitude máxima** para perto de um quarto da largura |
| Tudo fica coberto de pequenas ondulações | a base tem detalhe demais | diminua **Ruído** para um valor entre 5 e 15 |

## Veja também

- [Terreno montanhoso](../tutorials/mountains.md)
- [Erosão, rios e neve](erosion.md)
- [Terrenos grandes](large-terrains.md)
