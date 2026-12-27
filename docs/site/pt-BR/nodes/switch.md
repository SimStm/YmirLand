# Condição

Deixa passar um entre dois terrenos, para comparar duas versões com um só controle.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Condição` e aperte **Enter**.
2. Ligue o primeiro terreno em **A** e o segundo terreno em **B**.
3. Ponha **Intensidade** abaixo de 50 para **A**, ou em 50 ou mais para **B**.
4. **O que você vê:** só o terreno escolhido. O outro nem é calculado.

## Como usar

![Condição: antes à esquerda, depois à direita](/images/nodes/switchYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O primeiro terreno. |
| **B** (altura) | O segundo terreno. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 0 | 0–100 | Abaixo de 50 usa **A**. De 50 para cima usa **B**. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Organizar um grafo](../projects/organise.md)
- [Todos os nodes](index.md)
