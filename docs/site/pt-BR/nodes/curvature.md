# Curvatura

Separa os vãos das cristas, para pôr sujeira em um e luz na outra.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Curvatura` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Aumente **Limiar** para ter mais contraste.
4. **O que você vê:** branco nos vãos, preto nas cristas e cinza no chão uniforme.

## Como usar

![Curvatura: antes à esquerda, depois à direita](/images/nodes/curvatureYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limiar** | 50 | 0–100 | Contraste entre vãos e cristas. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cor](../terrain/colour.md)
- [Todos os nodes](index.md)
