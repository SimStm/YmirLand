# Mapas gigantes: um país inteiro, passo a passo

Faça o mapa de um país inteiro e abra na Unity. O exemplo é o Japão todo: 1.648 km de relevo real, com a imagem de satélite e 105.861 km de ruas.

## TL;DR

1. Em **Mapa real**, digite as coordenadas do país e escolha **Região grande**.
2. Ponha **Um ponto a cada (m)** em 31 e **Sobre o relevo** em **Só rodovias**.
3. Clique em **Importar região** e espere: de 1 a 2 horas para o Japão.
4. Em **Regiões guardadas**, clique em **Unity** e extraia o ZIP.
5. Na Unity, instale o pacote e abra **Tools → YmirLand → Terrain Builder**.
6. Em **Import**, clique em **Choose Export…**, escolha `unity/terrain.json` e clique em **Import World**.
7. Salve a cena.

[![Monte Fuji, no mapa do Japão inteiro na Unity](https://cdn.sims.dev.br/forge/media/ymirland/1.2.0/japan-fuji.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/1.2.0/japan-fuji.mp4)

## Antes de começar {#before}

| Você precisa de | Para o Japão inteiro |
| --- | --- |
| Tempo | de 2 a 3 horas, quase tudo sem você |
| Disco livre | cerca de 15 GB |
| Memória para a Unity | até 33 GB com tudo aberto |
| Unity | 6000.0 ou mais nova |

Com menos memória, faça primeiro um pedaço do país. Os passos são os mesmos.

## 1. Escolha o país {#area}

1. Abra o YmirLand e clique em **Mapa real**, no alto.
2. À esquerda, abra **Coordenadas**.
3. Digite **Norte** 45,6, **Sul** 31, **Oeste** 129,5 e **Leste** 146. O retângulo agora cobre o Japão.
4. À direita, clique em **Região grande**.

![Japão escolhido no mapa](/images/ui/giant-area.webp)

Para outro país, arraste os cantos do retângulo. A área é sempre um quadrado: quando o país é estreito, vêm junto o mar ou os vizinhos. [Tamanhos no mapa](sizes.md) compara alguns países e ilhas.

## 2. Escolha o detalhe {#detail}

Ainda à direita, ajuste:

| Campo | Para o Japão | Por quê |
| --- | --- | --- |
| **Relevo** | Terrarium · AWS | cobre o mundo todo |
| **Imagem** | Sentinel-2 · EOX | cobre o mundo todo |
| **Um ponto a cada (m)** | 31 | a fonte mediu mais ou menos um a cada 30 m |
| **Sobre o relevo** | **Só rodovias** | as ruas de um país são demais |

Leia o plano embaixo dos campos. Ele mostra o download, o disco e o tempo antes de começar.

- Um número menor em **Um ponto a cada (m)** não mostra mais: nesse tamanho a fonte não tem relevo mais fino.
- Para ir mais rápido, suba **Consultas ao mesmo tempo**, à esquerda, para 20. Os servidores do mapa podem recusar algumas: veja [Ajuste a velocidade do download](regions.md#speed).

## 3. Baixe {#download}

1. Clique em **Importar região**.
2. A página diz quantas consultas de ruas são. Clique em **Continuar**.
3. Espere todas as etapas terminarem.

![Etapas do download](/images/ui/giant-progress.webp)

Você pode clicar em **Cancelar** ou fechar o app. Importe de novo com os mesmos ajustes, e só vem o que falta.

## 4. Exporte para a Unity {#export}

1. Em **Regiões guardadas**, ache a região. Deixe **Blocos Unity** em **Sugestão**: 16 × 16 para o Japão.
2. Clique em **Unity** e espere de 10 a 20 minutos.
3. A página mostra onde está o ZIP: `regions/<nome>/exports`, na pasta do app.
4. Extraia o ZIP inteiro em uma pasta que não vai mudar de lugar.

## 5. Instale o pacote na Unity {#package}

1. Abra o seu projeto na Unity.
2. Escolha **Window → Package Manager**.
3. Clique em **+** e escolha **Install package from git URL**.
4. Cole o endereço abaixo e clique em **Install**.

```text
https://github.com/SimStm/YmirLand.git?path=/engine/unity
```

Precisa do [Git](https://git-scm.com/downloads). Sem ele, escolha **Install package from disk** e aponte `unity/Package/package.json` na pasta que você extraiu.

## 6. Importe o terreno {#terrain}

1. Salve uma cena vazia e escolha **Tools → YmirLand → Terrain Builder**.
2. Em **Import**, clique em **Choose Export…** e escolha `unity/terrain.json`. As ruas da mesma exportação são achadas sozinhas.
3. Em **Roads**, escolha **None** por enquanto, para ver o chão primeiro.
4. Em **When it ends**, escolha **One Scene**.
5. Clique em **Import World**. A Unity diz quanto demora.

![Import, no Terrain Builder, com a exportação de uma área menor](/images/ui/place-import.webp)

Quando termina, a grade está na **Hierarchy** e o Japão inteiro na **Scene**. Clique na grade para ver ela no **Inspector**. Para voar mais perto, aperte `F` com um bloco selecionado e segure o botão direito com `W`, `A`, `S`, `D`.

![O Japão inteiro no Editor da Unity, com a grade no Inspector](/images/ui/giant-inspector.webp)

## 7. Importe as ruas {#roads}

1. Na mesma seção **Import**, escolha **Simple** em **Roads**.
2. Clique em **Import What Is Missing**.
3. Salve a cena com `Ctrl+S`.

![Ruas em volta da Baía de Tóquio](/images/ui/giant-roads.webp)

A partir de 50.000 ruas, elas são juntadas por bloco, para o país caber na memória. Ruas juntadas não têm spline para editar.

Com o Arcade Road Builder, um mapa deste tamanho precisa de muita memória. A Unity pergunta antes de começar quando não há o bastante, e [Memória para mapas grandes](../about/arcade-road-builder.md#memory) mostra como importar em partes.

## 8. Deixe pronto para jogar {#play}

1. Em **Textures**, clique em **Paint All** para pôr grama, floresta, rocha e areia no chão.
2. Em **Tiles**, clique em **Split World into Tiles**. Os blocos próximos passam a carregar em volta do jogador.
3. Deixe **Recentre Distance** em 5000: os números perdem precisão longe da origem. Veja [Longe da origem](../export/unity-streaming.md#origin).
4. Para mudar um lugar depois, abra só os blocos dele: veja [Editar um mundo dividido](../export/unity-edit-tiles.md).

A pintura e a divisão não foram medidas com o Japão inteiro. Teste antes em uma cópia da cena.

## Quanto tempo o Japão levou {#times}

Medido em um PC com 64 GB de memória, com **Consultas ao mesmo tempo** em 20. Com os 5 de costume, o download leva cerca de 2 horas.

| Etapa | Tempo | Tamanho |
| --- | --- | --- |
| Relevo: 3.477 pedaços | cerca de 15 min | |
| Imagem | 6 min | |
| Ruas: 255 consultas | 12 min | |
| Juntar tudo | cerca de 20 min | 2,0 GB no disco |
| Exportar: 16 × 16 blocos de 4097 amostras | 17 min | 1,2 GB |
| Terreno na Unity | 7 min 30 s | 5,4 GB no projeto |
| Ruas na Unity: 464.384 trechos | 5 min 20 s | 1,2 GB no projeto |

O tempo dos downloads depende dos servidores no dia. Esta região foi pedida pela linha de comando, como um retângulo de 1.648 km; o quadrado do app é um pouco maior, 1.787 km.

## Como fica {#gallery}

[![Os Alpes Japoneses](https://cdn.sims.dev.br/forge/media/ymirland/1.2.0/japan-alps.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/1.2.0/japan-alps.mp4)

[![Baía de Tóquio](https://cdn.sims.dev.br/forge/media/ymirland/1.2.0/japan-tokyo.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/1.2.0/japan-tokyo.mp4)

Um ponto a cada 30 m mostra montanhas, vales e costas, vistos do alto. Perto do chão fica liso. Para um lugar onde se dirige, faça [uma região menor](regions.md) com relevo mais fino.

::: warning Sobre estas imagens
A imagem do Sentinel-2 tem faixas brancas no centro do Japão. Nestas fotos e vídeos o chão tem a foto contínua da Autoridade de Informação Geoespacial do Japão (GSI), mais nítida em volta do Monte Fuji, e o mar tem uma cor só. Relevo: Terrain Tiles na AWS. Ruas: Overture Maps Foundation, © colaboradores do OpenStreetMap.
:::

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| **Incompleta** depois do download | o servidor recusou alguns pedaços | clique em **Continuar** um pouco depois, ou baixe **Consultas ao mesmo tempo** |
| "… samples a side are too many" | a área é grande demais para essa distância | digite um número maior em **Um ponto a cada (m)** |
| A Unity fecha ou para durante a importação | falta memória | feche outros programas, ou faça uma região menor |
| Faixas brancas ou nuvens no chão | estão na imagem de satélite | escolha outra **Imagem**, ou [a sua própria fonte](own-sources.md) |
| Um pico ou buraco isolado e pontudo | a fonte gratuita de relevo tem algumas alturas falsas | em **Terrain Builder → Heights**, selecione o bloco e use **Smooth**, antes das ruas |
| As ruas não batem com o terreno | o `city.json` é de outra exportação | use os dois arquivos do mesmo ZIP |

## Relacionados

- [Um lugar real na Unity, passo a passo](../real-place/index.md)
- [Tamanhos no mapa](sizes.md): compare países e ilhas
- [Regiões grandes](regions.md): todos os ajustes
- [Terrain Builder](../export/unity-builder.md)
- [Mundos que carregam por distância](../export/unity-streaming.md)
