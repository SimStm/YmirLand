# Neve

Põe uma camada simples de neve acima de uma altura. É imediato. Para avalanches, derretimento e vento, use **Neve** do grupo Simulações.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Neve` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Mova **Intensidade** para escolher a altura em que a neve começa.
4. **O que você vê:** neve no terreno suave acima dessa altura, e menos nas encostas íngremes.

## Como usar

![Neve: antes à esquerda, depois à direita](/images/nodes/snowYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 55 | 0–100 | Altura em que a neve começa, do ponto mais baixo ao mais alto. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Terreno montanhoso](../tutorials/mountains.md)
- [Todos os nodes](index.md)
