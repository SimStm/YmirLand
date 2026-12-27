# Transladar

Desliza o terreno para leste ou para oeste.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Transladar` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Mova **Intensidade**: 50 é o centro, menos vai para oeste e mais vai para leste.
4. **O que você vê:** o relevo em outro lugar. A borda preenche o espaço que sobra.

## Como usar

![Transladar: antes à esquerda, depois à direita](/images/nodes/moveYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 55 | 0–100 | Posição de oeste a leste. Em 50 nada se move. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md)
- [Todos os nodes](index.md)
