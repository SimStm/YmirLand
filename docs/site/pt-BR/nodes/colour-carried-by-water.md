# Cor levada pela água

Faz a água arrastar as cores morro abaixo, pelos riachos.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Cor levada pela água` e aperte **Enter**.
2. Ligue a cor que vai mudar em **A** e o terreno por onde a água corre em **B**.
3. Aumente **Alcance** para rastros mais longos e **Riachos** para ter mais deles.
4. **O que você vê:** rastros de cor que descem das encostas para os vales.

## Como usar

![Cor levada pela água: antes à esquerda, depois à direita](/images/nodes/carryYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **cor**. Ligue em **B** de **Superfície**, ou em uma **Camada de textura**.

| Entrada | O que ligar |
| --- | --- |
| **A** (cor) | A cor que vai mudar. |
| **B** (altura) | O terreno por onde a água corre. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 60 | 0–100 | Quanto da cor levada substitui a original. |
| **Alcance** | 50 | 0–100 | Até onde a cor vai. |
| **Riachos** | 50 | 0–100 | Quantos riachos levam cor. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cor](../terrain/colour.md#surface)
- [Todos os nodes](index.md)
