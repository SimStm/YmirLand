# Mistura tripla

Mistura três terrenos com um só controle.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Mistura tripla` e aperte **Enter**.
2. Ligue o primeiro terreno em **A**, o segundo terreno em **B** e o terceiro terreno em **C**.
3. Mova **Intensidade**: valores baixos mostram a média de **A** e **B**, e valores altos mostram **C**.
4. **O que você vê:** um terreno que leva parte das três formas.

## Como usar

![Mistura tripla: antes à esquerda, depois à direita](/images/nodes/combineYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O primeiro terreno. |
| **B** (altura) | O segundo terreno. |
| **C** (altura) | O terceiro terreno. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 45 | 0–100 | Parte de **C** no resultado. O restante é a média de **A** e **B**. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md)
- [Todos os nodes](index.md)
