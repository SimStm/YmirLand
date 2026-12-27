# Ruído

Morros irregulares, sem direção. É o começo mais comum de uma paisagem natural, antes da erosão.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Ruído` e aperte **Enter**.
2. Ajuste **Rugosidade** na aba **Terreno** e depois mova **Intensidade**.
3. **O que você vê:** chão irregular em todo lugar. Adicione **Erosão por rios** em seguida, para criar os vales.

## Como usar

![Ruído](/images/nodes/noise.webp)

Ele não tem entrada de terreno, então pode ser o primeiro node do grafo. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 40 | 0–100 | Tamanho dos morros. Valores altos criam mais morros, e menores. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Paisagens realistas](../terrain/landscapes.md)
- [Terreno montanhoso](../tutorials/mountains.md)
- [Todos os nodes](index.md)
