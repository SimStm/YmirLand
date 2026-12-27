# Paleta polar

Pinta a terra, o mar e o gelo de **Geleira e mar**.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Paleta polar` e aperte **Enter**.
2. Ligue o terreno antes da geleira, o mesmo em **A**.
3. Clique em **Copiar ajustes para saídas polares** na geleira e ligue este node em **B** de **Superfície**.
4. **O que você vê:** água azul, placas brancas e neve na terra.

## Como usar

![Paleta polar: antes à esquerda, depois à direita](/images/nodes/polarYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **cor**. Ligue em **B** de **Superfície**, ou em uma **Camada de textura**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno antes da geleira, o mesmo. |
| **Máscara** | Opcional: a mesma máscara da geleira. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 65 | 0–100 | A mesma intensidade da geleira a que ele pertence. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Nível do mar (%)** | 30 | 0–100 | Altura do mar, do ponto mais baixo ao mais alto. |
| **Linha de neve (%)** | 45 | 0–100 | Altura em que o gelo se forma. Diminua para ter mais gelo. |
| **Gelo marinho** | 38 | 0–100 | Quanto do mar congela por conta própria. |
| **Tamanho das placas** | 45 | 0–100 | Tamanho das placas flutuantes. |
| **Deriva** | 50 | 0–100 | Até onde as placas vão. |
| **Corrente (°)** | 0 | 0–360° | Direção em que as placas andam: 0 é leste e 90 é sul. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md#polar)
- [Todos os nodes](index.md)
