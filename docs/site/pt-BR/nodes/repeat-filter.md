# Repetir filtro

Roda o filtro **Térmica** várias vezes em um só node.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Repetir filtro` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Mova **Intensidade** para escolher o número de passadas, até 20.
4. **O que você vê:** encostas suaves, sem uma fila de nodes iguais.

## Como usar

![Repetir filtro: antes à esquerda, depois à direita](/images/nodes/repeatYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 3 | 0–100 | Número de passadas. 100 são 20 passadas. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md)
- [Todos os nodes](index.md)
