# Níveis

Muda a faixa e a curva das alturas, como os Níveis de um editor de imagens.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Níveis` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Mova **Gama**: acima de 100 o terreno baixo sobe, e abaixo de 100 ele fica mais plano.
4. **O que você vê:** vales mais largos ou montanhas mais cheias, com o mesmo contorno.

## Como usar

![Níveis: antes à esquerda, depois à direita](/images/nodes/levelsYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Opacidade** | 100 | 0–100 | Quanto da mudança é usado. 0 deixa o terreno como estava. |
| **Usar a faixa inteira** | desligado | ligado, desligado | Usa o ponto mais baixo e o mais alto do terreno como entrada. |
| **Entrada mínima** | 0 | 0–100 | Alturas abaixo disto viram a mais baixa. Some com **Usar a faixa inteira**. |
| **Entrada máxima** | 100 | 0–100 | Alturas acima disto viram a mais alta. Some com **Usar a faixa inteira**. |
| **Gama** | 100 | 10–400 | Curva entre o baixo e o alto. 100 é uma linha reta. |
| **Saída mínima** | 0 | 0–100 | A altura mais baixa do resultado. |
| **Saída máxima** | 100 | 0–100 | A altura mais alta do resultado. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Todos os nodes](index.md)
