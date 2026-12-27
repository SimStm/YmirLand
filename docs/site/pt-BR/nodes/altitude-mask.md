# Por altitude

Seleciona o terreno acima de uma altura.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Por altitude` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Mova **Limiar** até a altura em que a máscara começa.
4. **O que você vê:** branco nos cumes e preto nos vales.

## Como usar

![Por altitude: antes à esquerda, depois à direita](/images/nodes/altitudeYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limiar** | 48 | 0–100 | Altura em que o branco começa, do ponto mais baixo ao mais alto. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md#branches)
- [Todos os nodes](index.md)
