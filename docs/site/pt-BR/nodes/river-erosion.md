# Erosão por rios

Deixa os rios cortarem o terreno até os vales se juntarem. É o node que faz uma paisagem parecer real.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Erosão por rios` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Deixe o **Tipo** em **Vales abertos** e aumente **Intensidade** até perto de 60.
4. **O que você vê:** vales que se encontram como galhos de uma árvore, e cristas limpas entre eles.

## Como usar

![Erosão por rios: antes à esquerda, depois à direita](/images/nodes/erodeYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 55 | 0–100 | A força do corte dos rios. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Tipo** | Ravinas finas (node novo: Vales abertos) | Ravinas finas, Vales abertos | **Vales abertos** faz planícies limpas e vales largos. **Ravinas finas** faz muitos canais estreitos. |
| **Vales grandes** | 60 | 0–100 | Largura dos vales principais. |
| **Vales finos** | 60 | 0–100 | Força dos vales pequenos nas encostas. |
| **Corte vertical** | 50 | 0–100 | A profundidade a que os rios chegam. |
| **Depósito** | 40 | 0–100 | Quanto material assenta no caminho. |
| **Encher os vales** | 0 | 0–100 | Espalha o material em fundos de vale planos. |
| **Rocha macia** | 40 | 0–100 | Arredonda as encostas. Valores baixos mantêm a rocha dura e afiada. |
| **Ângulo de repouso** | 45 | 0–100 | O quanto uma encosta pode ser íngreme antes de escorregar. É uma escala de 0 a 100, não graus. |
| **Variante** | 0 | 0–999 | Outro resultado com os mesmos ajustes. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Mapas desta simulação

Clique em um mapa em Propriedades para adicioná-lo como máscara. Ele usa a mesma simulação, então nada é calculado duas vezes.

- **Fluxo**
- **Desgaste**
- **Depósitos**

## Relacionados

- [Terreno montanhoso](../tutorials/mountains.md)
- [Erosão, rios, neve e gelo](../terrain/erosion.md#rivers)
- [Todos os nodes](index.md)
