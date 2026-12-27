# Combinar alturas

Junta duas alturas com um entre nove modos, como as camadas de um editor de imagens.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Combinar alturas` e aperte **Enter**.
2. Ligue a primeira altura em **A** e a segunda altura em **B**.
3. Escolha o **Modo**. **O mais alto** une duas formas e **Somar** põe detalhe em um terreno.
4. **O que você vê:** os dois terrenos como um só. Diminua **Opacidade** para trazer o primeiro de volta.

## Como usar

![Combinar alturas: antes à esquerda, depois à direita](/images/nodes/mergeYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | A primeira altura. |
| **B** (altura) | A segunda altura. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Opacidade** | 100 | 0–100 | Quanto da união é usado. 0 deixa **A** como estava. |
| **Modo** | Média | Média, Somar, Subtrair, Multiplicar, Clarear (tela), O mais alto, O mais baixo, Diferença, Sobrepor | Como as duas alturas se juntam. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Todos os nodes](index.md)
