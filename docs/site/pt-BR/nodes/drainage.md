# Drenagem

Mostra onde a água se junta ao descer.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Drenagem` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Comece em 0 para ver os canais principais e aumente **Limiar** para incluir as encostas que os alimentam.
4. **O que você vê:** linhas brancas ao longo dos riachos.

## Como usar

![Drenagem: antes à esquerda, depois à direita](/images/nodes/flowYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Limiar** | 40 | 0–100 | Valores baixos mostram só os canais principais. Valores altos espalham o branco pelas encostas. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cor](../terrain/colour.md)
- [Todos os nodes](index.md)
