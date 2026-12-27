# Espessura da neve

Dá a profundidade da neve do node simples **Neve** (Modificadores) como máscara.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Espessura da neve` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Ponha **Intensidade** no mesmo valor do node **Neve** simples.
4. **O que você vê:** mais claro onde a neve é mais funda. Para a **Neve** das Simulações, use o mapa **Neve** dela.

## Como usar

![Espessura da neve: antes à esquerda, depois à direita](/images/nodes/snowDepthYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limiar** | 55 | 0–100 | Altura em que a neve começa, a mesma de **Neve**. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Todos os nodes](index.md)
