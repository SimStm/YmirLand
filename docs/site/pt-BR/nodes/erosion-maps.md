# Mapas da erosão

Dá os mapas da **Erosão hidráulica**: lama na água, fluxo, desgaste ou depósitos.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Mapas da erosão` e aperte **Enter**.
2. Ligue o terreno antes da erosão, o mesmo em **A**.
3. Escolha o mapa e clique em **Sincronizar erosão e mapas** para usar os ajustes da erosão ao lado.
4. **O que você vê:** uma máscara de onde a água correu, cavou ou deixou material.

## Como usar

![Mapas da erosão: antes à esquerda, depois à direita](/images/nodes/sedimentYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno antes da erosão, o mesmo. |
| **Máscara** | Opcional: onde a chuva cai, a mesma máscara da erosão. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 55 | 0–100 | A mesma intensidade da erosão a que ele pertence. |
| **Mapas da erosão** | Sedimento suspenso | Sedimento suspenso, Fluxo acumulado, Desgaste, Depósitos | Lama na água, fluxo, chão desgastado ou depósitos. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Erosão em escala ampla** | 0 | 0–100 | Soma uma erosão larga e suave à fina. |
| **Chuva** | 50 | 0–100 | Água que cai a cada passo. |
| **Evaporação (%)** | 4 | 0–100 | Água que se perde a cada passo. Valores altos largam a lama mais cedo. |
| **Guardar etapa** | – | – | **Guardar etapa** mantém o resultado até ali, para você mudar os ajustes e **Continuar** a partir dele. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md#rain)
- [Todos os nodes](index.md)
