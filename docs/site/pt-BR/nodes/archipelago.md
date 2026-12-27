# Arquipélago

Várias ilhas separadas por terreno baixo, prontas para o mar.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Arquipélago` e aperte **Enter**.
2. Aumente **Intensidade** para ter ilhas menores e mais mar.
3. **O que você vê:** montanhas separadas umas das outras. Adicione **Lago** ou **Geleira e mar** para encher o espaço entre elas.

## Como usar

![Arquipélago](/images/nodes/islands.webp)

Ele não tem entrada de terreno, então pode ser o primeiro node do grafo. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 35 | 0–100 | O quanto falta terra. Valores altos deixam ilhas pequenas e distantes. |
| **Tipo** | Clássico (node novo: Natural (cristas e vales)) | Clássico, Natural (cristas e vales) | **Natural** tem cristas e vales ligados. **Clássico** é uma forma mais simples, sempre usada em uma grade de mundo. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Paisagens realistas](../terrain/landscapes.md)
- [Todos os nodes](index.md)
