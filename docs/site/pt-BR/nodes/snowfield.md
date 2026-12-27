# Neve

Cobre o terreno com neve que desliza, derrete e se junta com o vento.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Neve` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Mova **Linha da neve** até a altura em que a neve começa e depois aumente **Quantidade de neve**.
4. **O que você vê:** neve lisa nas partes altas e rocha à mostra nas faces mais íngremes.

## Como usar

![Neve: antes à esquerda, depois à direita](/images/nodes/snowfieldYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Quantidade de neve** | 50 | 0–100 | Profundidade da neve. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Linha da neve** | 35 | 0–100 | Altura em que a neve começa, do ponto mais baixo ao mais alto. |
| **Suavidade** | 25 | 0–100 | Altura da passagem entre o chão nu e a neve completa. |
| **Ângulo de repouso** | 45 | 0–100 | O quanto uma encosta pode ser íngreme e ainda segurar neve, de 0 a 100. |
| **Avalanches** | 50 | 0–100 | O quanto a neve desliza das partes íngremes. |
| **Derretimento** | 20 | 0–100 | Quanto derrete, mais nas partes baixas e no lado voltado para o sol. |
| **Sol vem de** | 180 | 0–360° | Direção do sol: 180 é sul. |
| **Vento** | 25 | 0–100 | Quanta neve se junta no lado protegido. |
| **Vento vem de** | 270 | 0–360° | Direção de onde vem o vento: 270 é vento oeste. |
| **Cobrir o detalhe** | 0 (node novo: 50) | 0–100 | Deixa a neve funda esconder as rochas e os sulcos de baixo. |
| **Neve funda** | 0 | 0–100 | Até três vezes mais neve. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Mapas desta simulação

Clique em um mapa em Propriedades para adicioná-lo como máscara. Ele usa a mesma simulação, então nada é calculado duas vezes.

- **Neve**
- **Avalanches**

## Relacionados

- [Terreno montanhoso](../tutorials/mountains.md)
- [Erosão, rios, neve e gelo](../terrain/erosion.md#rivers)
- [Todos os nodes](index.md)
