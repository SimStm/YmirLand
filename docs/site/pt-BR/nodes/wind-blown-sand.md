# Dunas ao vento

Deixa o vento levar a areia e formar dunas.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Dunas ao vento` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Ajuste **Vento vem de** e aumente **Quantidade de areia**.
4. **O que você vê:** dunas com o lado longo voltado para o vento, e areia atrás dos morros.

## Como usar

![Dunas ao vento: antes à esquerda, depois à direita](/images/nodes/windSandYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde ele age. Branco é o efeito completo e preto é nenhum. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Quantidade de areia** | 45 | 0–100 | De dunas isoladas no chão nu até um mar de areia. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Vento vem de** | 270 | 0–360° | Direção de onde vem o vento: 270 é vento oeste. |
| **Tamanho das dunas** | 35 | 0–100 | Distância entre as cristas. |
| **Vento que muda** | 0 | 0–100 | Faz o vento soprar de dois lados, um por vez, o que quebra as cristas longas. |
| **Variante** | 0 | 0–999 | Outro resultado com os mesmos ajustes. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Mapas desta simulação

Clique em um mapa em Propriedades para adicioná-lo como máscara. Ele usa a mesma simulação, então nada é calculado duas vezes.

- **Areia**
- **Ar calmo**
- **Cristas das dunas**

## Relacionados

- [Areia, rios sinuosos e plantas](../terrain/sand-rivers-plants.md#dunes-rivers-plants)
- [Todos os nodes](index.md)
