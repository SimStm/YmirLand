# Vazão acumulada

Soma toda a água que passou por cada lugar durante a chuva.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Vazão acumulada` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Aumente **Passos** para a água ter tempo de chegar aos vales.
4. **O que você vê:** branco onde passou mais água.

## Como usar

![Vazão acumulada: antes à esquerda, depois à direita](/images/nodes/runoffYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |
| **Máscara** | Opcional: onde a chuva cai. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 55 | 0–100 | Contraste do mapa. Valores altos também mostram os fluxos pequenos. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Chuva** | 50 | 0–100 | Água que cai a cada passo. |
| **Evaporação (%)** | 4 | 0–100 | Água que se perde a cada passo. Valores altos largam a lama mais cedo. |
| **Guardar etapa** | – | – | **Guardar etapa** mantém o resultado até ali, para você mudar os ajustes e **Continuar** a partir dele. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md#rain)
- [Todos os nodes](index.md)
