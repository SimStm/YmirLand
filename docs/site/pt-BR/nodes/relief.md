# Relevo

Deixa o relevo inteiro mais alto ou mais baixo.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Relevo` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Mova **Intensidade**: 50 mantém a altura, 25 corta pela metade e 100 dobra.
4. **O que você vê:** as mesmas formas com mais ou menos altura.

## Como usar

![Relevo: antes à esquerda, depois à direita](/images/nodes/scaleYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 65 | 0–100 | Altura do relevo. 50 deixa como estava. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md)
- [Todos os nodes](index.md)
