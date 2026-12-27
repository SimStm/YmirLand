# Vale glacial

Uma geleira rápida que desgasta os vales altos. Para vales em U pelo terreno todo, use **Vales de geleira**.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Vale glacial` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Diminua **Linha de neve (%)** para formar mais gelo.
4. **O que você vê:** vales altos um pouco mais largos e lisos.

## Como usar

![Vale glacial: antes à esquerda, depois à direita](/images/nodes/iceYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde o gelo se forma. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 65 | 0–100 | O quanto o gelo desgasta o chão. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Linha de neve (%)** | 55 | 0–100 | Altura em que o gelo se forma. Diminua para ter mais gelo. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Todos os nodes](index.md)
