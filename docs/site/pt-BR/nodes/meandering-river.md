# Rio sinuoso

Acha o rio mais longo do terreno e deixa as curvas crescerem, andarem e se soltarem.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Rio sinuoso` e aperte **Enter**.
2. Ligue o terreno que vai mudar em **A**.
3. Ajuste **Largura do rio** e depois aumente **Tempo de movimento**.
4. **O que você vê:** um rio sinuoso em uma várzea plana, com leitos antigos ao lado.

## Como usar

![Rio sinuoso: antes à esquerda, depois à direita](/images/nodes/meanderYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai mudar. |
| **Máscara** | Opcional: onde as margens podem ceder. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Tempo de movimento** | 50 | 0–100 | Por quanto tempo o rio se move. Valores altos criam curvas maiores e mais leitos antigos. |
| **Passos** | 12 | 1–48 | Por quanto tempo a simulação roda. Mais passos demoram mais. |
| **Número de rios** | 1 | 1–4 | Quantos rios mover, a começar pelo mais longo. |
| **Largura do rio** | 40 | 0–100 | Largura do rio, que também define o tamanho das curvas. |
| **Profundidade** | 50 | 0–100 | Profundidade do leito do rio. |
| **Encostas firmes** | 40 | 0–100 | Mantém o rio dentro do vale. |
| **Variante** | 0 | 0–999 | Outro resultado com os mesmos ajustes. |

**Variáveis e resolução** e **Ignorar efeito** funcionam igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Mapas desta simulação

Clique em um mapa em Propriedades para adicioná-lo como máscara. Ele usa a mesma simulação, então nada é calculado duas vezes.

- **Água do rio**
- **Leitos antigos**
- **Lagoas de meandro**
- **Várzea**
- **Bancos de areia**

## Relacionados

- [Um rio cortando um vale](../tutorials/river.md)
- [Areia, rios sinuosos e plantas](../terrain/sand-rivers-plants.md#dunes-rivers-plants)
- [Todos os nodes](index.md)
