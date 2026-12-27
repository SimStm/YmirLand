# Misturar

Mistura dois terrenos.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Misturar` e aperte **Enter**.
2. Ligue o primeiro terreno em **A** e o segundo terreno em **B**.
3. Mova **Peso B %**: 0 é só **A** e 100 é só **B**.
4. **O que você vê:** alturas entre os dois terrenos.

## Como usar

![Misturar: antes à esquerda, depois à direita](/images/nodes/mix.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O primeiro terreno. |
| **B** (altura) | O segundo terreno. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Peso B %** | 50 | 0–100 | Parte de **B** no resultado. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cânions e desfiladeiros](../tutorials/canyon.md)
- [Como os nodes funcionam](../terrain/nodes.md#mix)
- [Todos os nodes](index.md)
