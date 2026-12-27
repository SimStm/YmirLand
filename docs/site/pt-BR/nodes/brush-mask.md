# Pincel

Pinta uma máscara à mão com traços retos.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Pincel` e aperte **Enter**.
2. Ajuste **Limiar** para a largura do pincel e desenhe na imagem 2D.
3. **O que você vê:** um traço branco onde você desenhou. **Limpar traço** recomeça.

## Como usar

![Pincel](/images/nodes/maskPaint.webp)

Ele não tem entrada de terreno, então pode ser o primeiro node do grafo. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limiar** | 25 | 0–100 | Largura do pincel. |
| **Desenhe na imagem** | – | – | Desenhado com o mouse na imagem 2D. **Limpar traço** remove. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Estradas e escultura à mão](../terrain/roads-sculpt.md)
- [Todos os nodes](index.md)
