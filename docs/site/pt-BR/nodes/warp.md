# Distorcer

Entorta o terreno em ondas, para que formas retas ou regulares pareçam naturais.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Distorcer` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Aumente **Intensidade** aos poucos.
4. **O que você vê:** as mesmas montanhas, puxadas para os lados em curvas.

## Como usar

![Distorcer: antes à esquerda, depois à direita](/images/nodes/warpYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 25 | 0–100 | O quanto o chão se desloca, até 10% da largura. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md)
- [Todos os nodes](index.md)
