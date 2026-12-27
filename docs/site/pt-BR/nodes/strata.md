# Estratos

Desenha listras por altura, como as camadas de uma parede de rocha.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Estratos` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Aumente **Limiar** para ter mais listras.
4. **O que você vê:** faixas pretas e brancas em volta das montanhas. Use como máscara de uma cor de rocha.

## Como usar

![Estratos: antes à esquerda, depois à direita](/images/nodes/strataYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limiar** | 40 | 0–100 | Quantidade de listras. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Rocha](../terrain/rock.md)
- [Todos os nodes](index.md)
