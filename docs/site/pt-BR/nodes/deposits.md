# Depósitos

Mostra onde o material solto pararia se as encostas escorregassem.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Depósitos` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Aumente **Limiar** para um deslizamento mais longo.
4. **O que você vê:** branco no pé dos lugares íngremes.

## Como usar

![Depósitos: antes à esquerda, depois à direita](/images/nodes/debrisYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limiar** | 35 | 0–100 | Por quanto tempo as encostas escorregam. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Todos os nodes](index.md)
