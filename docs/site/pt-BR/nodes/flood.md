# Inundação

Chove no terreno e dá a superfície da água que se junta.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Inundação` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Aumente **Chuva** e **Passos** para ter mais água.
4. **O que você vê:** água nos vales e nos buracos, cada um com o seu nível.

## Como usar

![Inundação: antes à esquerda, depois à direita](/images/nodes/floodYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde a chuva cai. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 40 | 0–100 | Quanto da chuva conta. 0 é sem água. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Chuva** | 50 | 0–100 | Água que cai a cada passo. |
| **Evaporação (%)** | 4 | 0–100 | Água que se perde a cada passo. Valores altos largam a lama mais cedo. |
| **Guardar etapa** | – | – | **Guardar etapa** mantém o resultado até ali, para você mudar os ajustes e **Continuar** a partir dele. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md#rain)
- [Todos os nodes](index.md)
