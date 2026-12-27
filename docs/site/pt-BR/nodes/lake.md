# Lago

Enche o terreno de água até um nível.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Lago` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Mova **Intensidade** para escolher o nível da água.
4. **O que você vê:** água plana em todo lugar abaixo desse nível. Dê cor com **Cor de satélite** ou **Cor da água**.

## Como usar

![Lago: antes à esquerda, depois à direita](/images/nodes/waterYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 30 | 0–100 | Nível da água, do ponto mais baixo ao mais alto. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Paisagens realistas](../terrain/landscapes.md)
- [Cânions e desfiladeiros](../tutorials/canyon.md)
- [Todos os nodes](index.md)
