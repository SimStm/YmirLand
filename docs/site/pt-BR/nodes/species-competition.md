# Competição de espécies

Pinta o terreno com árvores e capim que disputam espaço.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Competição de espécies` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Mova **Umidade**: valores altos dão mais árvores e valores baixos mais capim.
4. **O que você vê:** floresta verde escura, capim verde claro e chão nu nas encostas.

## Como usar

![Competição de espécies: antes à esquerda, depois à direita](/images/nodes/ecologyYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **cor**. Ligue em **B** de **Superfície**, ou em uma **Camada de textura**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |
| **Máscara** | Opcional: onde as plantas podem viver. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Umidade** | 60 | 0–100 | Valores altos ajudam as árvores e valores baixos ajudam o capim. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Nível do mar (%)** | 18 | 0–100 | Altura do mar, do ponto mais baixo ao mais alto. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md#rain)
- [Todos os nodes](index.md)
