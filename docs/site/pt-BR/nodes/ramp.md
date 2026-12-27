# Rampa

Uma ladeira, um cone ou uma cúpula simples. Use para inclinar um terreno ou montar uma forma à mão.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Rampa` e aperte **Enter**.
2. Escolha a **Forma**. Para uma ladeira, ajuste **Sobe para**.
3. **O que você vê:** uma superfície lisa. Junte com um terreno em **Combinar alturas** para incliná-lo.

## Como usar

![Rampa](/images/nodes/gradientYL.webp)

Ele não tem entrada de terreno, então pode ser o primeiro node do grafo. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Altura** | 60 | 0–100 | Altura da forma, em relação à **Altitude máxima**. |
| **Forma** | Inclinação | Inclinação, Cone, Cúpula | Uma ladeira para um lado, um cone pontudo ou uma cúpula redonda. |
| **Sobe para** | 90 | 0–360° | Direção em que a ladeira sobe: 90 é leste. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Todos os nodes](index.md)
