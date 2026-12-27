# Pintar relevo

Sobe ou desce o chão onde você desenha.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Pintar relevo` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Ponha **Intensidade** acima de 50 para subir ou abaixo de 50 para descer, escolha **Largura do pincel** e desenhe na imagem 2D.
4. **O que você vê:** uma crista ou uma vala ao longo da sua linha.

## Como usar

![Pintar relevo: antes à esquerda, depois à direita](/images/nodes/brushYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 40 | 0–100 | Acima de 50 sobe o chão, abaixo de 50 escava. Em 50 nada muda. |
| **Largura do pincel** | 40 | 1–100 | Largura da linha. |
| **Desenhe na imagem** | – | – | Desenhado com o mouse na imagem 2D. **Limpar traço** remove. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Estradas e escultura à mão](../terrain/roads-sculpt.md)
- [Todos os nodes](index.md)
