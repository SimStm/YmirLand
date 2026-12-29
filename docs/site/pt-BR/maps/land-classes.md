# Classes do chão: água, areia, floresta e cidade

Traga com um lugar real o mapa do que cobre o chão, para as texturas na Unity saberem o que é floresta e o que é campo.

## TL;DR

1. Em **Mapa real**, ligue **Classes do chão** antes de importar.
2. Olhe as porcentagens embaixo do botão: elas dizem do que a área é feita.
3. Exporte com **Blocos Unity**. As classes vão junto, um arquivo por bloco.
4. Na Unity, o [Terrain Builder](../export/unity-builder.md) pinta uma textura para cada classe.

## O que vem {#classes}

Uma foto de cima não separa uma floresta escura de um campo molhado, nem uma praia de um estacionamento. O ESA WorldCover separa: satélites olharam cada lugar várias vezes em 2021, e cada quadrado de 10 m tem uma classe.

| Classe | De onde vem |
| --- | --- |
| Água, grama, arbustos, árvores, plantação, construções, neve, área alagada | a classe do WorldCover |
| Areia | chão aberto perto da água, ou com cor de areia |
| Rocha | chão aberto inclinado, ou com cor de rocha |
| Solo | o resto do chão aberto |

- O WorldCover tem uma classe só para todo chão aberto. O YmirLand divide essa classe com a inclinação, a margem da água e a foto.
- Chão aberto cercado de construções conta como cidade: quase sempre são quintais e estacionamentos.
- Mangue conta como árvore, e musgo como grama.

Uma [região grande](regions.md) sempre traz as classes quando é exportada para a Unity.

## Corrigir um lugar {#correct}

1. No grafo, selecione **Classes do chão**.
2. Aumente **Limpar manchas** para tirar quadrados soltos.
3. Para mudar um lugar, pinte uma **Máscara**, ligue-a e escolha a classe nova em **Trocar por**.
4. Para mudar uma classe só, escolha-a em **Classe a trocar**.

**Máscara de classe** transforma uma classe em máscara, para usar com qualquer outro node: mais erosão onde há solo, ou uma cor só em cima da floresta.

## Arquivos {#files}

| Arquivo | O que é |
| --- | --- |
| `unity/tiles/<coluna>_<linha>.land.png` | imagem cinza de 8 bits: o valor de cada pixel é o número da classe. A primeira linha é o norte |
| `unity/land.png` | a área inteira em uma imagem, em cores |
| `unity/land.json` | número, nome, cor e porcentagem de cada classe, a fonte e o crédito |

Leia estes arquivos em qualquer engine. Redimensione sem suavizar: entre água (1) e solo (3) não existe areia.

## Crédito {#credit}

O ESA WorldCover é gratuito, também para jogos comerciais, com a licença CC BY 4.0. Ponha esta linha nos seus créditos: "© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium".

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| "As classes do chão não vieram" | o servidor não respondeu | importe de novo; o resto da área fica completo sem elas |
| Falta uma rua ou um lago novo | o mapa é de 2021 | pinte uma máscara e escolha a classe |
| Quadrados de 10 m nas bordas | é o tamanho da medida | no Terrain Builder, aumente **Ragged** e **Border** |
| Sem classes perto dos polos | o WorldCover vai de 60° S a 83° N | use as cores da foto como fonte das texturas |

## Relacionados

- [Terrain Builder na Unity](../export/unity-builder.md)
- [Regiões grandes](regions.md)
- [Fontes do mapa](sources.md)
