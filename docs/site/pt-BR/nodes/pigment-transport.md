# Pigmento no fluxo

Faz a água da chuva levar as cores de uma textura e misturá-las no caminho.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Pigmento no fluxo` e aperte **Enter**.
2. Ligue o terreno por onde a água corre em **A** e a cor que a água leva em **B**.
3. Ligue uma cor em **B** e depois aumente **Chuva** e **Passos**.
4. **O que você vê:** cores que se espalham morro abaixo onde o chão ficou molhado.

## Como usar

![Pigmento no fluxo: antes à esquerda, depois à direita](/images/nodes/pigmentYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **cor**. Ligue em **B** de **Superfície**, ou em uma **Camada de textura**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno por onde a água corre. |
| **B** (cor) | A cor que a água leva. |
| **Máscara** | Opcional: onde a chuva cai. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 65 | 0–100 | Quanto da cor levada é usado. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Chuva** | 50 | 0–100 | Água que cai a cada passo. |
| **Evaporação (%)** | 4 | 0–100 | Água que se perde a cada passo. Valores altos largam a lama mais cedo. |
| **Guardar etapa** | – | – | **Guardar etapa** mantém o resultado até ali, para você mudar os ajustes e **Continuar** a partir dele. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cor](../terrain/colour.md)
- [Todos os nodes](index.md)
