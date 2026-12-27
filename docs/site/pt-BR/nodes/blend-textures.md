# Mesclar texturas

Mistura duas cores com uma máscara ou em partes iguais.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Mesclar texturas` e aperte **Enter**.
2. Ligue a primeira cor em **A** e a segunda cor em **B**.
3. Ligue uma máscara, ou mova **Intensidade** sem ela.
4. **O que você vê:** a cor de **B** onde a máscara é branca, e a de **A** no restante.

## Como usar

![Mesclar texturas: antes à esquerda, depois à direita](/images/nodes/blendYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **cor**. Ligue em **B** de **Superfície**, ou em uma **Camada de textura**.

| Entrada | O que ligar |
| --- | --- |
| **A** (cor) | A primeira cor. |
| **B** (cor) | A segunda cor. |
| **Máscara** | Opcional: onde **B** aparece. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 100 | 0–100 | Parte de **B**. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cor](../terrain/colour.md)
- [Todos os nodes](index.md)
