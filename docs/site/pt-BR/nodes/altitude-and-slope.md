# Altitude e inclinação

Seleciona o terreno por altitude, por inclinação e pela direção da encosta, tudo em um node.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Altitude e inclinação` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Ajuste a altitude mínima e máxima e a inclinação mínima e máxima.
4. **O que você vê:** branco só onde todas as condições valem, com uma borda natural.

## Como usar

![Altitude e inclinação: antes à esquerda, depois à direita](/images/nodes/rangeYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |
| **Máscara** | Opcional: outra máscara que limita esta. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Borda irregular** | 35 | 0–100 | O quanto a borda da seleção é irregular. |
| **Altitude mínima** | 0 | 0–100 | Deixa de fora o terreno mais baixo do que isto. 0 não tira nada. |
| **Altitude máxima** | 100 | 0–100 | Deixa de fora o terreno mais alto do que isto. 100 não tira nada. |
| **Inclinação mínima** | 0 | 0–100 | Deixa de fora o terreno mais plano do que isto. Aumente para ficar só com as encostas. |
| **Inclinação máxima** | 100 | 0–100 | Deixa de fora o terreno mais íngreme do que isto. Diminua para ficar só com os lugares planos. |
| **Suavidade** | 12 | 0–100 | Largura da passagem na borda. |
| **Direção da encosta** | 0 | 0–360° | Direção para onde a encosta olha: 0 é norte e 90 é leste. |
| **Abertura** | 180 | 1–180° | Ângulo aceito para cada lado dessa direção. 180 aceita todas. |
| **Tamanho das manchas** | 50 | 0–100 | Tamanho das manchas irregulares na borda. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cor](../terrain/colour.md#surface)
- [Todos os nodes](index.md)
