# Oclusão

Escurece os vãos, onde chega menos luz do céu.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Oclusão` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Mova **Limiar** para escolher o tamanho dos vãos.
4. **O que você vê:** branco no terreno aberto e escuro nos lugares estreitos.

## Como usar

![Oclusão: antes à esquerda, depois à direita](/images/nodes/aoYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limiar** | 40 | 0–100 | Tamanho dos vãos que escurecem. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cor](../terrain/colour.md)
- [Todos os nodes](index.md)
