# Células

Divide o chão em células: picos, fendas ou placas.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Células` e aperte **Enter**.
2. Escolha a **Forma** e depois ajuste **Células por lado**.
3. **O que você vê:** um pico, uma fenda ou um degrau plano para cada célula.

## Como usar

![Células](/images/nodes/cellsYL.webp)

Ele não tem entrada de terreno, então pode ser o primeiro node do grafo. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Altura** | 60 | 0–100 | Altura das células, em relação à **Altitude máxima**. |
| **Células por lado** | 8 | 2–64 | Quantidade de células em um lado. |
| **Forma** | Picos | Picos, Fendas, Placas | Um pico em cada célula, fendas entre as células ou uma altura plana por célula. |
| **Irregularidade** | 100 | 0–100 | 0 é uma grade regular e 100 é irregular. |
| **Variante** | 0 | 0–999 | Outro resultado com os mesmos ajustes. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Todos os nodes](index.md)
