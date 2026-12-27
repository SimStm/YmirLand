# Máximo

Junta dois terrenos e fica com o ponto mais alto em cada lugar.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Máximo` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A** e o terreno que vai ser unido em **B**.
3. Deixe **Intensidade** em 100 para uma união completa.
4. **O que você vê:** as duas formas em um terreno só, sem que uma afunde a outra.

## Como usar

![Máximo: antes à esquerda, depois à direita](/images/nodes/maximum.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **B** (altura) | O terreno que vai ser unido. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 100 | 0–100 | 0 é só **A**. 100 é o mais alto dos dois. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Todos os nodes](index.md)
