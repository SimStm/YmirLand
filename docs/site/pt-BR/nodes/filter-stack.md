# Pilha de filtros

Roda vários filtros simples em um só node, em ordem.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Pilha de filtros` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Escolha um filtro em **Adicionar filtro**, ajuste a intensidade dele e mova-o para cima ou para baixo na lista.
4. **O que você vê:** o resultado da lista inteira. Aumente **Repetições** para rodar a lista de novo.

## Como usar

![Pilha de filtros: antes à esquerda, depois à direita](/images/nodes/stackYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 100 | 0–100 | Quanto do resultado substitui o terreno original. |
| **Repetições** | 1 | 0–12 | Quantas vezes a lista inteira roda. |
| **Adicionar filtro** | 2 | 0–12 | Até 12 filtros: Térmica, Terraços, Suavizar, Distorcer, Relevo, Girar, Inverter e Espelhar. A caixa desliga cada um. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Organizar um grafo](../projects/organise.md)
- [Todos os nodes](index.md)
