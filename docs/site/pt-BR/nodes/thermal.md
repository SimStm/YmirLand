# Térmica

Solta as encostas íngremes, que escorregam um pouco e param mais abaixo. É rápido e bom para suavizar um começo irregular.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Térmica` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Aumente **Erosão** aos poucos, a partir de 4.
4. **O que você vê:** picos e vincos afiados ficam mais suaves.

## Como usar

![Térmica: antes à esquerda, depois à direita](/images/nodes/thermal.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Erosão** | 4 | 0–30 | Quantas vezes o chão escorrega. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md#first)
- [Todos os nodes](index.md)
