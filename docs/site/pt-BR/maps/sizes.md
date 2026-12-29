# Tamanhos no mapa: lado, área e escala

O que quer dizer o tamanho que aparece no mapa, e quanto dele é terra. Use para escolher o retângulo e saber o tamanho dele na Unity.

## TL;DR

1. Em **Mapa real**, ponha o retângulo em volta do lugar.
2. À esquerda, leia **Lados** (68,21 × 68,21 km) e **Quadrado inteiro** (4.653 km²). Os dois contam o mar.
3. Para comparar com a enciclopédia, leia **Terra** (≈ 1.549 km²). Ela conta só o chão.
4. Importe. Tudo vem em escala real: 1 km no mapa é 1 km na Unity.

## Lado não é área {#area}

Um quadrado com 68 km de cada lado não tem 68 km². Ele tem 68 × 68, cerca de 4.650 km².

Oahu é o exemplo:

| O quê | Tamanho |
| --- | --- |
| O retângulo em volta da ilha | 68,21 × 68,21 km |
| A área desse quadrado | 4.653 km² |
| **Terra**, medida pela página | ≈ 1.549 km², um terço do quadrado |
| Oahu na enciclopédia | 1.545 km² |

Os outros dois terços são mar. Eles vêm com o mapa, porque um terreno é sempre um quadrado.

![Oahu escolhida no mapa, com os lados e a área](/images/ui/map-sizes.webp)

## Como a terra é medida {#land}

Quando o retângulo para, a página mede o chão dentro dele no ESA WorldCover, um mapa de satélite com uma célula a cada 10 m. Não precisa importar nada.

- Lagos e rios largos contam como água, como o mar.
- Tudo dentro do quadrado conta: um pedaço da ilha vizinha, ou do país vizinho, entra na soma.
- Uma ilha leva alguns segundos na primeira vez. Um país leva até um minuto. Depois disso, a resposta vem do disco.
- É uma medida, não um número oficial: espere uma diferença de 1 a 2%.

## Compare tamanhos {#compare}

O menor quadrado em que cabe cada lugar, sem folga:

| Lugar | Terra | Quadrado | Área do quadrado | Terra no quadrado |
| --- | --- | --- | --- | --- |
| Manhattan | 59 km² | 20 × 20 km | 400 km² | 15% |
| Ibiza | 572 km² | 41 × 41 km | 1.600 km² | 35% |
| Ilha de Man | 572 km² | 42 × 42 km | 1.700 km² | 33% |
| Gran Canária | 1.560 km² | 50 × 50 km | 2.500 km² | 63% |
| Oahu | 1.545 km² | 66 × 66 km | 4.300 km² | 36% |
| Porto Rico | 8.870 km² | 178 × 178 km | 31.700 km² | 28% |
| República Dominicana | 48.700 km² | 390 × 390 km | 152.000 km² | 32% |
| Japão | 378.000 km² | 1.648 × 1.648 km | 2.716.000 km² | 14% |

Os números são arredondados. Deixe uma folga em volta de uma ilha, para as praias não encostarem na borda.

## Escala real na Unity {#unity}

Uma unidade da Unity é um metro, então os lados no mapa são os lados do terreno. Oahu ocupa 68.210 unidades, e um carro a 100 km/h leva cerca de 40 minutos para atravessar em linha reta.

- Para conferir, abra **Tools → YmirLand → Terrain Builder** e leia o tamanho do terreno.
- A altura também é real, a menos que você mude o exagero vertical.

## Por que um país fica maior que o retângulo {#countries}

A Terra é redonda e o mapa é plano. A página mede o retângulo no meio dele. No hemisfério norte, a borda de baixo é um pouco mais comprida que isso.

- Numa ilha ou numa cidade, a diferença é pequena demais para notar.
- Num país, a **Região grande** faz um mapa plano em que cabe o retângulo inteiro. O plano, à direita, mostra o tamanho final. Em volta do Japão, o retângulo pode dizer 1.635 km e o plano, 1.787 km.
- Quando os dois números forem diferentes, o do plano é o que vai para a Unity.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| A área é muito maior que a da ilha | o quadrado conta o mar | leia **Terra**, ou veja [a tabela](#compare) |
| **Terra** é mais do que a ilha tem | há outra terra dentro do quadrado | diminua o retângulo |
| **Terra** diz **não deu para medir** | sem conexão, ou o lugar fica perto de um polo | confira a conexão e mova um pouco o retângulo |
| O plano diz mais que o retângulo | a região é larga, e o mapa dela é plano | use o número do plano |
| O retângulo cresceu depois de digitar as coordenadas | o que vem é sempre um quadrado | digite as coordenadas do lado maior e centralize o outro |

## Relacionados

- [Regiões grandes](regions.md)
- [Mapas gigantes](giant-maps.md)
- [Seu primeiro mapa](../guide/first-map.md)
