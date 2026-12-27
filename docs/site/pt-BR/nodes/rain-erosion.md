# Erosão pluvial

Corta sulcos finos por onde a água da chuva correria. É imediato. Para vales de verdade, use **Erosão por rios**.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Erosão pluvial` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Aumente **Intensidade** até os sulcos aparecerem.
4. **O que você vê:** linhas finas nas encostas, mais fundas onde mais água se junta.

## Como usar

![Erosão pluvial: antes à esquerda, depois à direita](/images/nodes/rainYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 35 | 0–100 | Profundidade dos sulcos. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Todos os nodes](index.md)
