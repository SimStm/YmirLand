# Rochas

Cobre o terreno com um padrão regular de blocos. Para lajes naturais, use **Afloramentos**.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Rochas` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Mova **Intensidade** para escolher o tamanho dos blocos.
4. **O que você vê:** blocos altos com sulcos entre eles. Use uma máscara para deixá-los só nas encostas.

## Como usar

![Rochas: antes à esquerda, depois à direita](/images/nodes/rocksYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 45 | 0–100 | Quantidade de blocos. Valores altos os deixam menores. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Rocha](../terrain/rock.md)
- [Todos os nodes](index.md)
