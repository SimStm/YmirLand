# Mapa da simulação

Lê um dos mapas que uma simulação deixa, como fluxo, neve ou areia.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Mapa da simulação` e aperte **Enter**.
2. Ligue uma das simulações que deixam mapas: **Erosão por rios**, **Neve**, **Queda de rochas**, **Dunas ao vento**, **Rio sinuoso** ou **Vegetação em cadeia** em **A**.
3. Escolha o **Mapa**. O jeito fácil de adicionar este node é clicar em **Mapas desta simulação** na própria simulação.
4. **O que você vê:** uma máscara do que a simulação fez. Nada é calculado duas vezes.

## Como usar

![Mapa da simulação: antes à esquerda, depois à direita](/images/nodes/tapYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | Uma das simulações que deixam mapas: **Erosão por rios**, **Neve**, **Queda de rochas**, **Dunas ao vento**, **Rio sinuoso** ou **Vegetação em cadeia**. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Contraste** | 50 | 0–100 | Valores altos clareiam as partes fracas. 50 deixa o mapa como estava. |
| **Mapa** | Fluxo | Fluxo, Desgaste, Depósitos, Neve, Avalanches, Pedras, Cascalho, Caminhos, Cicatrizes, Areia, Ar calmo, Cristas das dunas, Água do rio, Leitos antigos, Lagoas de meandro, Várzea, Bancos de areia, Floresta madura, Árvores jovens, Arbustos, Capim, Zonas mortas | Qual mapa ler. A lista depende da simulação. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Areia, rios sinuosos e plantas](../terrain/sand-rivers-plants.md)
- [Erosão, rios, neve e gelo](../terrain/erosion.md#rivers)
- [Todos os nodes](index.md)
