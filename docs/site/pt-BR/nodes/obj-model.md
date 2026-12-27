# Modelo OBJ

Transforma um modelo 3D em relevo, visto de cima.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Modelo OBJ` e aperte **Enter**.
2. Clique em **Abrir OBJ** e escolha **Eixo vertical** e **Unidade do arquivo**.
3. **O que você vê:** o modelo como parte do chão. Vãos e buracos laterais somem, porque um mapa de altura guarda uma altura por ponto.

## Como usar

![Modelo OBJ](/images/nodes/modelYL.webp)

Ele não tem entrada de terreno, então pode ser o primeiro node do grafo. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Abrir OBJ** | – | OBJ | O modelo. Ele fica salvo dentro do projeto. |
| **Eixo vertical** | Y | Y, Z | O eixo que aponta para cima no arquivo. O Blender usa Z. |
| **Unidade do arquivo** | m | m, cm, mm, ft | A unidade em que o modelo foi feito. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Trazer alturas e modelos de outros programas](../terrain/import.md)
- [Todos os nodes](index.md)
