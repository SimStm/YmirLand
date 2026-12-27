# Cor de satélite

Pinta o terreno com cores naturais medidas em imagens de satélite.

## TL;DR

1. Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `Cor de satélite` e aperte **Enter**.
2. Ligue o terreno que vai ser lido em **A**.
3. Escolha uma das 40 paletas e depois aumente **Variação natural**.
4. **O que você vê:** cores que seguem a altitude, com manchas como em uma paisagem real.

## Como usar

![Cor de satélite: antes à esquerda, depois à direita](/images/nodes/rampYL.webp)

Antes à esquerda e depois à direita. Ele dá uma **cor**. Ligue em **B** de **Superfície**, ou em uma **Camada de textura**.

| Entrada | O que ligar |
| --- | --- |
| **A** (altura) | O terreno que vai ser lido. |
| **Máscara** | Opcional: uma máscara que as cores seguem no lugar do terreno. |

## Ajustes

| Ajuste | Padrão | Faixa | O que faz |
| --- | --- | --- | --- |
| **Variação natural** | 45 | 0–100 | O quanto manchas, vãos e encostas mudam a cor, para ela não seguir a altitude à risca. |
| **Paleta** | – | 40 paletas | As cores, agrupadas por paisagem. |
| **Cores seguem** | Altitude | Altitude, Inclinação, Fluxo, Vãos e cristas | O que as cores seguem. Uma máscara ligada toma o lugar. |
| **Começo da paleta** | 0 | 0–100 | Onde a primeira cor termina. Aumente para ter mais da cor mais baixa. |
| **Fim da paleta** | 100 | 0–100 | Onde a última cor começa. Diminua para ter mais da cor mais alta. |
| **Grão** | 45 | 0–100 | Pontos pequenos que quebram as faixas de cor. |
| **Inverter** | desligado | ligado, desligado | Troca a primeira e a última cor. |
| **Matiz** | 0 | -100–100 | Leva todas as cores em direção a outra. |
| **Saturação** | 0 | -100–100 | Menos deixa mais cinza, mais deixa mais vivo. |
| **Claridade** | 0 | -100–100 | Menos escurece, mais clareia. |

**Variáveis e resolução** funciona igual em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).

## Relacionados

- [Terreno montanhoso](../tutorials/mountains.md)
- [Cor](../terrain/colour.md#surface)
- [Todos os nodes](index.md)
