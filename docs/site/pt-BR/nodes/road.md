# Estrada

Nivela o chão ao longo de um caminho, para fazer o leito de uma estrada.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Estrada` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Desenhe o caminho na imagem 2D, ou ligue um node **Traçado** em **Máscara**.
4. **O que você vê:** uma inclinação constante no caminho, misturada com o chão dos lados.

## Como usar

![Estrada: antes à esquerda, depois à direita](/images/nodes/roadYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: um caminho de outro node. Ele substitui o que foi desenhado aqui. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 50 | 0–100 | Largura da estrada, quando você desenha o caminho neste node. |
| **Desenhe na imagem** | – | – | Desenhado com o mouse na imagem 2D. **Limpar traço** remove. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Estradas e escultura à mão](../terrain/roads-sculpt.md)
- [Todos os nodes](index.md)
