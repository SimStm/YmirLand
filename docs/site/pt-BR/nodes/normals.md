# Normais

Faz um mapa de normais: a direção do chão em forma de cor, para materiais em uma engine.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Normais` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Aumente **Intensidade** para um relevo mais forte.
4. **O que você vê:** uma imagem azul e violeta. São dados para um material, não uma cor para o chão.

## Como usar

![Normais: antes à esquerda, depois à direita](/images/nodes/normalYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **cor**. Ligue em **B** de **Superfície**, ou em uma **Camada de textura**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 50 | 0–100 | Força do relevo no mapa. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Arquivos da exportação](../export/formats.md)
- [Todos os nodes](index.md)
