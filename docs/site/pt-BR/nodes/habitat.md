# Habitat

Seleciona o terreno plano perto de uma altitude, onde um tipo de planta viveria.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Habitat` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Ponha **Limiar** na altitude que você quer.
4. **O que você vê:** branco no terreno suave dessa altitude, sumindo para cima e para baixo.

## Como usar

![Habitat: antes à esquerda, depois à direita](/images/nodes/biomeYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limiar** | 50 | 0–100 | Altitude no meio da seleção. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Areia, rios sinuosos e plantas](../terrain/sand-rivers-plants.md)
- [Todos os nodes](index.md)
