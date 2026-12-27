# Por inclinação

Seleciona o terreno íngreme.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Por inclinação` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Aumente **Limiar** para ficar só com os lugares mais íngremes.
4. **O que você vê:** branco nos paredões e preto no chão plano.

## Como usar

![Por inclinação: antes à esquerda, depois à direita](/images/nodes/slopeYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limiar** | 35 | 0–100 | O quanto o chão precisa ser íngreme. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cor](../terrain/colour.md)
- [Todos os nodes](index.md)
