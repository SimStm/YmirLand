# Canais de rio

Escava canais nos caminhos em que mais água se junta.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Canais de rio` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Aumente **Intensidade** para alcançar também os riachos menores.
4. **O que você vê:** canais no fundo dos vales.

## Como usar

![Canais de rio: antes à esquerda, depois à direita](/images/nodes/riverYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 25 | 0–100 | Quantidade e profundidade dos canais. Valores baixos deixam só os principais. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Todos os nodes](index.md)
