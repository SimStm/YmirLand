# Traçado

Desenha uma curva suave como máscara, para uma estrada ou um rio.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Traçado` e aperte **Enter**.
2. Desenhe os pontos na imagem 2D e ajuste **Limiar** para a largura.
3. **O que você vê:** uma curva branca que passa pelos pontos. Ligue na máscara de **Estrada**.

## Como usar

![Traçado](/images/nodes/pathYL.webp)

Ele não tem entrada de terreno, então pode ser o primeiro node do grafo. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limiar** | 20 | 0–100 | Largura do caminho. |
| **Desenhe na imagem** | – | – | Desenhado com o mouse na imagem 2D. **Limpar traço** remove. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Estradas e escultura à mão](../terrain/roads-sculpt.md)
- [Todos os nodes](index.md)
