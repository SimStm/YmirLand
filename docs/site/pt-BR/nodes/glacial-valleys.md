# Vales de geleira

Esculpe o terreno como o gelo: vales largos de fundo redondo.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Vales de geleira` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Escolha o **Tipo** e depois aumente **Intensidade** e **Quantidade de gelo**.
4. **O que você vê:** vales em forma de U, ou um chão arredondado por uma camada larga de gelo.

## Como usar

![Vales de geleira: antes à esquerda, depois à direita](/images/nodes/iceCutYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 60 | 0–100 | A profundidade do corte do gelo. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Tipo** | Vales em U (node novo: Camada larga de gelo) | Vales em U, Camada larga de gelo | **Vales em U** segue os vales. **Camada larga de gelo** cobre e arredonda tudo. |
| **Linha da neve** | 15 | 0–100 | Altura em que o gelo se forma. Só em **Vales em U**. |
| **Quantidade de gelo** | 50 | 0–100 | Espessura do gelo. |
| **Gelo firme** | 25 | 0–100 | O gelo firme fica espesso onde está. O gelo mole se espalha. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Terreno montanhoso](../tutorials/mountains.md)
- [Erosão, rios, neve e gelo](../terrain/erosion.md#rivers)
- [Todos os nodes](index.md)
