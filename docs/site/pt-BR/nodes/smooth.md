# Suavizar

Desfoca o relevo e tira os detalhes pequenos.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Suavizar` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Aumente **Intensidade** até sumir o detalhe que você não quer.
4. **O que você vê:** morros arredondados. Use uma máscara para suavizar só os vales.

## Como usar

![Suavizar: antes à esquerda, depois à direita](/images/nodes/smoothYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 30 | 0–100 | Tamanho do detalhe que é retirado. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md)
- [Todos os nodes](index.md)
