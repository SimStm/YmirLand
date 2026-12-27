# Erosão hidráulica

Acompanha a chuva, a água em movimento e a lama, um passo por vez. Dá detalhe fino, e você pode parar e continuar.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Erosão hidráulica` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Ponha 24 **Passos** e compare **Chuva** em 30 e em 80.
4. **O que você vê:** canais pequenos e lama que assenta nos lugares baixos.

## Como usar

![Erosão hidráulica: antes à esquerda, depois à direita](/images/nodes/hydroYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde a chuva cai. A água pode depois correr para fora. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 55 | 0–100 | Quanto chão a água consegue levar. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Erosão em escala ampla** | 0 | 0–100 | Soma uma erosão larga e suave à fina. |
| **Chuva** | 50 | 0–100 | Água que cai a cada passo. |
| **Evaporação (%)** | 4 | 0–100 | Água que se perde a cada passo. Valores altos largam a lama mais cedo. |
| **Guardar etapa** | – | – | **Guardar etapa** mantém o resultado até ali, para você mudar os ajustes e **Continuar** a partir dele. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md#rain)
- [Todos os nodes](index.md)
