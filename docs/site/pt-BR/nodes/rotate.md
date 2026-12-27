# Girar

Gira o terreno em volta do centro.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Girar` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Mova **Intensidade**: 25 é um quarto de volta e 50 é meia volta.
4. **O que você vê:** o mesmo relevo virado para outro lado. Os cantos que ficam vazios recebem a altura mais baixa.

## Como usar

![Girar: antes à esquerda, depois à direita](/images/nodes/rotateYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 25 | 0–100 | Parte de uma volta completa. 100 são 360°. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md)
- [Todos os nodes](index.md)
