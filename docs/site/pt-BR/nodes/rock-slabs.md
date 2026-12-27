# Afloramentos

Quebra as encostas em lajes de rocha que saem do chão.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Afloramentos` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Aumente **Quantidade de blocos** e **Tamanho dos blocos**. Aumente **Cobrir o terreno** para ter patamares em todo lugar.
4. **O que você vê:** blocos inclinados nas partes íngremes.

## Como usar

![Afloramentos: antes à esquerda, depois à direita](/images/nodes/slabsYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 60 | 0–100 | Altura das lajes. |
| **Tamanho dos blocos** | 40 | 0–100 | Tamanho de cada laje. |
| **Quantidade de blocos** | 45 | 0–100 | Quantos lugares têm lajes. |
| **Cobrir o terreno** | 0 | 0–100 | Quebra o terreno inteiro em patamares, não só as partes íngremes. |
| **Direção das camadas** | 60 | 0–360° | Direção para onde as lajes se inclinam, como em uma bússola. |
| **Variante** | 0 | 0–999 | Outro resultado com os mesmos ajustes. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Rocha](../terrain/rock.md)
- [Todos os nodes](index.md)
