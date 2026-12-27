# Montanha

Um maciço no meio do terreno.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Montanha` e aperte **Enter**.
2. Aumente **Intensidade** para uma montanha mais estreita e diminua para uma mais larga.
3. **O que você vê:** uma única montanha, com cristas que descem até uma planície.

## Como usar

![Montanha](/images/nodes/mountain.webp)

Ele não tem entrada de terreno, então pode ser o primeiro node do grafo. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 52 | 0–100 | O quanto a montanha é estreita. Valores baixos a espalham pelo terreno. |
| **Tipo** | Clássico (node novo: Natural (cristas e vales)) | Clássico, Natural (cristas e vales) | **Natural** tem cristas e vales ligados. **Clássico** é uma forma mais simples, sempre usada em uma grade de mundo. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Paisagens realistas](../terrain/landscapes.md)
- [Terreno montanhoso](../tutorials/mountains.md)
- [Todos os nodes](index.md)
