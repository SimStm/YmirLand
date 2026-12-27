# Material aluvial

Pinta um terreno com canais úmidos e depósitos claros, a partir dos mapas de uma erosão.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Material aluvial` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A** e o mapa de fluxo em **B**.
3. Ligue um node **Mapas da erosão** no fluxo e outro nos depósitos.
4. **O que você vê:** canais escuros, leques de areia e rocha nas encostas.

## Como usar

![Material aluvial: antes à esquerda, depois à direita](/images/nodes/mineralYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **cor**. Ligue em **B** de **Superfície**, ou em uma **Camada de textura**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |
| **B** (máscara) | O mapa de fluxo. |
| **Máscara** | Opcional: o mapa de depósitos. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 85 | 0–100 | Força dos canais e dos depósitos. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Exibição e luz](../view/display.md)
- [Todos os nodes](index.md)
