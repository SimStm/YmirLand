# Fraturas

Abre fendas na rocha e pode deslocar os blocos entre elas.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Fraturas` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Ajuste **Células por lado** para a quantidade de fendas e depois aumente **Blocos deslocados**.
4. **O que você vê:** uma rede de fendas, com alguns blocos mais baixos ou inclinados.

## Como usar

![Fraturas: antes à esquerda, depois à direita](/images/nodes/jointsYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Profundidade** | 45 | 0–100 | Profundidade das fendas. |
| **Células por lado** | 9 | 2–60 | Quantidade de blocos grandes em um lado. |
| **Largura das fendas** | 25 | 0–100 | Largura das fendas. |
| **Blocos deslocados** | 0 (node novo: 35) | 0–100 | O quanto cada bloco afunda e se inclina sozinho. |
| **Dobras** | 45 | 0–100 | Entorta as fendas, para não ficarem retas. |
| **Variante** | 0 | 0–999 | Outro resultado com os mesmos ajustes. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Rocha](../terrain/rock.md)
- [Todos os nodes](index.md)
