# Profundidade da água

Dá a profundidade da água de uma inundação como máscara.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Profundidade da água` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Use os mesmos ajustes do node **Inundação** ao lado.
4. **O que você vê:** branco onde a água é funda. O branco total chega em 12% da altura do terreno.

## Como usar

![Profundidade da água: antes à esquerda, depois à direita](/images/nodes/depthYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |
| **Máscara** | Opcional: onde a chuva cai. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 40 | 0–100 | A mesma intensidade da inundação a que ele pertence. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Chuva** | 50 | 0–100 | Água que cai a cada passo. |
| **Evaporação (%)** | 4 | 0–100 | Água que se perde a cada passo. Valores altos largam a lama mais cedo. |
| **Guardar etapa** | – | – | **Guardar etapa** mantém o resultado até ali, para você mudar os ajustes e **Continuar** a partir dele. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md#rain)
- [Todos os nodes](index.md)
