# Cânion

Uma garganta de rio cortada em um terreno alto.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Cânion` e aperte **Enter**.
2. Mova **Intensidade** para mudar a largura da garganta.
3. **O que você vê:** um planalto com um cânion sinuoso e vales laterais.

## Como usar

![Cânion](/images/nodes/canyon.webp)

Ele não tem entrada de terreno, então pode ser o primeiro node do grafo. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 35 | 0–100 | Largura da garganta. |
| **Tipo** | Clássico (node novo: Natural (cristas e vales)) | Clássico, Natural (cristas e vales) | **Natural** tem vales laterais. **Clássico** é uma forma mais simples, sempre usada em uma grade de mundo. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cânions e desfiladeiros](../tutorials/canyon.md)
- [Todos os nodes](index.md)
