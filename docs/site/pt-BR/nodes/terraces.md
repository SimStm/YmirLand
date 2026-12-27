# Terraços

Corta o terreno em degraus planos.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Terraços` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Mova **Níveis − 2**: o terreno ganha esse número de níveis mais dois.
4. **O que você vê:** patamares planos com bordas marcadas entre eles.

## Como usar

![Terraços: antes à esquerda, depois à direita](/images/nodes/terraces.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Níveis − 2** | 8 | 0–100 | Número de degraus menos dois. 8 cria dez degraus. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md#mix)
- [Todos os nodes](index.md)
