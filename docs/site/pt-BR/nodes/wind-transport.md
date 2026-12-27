# Areia ao vento

Faz o material solto escorrer de oeste para leste, como um vento constante. Para dunas de verdade, use **Dunas ao vento**.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Areia ao vento` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Aumente **Intensidade** aos poucos.
4. **O que você vê:** lados oeste que se gastam e lados leste que recebem o material.

## Como usar

![Areia ao vento: antes à esquerda, depois à direita](/images/nodes/sandYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 25 | 0–100 | Por quanto tempo o vento sopra. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Areia, rios sinuosos e plantas](../terrain/sand-rivers-plants.md)
- [Todos os nodes](index.md)
