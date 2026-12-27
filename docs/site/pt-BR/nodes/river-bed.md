# Leito fluvial

Escava um leito por onde passa a maior parte da água da chuva.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Leito fluvial` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Diminua **Limiar** para alcançar riachos menores.
4. **O que você vê:** leitos rasos ao longo dos fluxos principais.

## Como usar

![Leito fluvial: antes à esquerda, depois à direita](/images/nodes/streamYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde a chuva cai. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 70 | 0–100 | Profundidade do leito. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Chuva** | 50 | 0–100 | Água que cai a cada passo. |
| **Evaporação (%)** | 4 | 0–100 | Água que se perde a cada passo. Valores altos largam a lama mais cedo. |
| **Limiar** | 20 | 0–100 | Quanta água um lugar precisa ter para virar leito. |
| **Guardar etapa** | – | – | **Guardar etapa** mantém o resultado até ali, para você mudar os ajustes e **Continuar** a partir dele. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Todos os nodes](index.md)
