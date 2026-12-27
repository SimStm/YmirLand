# Placas de gelo

Dá o gelo flutuante de **Geleira e mar** como máscara.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Placas de gelo` e aperte **Enter**.
2. Ligue o terreno antes da geleira, o mesmo em **A**.
3. Clique em **Copiar ajustes para saídas polares** na geleira, para os dois combinarem.
4. **O que você vê:** placas brancas sobre o mar.

## Como usar

![Placas de gelo: antes à esquerda, depois à direita](/images/nodes/floesYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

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
