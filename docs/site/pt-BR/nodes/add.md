# Somar

Põe um relevo em cima de outro.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Somar` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A** e o relevo que vai ser somado em **B**.
3. Mova **Intensidade** para escolher quanto de **B** é somado.
4. **O que você vê:** a forma de **A** com os morros de **B** por cima.

## Como usar

![Somar: antes à esquerda, depois à direita](/images/nodes/addHeight.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **B** (altura) | O relevo que vai ser somado. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 50 | 0–100 | Parte de **B** que é somada. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Todos os nodes](index.md)
