# Transpor relevo

Copia um pedaço redondo de um terreno para outro e mistura a borda.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Transpor relevo` e aperte **Enter**.
2. Ligue o terreno que recebe o pedaço em **A** e o terreno de onde sai o pedaço em **B**.
3. Ponha **Origem X** e **Origem Y** no pedaço que você quer e **Destino X** e **Destino Y** no lugar dele.
4. **O que você vê:** a montanha de **B** em pé sobre o terreno de **A**.

## Como usar

![Transpor relevo: antes à esquerda, depois à direita](/images/nodes/transferYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que recebe o pedaço. |
| **B** (altura) | O terreno de onde sai o pedaço. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 100 | 0–100 | Quanto do relevo copiado é somado. |
| **Origem X** | 50 | 0–100 | Centro do pedaço em **B**, de oeste a leste. |
| **Origem Y** | 50 | 0–100 | Centro do pedaço em **B**, de norte a sul. |
| **Destino X** | 68 | 0–100 | Centro do lugar em **A**, de oeste a leste. |
| **Destino Y** | 50 | 0–100 | Centro do lugar em **A**, de norte a sul. |
| **Raio** | 24 | 1–100 | Tamanho do pedaço, em relação à largura. |
| **Suavização da borda** | 45 | 0–100 | Largura da mistura na borda. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cor](../terrain/colour.md#colors)
- [Todos os nodes](index.md)
