# Geleira e mar

Monta um litoral com uma geleira que chega ao mar e se quebra em gelo flutuante.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Geleira e mar` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Ajuste **Nível do mar (%)** e depois diminua **Linha de neve (%)** para ter mais gelo.
4. **O que você vê:** gelo na terra, um mar plano e placas de gelo sobre ele.

## Como usar

![Geleira e mar: antes à esquerda, depois à direita](/images/nodes/glacierYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde o gelo novo se forma. Os pedaços podem flutuar para fora. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 65 | 0–100 | Quanto gelo se forma na terra. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Nível do mar (%)** | 30 | 0–100 | Altura do mar, do ponto mais baixo ao mais alto. |
| **Linha de neve (%)** | 45 | 0–100 | Altura em que o gelo se forma. Diminua para ter mais gelo. |
| **Gelo marinho** | 38 | 0–100 | Quanto do mar congela por conta própria. |
| **Tamanho das placas** | 45 | 0–100 | Tamanho das placas flutuantes. |
| **Deriva** | 50 | 0–100 | Até onde as placas vão. |
| **Corrente (°)** | 0 | 0–360° | Direção em que as placas andam: 0 é leste e 90 é sul. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md#polar)
- [Todos os nodes](index.md)
