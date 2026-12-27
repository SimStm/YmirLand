# Camadas de rocha

Mostra as camadas da rocha como degraus nas encostas ou como lâminas longas e inclinadas.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Camadas de rocha` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Escolha o **Tipo** e depois aumente **Intensidade**.
4. **O que você vê:** camadas duras que ficam para fora e camadas macias mais gastas.

## Como usar

![Camadas de rocha: antes à esquerda, depois à direita](/images/nodes/bedsYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Intensidade** | 60 | 0–100 | O quanto as camadas cortam o terreno. |
| **Tipo** | Degraus (node novo: Lâminas inclinadas) | Degraus, Lâminas inclinadas | **Degraus** segue a altitude nas encostas. **Lâminas inclinadas** cruza o terreno inteiro, até o chão plano. |
| **Força do relevo** | 0 | 0–100 | Passa do tamanho natural: em 100 as camadas mudam a forma do terreno. |
| **Espessura** | 25 | 0–100 | Espessura de cada camada. |
| **Contraste de dureza** | 55 | 0–100 | Diferença entre as camadas duras e as macias. |
| **Inclinação das camadas** | 12 | 0–60° | Ângulo das camadas. 0 é nivelado. |
| **Direção das camadas** | 60 (node novo: 20) | 0–360° | Direção da inclinação, como em uma bússola. |
| **Dobras** | 30 | 0–100 | Entorta as camadas, para não ficarem retas. |
| **Variante** | 0 | 0–999 | Outro resultado com os mesmos ajustes. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Cânions e desfiladeiros](../tutorials/canyon.md)
- [Rocha](../terrain/rock.md)
- [Todos os nodes](index.md)
