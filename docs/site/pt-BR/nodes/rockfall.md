# Queda de rochas

Solta pedras das paredes íngremes e as deixa rolar até parar.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Queda de rochas` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Aumente **Quantidade de entulho** e depois ajuste **Tamanho das pedras** e **Número de pedras**.
4. **O que você vê:** pedras soltas e montes de cascalho abaixo dos paredões.

## Como usar

![Queda de rochas: antes à esquerda, depois à direita](/images/nodes/rockfallYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Quantidade de entulho** | 60 | 0–100 | Quanta rocha se solta. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Ângulo de repouso** | 45 | 0–100 | Paredes mais íngremes do que isto se quebram. Diminua para quebrar mais lugares. De 0 a 100. |
| **Número de pedras** | 50 | 0–100 | Quantidade de pedras, até 120.000. |
| **Tamanho das pedras** | 45 | 0–100 | Tamanho das maiores pedras. Uma pedra menor do que uma amostra conta como cascalho. |
| **Cascalho** | 50 | 0–100 | Quanto material pequeno se junta. |
| **Quique** | 40 | 0–100 | Leva as pedras mais longe e para os lados. |
| **Variante** | 0 | 0–999 | Outro resultado com os mesmos ajustes. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Mapas desta simulação

Clique em um mapa em Propriedades para adicioná-lo como máscara. Ele usa a mesma simulação, então nada é calculado duas vezes.

- **Pedras**
- **Cascalho**
- **Caminhos**
- **Cicatrizes**

## Relacionados

- [Rocha](../terrain/rock.md#rockfall)
- [Todos os nodes](index.md)
