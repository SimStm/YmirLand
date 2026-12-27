# Vegetação em cadeia

Faz crescer capim, arbustos, árvores jovens e floresta madura, um depois do outro.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Vegetação em cadeia` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Aumente **Cobertura das plantas** e **Passos** e depois ajuste **Limite das árvores**.
4. **O que você vê:** o chão um pouco mais alto embaixo das árvores, e um mapa para cada tipo de planta.

## Como usar

![Vegetação em cadeia: antes à esquerda, depois à direita](/images/nodes/plantsYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde as plantas podem viver. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Cobertura das plantas** | 65 | 0–100 | Quanto do chão recebe plantas. |
| **Passos** | 12 | 1–48 | Tempo para as plantas crescerem. |
| **Limite das árvores** | 75 | 0–100 | Altura acima da qual as árvores não crescem. |
| **Linha da água** | 0 | 0–100 | Altura da água. Nada cresce abaixo dela. |
| **Umidade** | 55 | 0–100 | Água no chão. O chão seco fica com capim e arbustos. |
| **Tamanho dos grupos** | 50 | 0–100 | Tamanho dos grupos de plantas. |
| **Zonas mortas** | 35 | 0–100 | Clareiras abertas por tempestades, fogo e seca. |
| **Altura das copas** | 50 | 0–100 | O quanto as árvores sobem o chão. 0 faz só os mapas. |
| **Sol vem de** | 180 | 0–360° | Direção do sol: 180 é sul. As encostas voltadas para ele são mais secas. |
| **Variante** | 0 | 0–999 | Outro resultado com os mesmos ajustes. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Mapas desta simulação

Clique em um mapa em Propriedades para adicioná-lo como máscara. Ele usa a mesma simulação, então nada é calculado duas vezes.

- **Floresta madura**
- **Árvores jovens**
- **Arbustos**
- **Capim**
- **Zonas mortas**

## Relacionados

- [Floresta, paredões e quedas d'água](../tutorials/forest.md)
- [Areia, rios sinuosos e plantas](../terrain/sand-rivers-plants.md#dunes-rivers-plants)
- [Todos os nodes](index.md)
