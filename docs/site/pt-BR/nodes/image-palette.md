# Paleta da imagem

Tira as cores de uma imagem e as espalha por altura.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Paleta da imagem` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A** e a imagem com as cores em **B**.
3. Ligue em **B** uma **Textura** com as cores de que você gosta.
4. **O que você vê:** as cores escuras da imagem nos vales e as claras nos cumes.

## Como usar

![Paleta da imagem: antes à esquerda, depois à direita](/images/nodes/paletteYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **cor**. Ligue em **B** de **Superfície**, ou em uma **Camada de textura**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |
| **B** (cor) | A imagem com as cores. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 50 | 0–100 | Valores baixos descem as cores claras. Valores altos as deixam só nos cumes. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cor](../terrain/colour.md)
- [Todos os nodes](index.md)
