# Deslizamento

Faz o terreno íngreme cair e se juntar no pé da encosta.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Deslizamento` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Escolha o **Tipo**: **Encosta de cascalho** mantém as cristas afiadas e **Assentar no ângulo** acomoda todas as encostas.
4. **O que você vê:** encostas de pedras soltas abaixo dos paredões.

## Como usar

![Deslizamento: antes à esquerda, depois à direita](/images/nodes/talusYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 50 | 0–100 | Quanto material cai. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Tipo** | Alisar (node novo: Assentar no ângulo) | Alisar, Encosta de cascalho, Assentar no ângulo | **Alisar** suaviza todas as encostas. **Encosta de cascalho** junta pedras abaixo dos paredões. **Assentar no ângulo** acomoda todo o chão no ângulo de repouso. |
| **Ângulo de repouso** | 45 | 0–100 | O quanto um monte pode ser íngreme, de 0 a 100. Só nos dois últimos tipos. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Erosão, rios, neve e gelo](../terrain/erosion.md#rivers)
- [Todos os nodes](index.md)
