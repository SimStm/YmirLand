# Regiões grandes: ilhas, cidades e países

Traga uma ilha, uma cidade ou um país inteiro em pedaços, com as ruas, e leve para a Unity com o detalhe que foi medido.

## TL;DR

1. Em **Mapa real**, ponha o retângulo em volta da área e escolha **Região grande**.
2. Digite a distância entre as amostras em **Um ponto a cada (m)** e escolha o que vem **Sobre o relevo**.
3. Leia o que ela exige: download, disco e tempo.
4. Clique em **Importar região**.
5. Em **Regiões guardadas**, clique em **Unity**.

## Importar uma região grande {#import}

**Área** traz até 16 blocos do mapa de uma vez. **Região grande** pede os mesmos dados pedaço por pedaço e guarda no disco, então uma ilha de 70 km cabe.

1. Em **Mapa real**, ache o lugar e desenhe o retângulo em volta dele.
2. Em **Fontes e qualidade**, escolha **Relevo** e **Imagem**. Nos Estados Unidos, o **USGS 3DEP** é o relevo mais nítido.
3. Escolha **Região grande**.
4. Em **Um ponto a cada (m)**, digite a distância de que você precisa. O app usa o zoom do mapa que dá isso ou mais fino.
5. Em **Sobre o relevo**, escolha quantas ruas vêm: veja [Escolha as ruas](#roads).
6. Confira o plano e clique em **Importar região**.

![Plano de uma região grande](/images/ui/large-region.webp)

A lista mostra todas as etapas desde o início: o que espera, o que está rodando com a contagem e o tempo, o que ficou pronto e o que falhou, com o motivo.

- **Parou ou falhou?** Importe de novo com os mesmos ajustes. Só os pedaços que faltam são pedidos.
- Uma região tem no máximo 65.537 amostras por lado. Nesse tamanho, um país de 1.600 km tem um ponto a cada 25 m, e o Terrarium mediu um a cada 30 m, mais ou menos.
- O relevo e as imagens ficam compactados no disco: veja [Quanto uma região ocupa no disco](#disk). O plano compara o tamanho com o espaço livre.
- **Blocos sugeridos** mira blocos de cerca de 1,5 km, um bom tamanho para dirigir, e avisa quando mais amostras só suavizariam.
- As ruas vêm do Overture Maps. Os servidores públicos do OpenStreetMap não são para listas longas de pedidos.
- Onde a fonte do relevo não chega, como em mar aberto, o Terrarium preenche o pedaço e a borda é suavizada.

| Exemplo | Ajustes | Resultado |
| --- | --- | --- |
| Oahu, 72 km | USGS 3DEP, 20 m, ruas principais | 4078 × 4078 amostras, 1716 km de ruas, 6 minutos |
| Honolulu, 20 km | USGS 3DEP, 5 m, todas as ruas | 4504 × 4504 amostras, 2643 km de ruas, 5 minutos |

O tempo depende dos servidores no dia.

## Escolha as ruas {#roads}

Com menos ruas, o download e a importação na Unity são mais rápidos. **Sobre o relevo** vai de nada a tudo:

| Opção | O que vem | Bom para |
| --- | --- | --- |
| **Nada** | só relevo e imagem | paisagens |
| **Só rodovias** | autoestradas e vias expressas | um país |
| **Rodovias e avenidas principais** | também as vias primárias | um estado |
| **Ruas principais** | também as secundárias e terciárias | uma ilha ou um estado |
| **Ruas, sem as de serviço** | todas as ruas, sem becos, entradas e corredores de estacionamento | uma cidade |
| **Todas as ruas** | também as de serviço | uma cidade, completa |
| **Ruas, prédios, água e uso do solo** | o mapa inteiro | até cerca de 0,8° × 0,8° |

**Largura mínima da rua (m)** deixa de fora as ruas mais estreitas. A maioria não tem largura no mapa: ela é estimada pelas faixas ou pelo tipo da rua.

## Muitas consultas de ruas {#requests}

As ruas são pedidas em quadrados. **Consultas de ruas**, no plano, diz quantas são. Acima de 64, a página pergunta antes de começar, com o número de consultas e o tempo previsto.

- As ruas vêm de um servidor público. Ele pode ficar lento, limitar ou recusar tantos pedidos.
- **Continuar** começa a importação. O que já chegou fica guardado, então dá para parar e continuar depois.
- Quadrados só de mar são pulados, então um país de ilhas pede menos do que o plano diz.

## Ajuste a velocidade do download {#speed}

Com **Região grande** escolhida, **Velocidade do download** fica à esquerda, embaixo das coordenadas.

| Campo | Padrão | Máximo | O que faz |
| --- | --- | --- | --- |
| **Consultas ao mesmo tempo** | 5 | 50 | pedaços de relevo, imagem e ruas pedidos ao mesmo tempo |
| **Tentativas por pedaço** | 3 | 20 | vezes que um pedaço é pedido antes de contar como falha |

- Mais consultas ao mesmo tempo podem retornar mais erros. Mais tentativas podem levar a um bloqueio temporário do seu IP pelo provedor dos dados de satélite.
- O relevo veio três vezes mais rápido com 20 ao mesmo tempo do que com 5, e com 50 não melhorou. As ruas nunca passam de 12 ao mesmo tempo, porque cada consulta precisa de memória.
- Sem pressa, ou com erros? Diminua **Consultas ao mesmo tempo**. **Voltar ao padrão** traz os números de sempre.
- O app guarda a sua escolha, e o plano mostra o novo tempo.

## A escala de um país {#scale}

A Terra é redonda, e nenhum mapa plano mantém todas as distâncias. Uma região pequena usa o mapa comum da web, exato no meio. Quando o erro passaria de 1%, a região ganha um mapa plano só dela, desenhado em volta dela, e ruas, relevo e imagem o seguem.

O plano avisa quando as distâncias ainda erram 0,5% ou mais. O Japão inteiro fica abaixo de 0,4%.

## Quanto uma região ocupa no disco {#disk}

A região guarda as imagens como o serviço enviou, e cada altura como a diferença para as que estão em volta. O Japão inteiro, com um ponto a cada 30 m, baixa até 10 GB e guarda cerca de 2 GB.

| Parte | No disco, para um milhão de amostras | Perda |
| --- | --- | --- |
| Alturas da região | cerca de 0,6 MB | nenhuma com o Terrarium; no máximo meio milímetro com fontes mais finas |
| Imagem da região | cerca de 0,2 a 0,4 MB | nenhuma quando os pedaços vêm completos; senão, JPEG com qualidade 95 |
| Alturas no pacote da Unity | cerca de 0,5 MB | nenhuma além dos 16 bits de um terreno da Unity |
| Imagens no pacote da Unity | cerca de 0,4 MB | JPEG com qualidade 95 |

- Montanhas ocupam mais; planícies e mar ocupam menos.
- Na Unity, os blocos que são só mar aberto têm um oitavo das amostras por lado. Mude um deles com uma ferramenta do YmirLand e ele recebe todas as amostras de volta.
- Regiões importadas antes continuam abrindo e exportando como estão. Importe de novo para deixar uma delas menor.
- Uma exportação nova precisa do pacote da Unity que vem dentro dela. O pacote novo também lê exportações antigas.

## Levar para a Unity {#unity}

1. Em **Regiões guardadas**, deixe os blocos em **Sugestão** ou escolha outros.
2. Clique em **Unity**. O ZIP é gravado em `regions/<nome>/exports`, na pasta do app.
3. Extraia e importe com o Terrain Builder: veja [Passo 2: importar o lugar na Unity](../real-place/import.md). As ruas estão em `unity/city.json`.

Se você usa o Arcade Road Builder, uma região cujas ruas precisam de mais memória na Unity do que este computador tem avisa isso, e [Memória para mapas grandes](../about/arcade-road-builder.md#memory) mostra como importar em partes.

As [classes do chão](land-classes.md) vão junto. Quando o mapa tem poucas ruas para a área construída, a página avisa.

Um país inteiro pesa no editor: siga [Mapas gigantes](giant-maps.md), passo a passo. Todo o Japão a 30 m, 16 × 16 terrenos de 4097 amostras com as vias principais, medido:

| Etapa | Tempo | Tamanho no projeto |
| --- | --- | --- |
| Importar a grade | 7 min 30 s | 5,4 GB |
| Importar 464.384 trechos de rua, juntados em 467 objetos | 5 min 20 s | 1,2 GB |

A Unity usou até 33 GB de memória com a cena inteira aberta. Com menos memória, traga uma área menor, um valor maior em **Um ponto a cada (m)** ou menos ruas.

Na Unity, o [Terrain Builder](../export/unity-builder.md) pinta o chão, e as [cenas que carregam por distância](../export/unity-streaming.md) deixam leve uma região muito grande.

Os blocos vêm direto das amostras medidas. Para mudar o terreno com nodes, abra a região em um projeto: ela chega com até 1025 amostras por lado.

## Pela linha de comando {#cli}

```
ymirland-cli plan-region --south 21.2 --west -158.32 --north 21.75 --east -157.62 --spacing 20 --elevation usgs3dep
ymirland-cli import-region --south 21.2 --west -158.32 --north 21.75 --east -157.62 --spacing 20 --elevation usgs3dep --name Oahu
ymirland-cli import-region --south 31 --west 129.5 --north 45.6 --east 146 --spacing 50 --content highways --confirmed --name Japan
ymirland-cli list-regions
ymirland-cli export-region oahu-1a2b3c4d5e --tiles 16 --tile-resolution 257
```

`--content` aceita `none`, `highways`, `arterials`, `main_roads`, `streets`, `roads` ou `everything`, e `--min-road-width` deixa de fora as ruas estreitas. Acima de 64 consultas de ruas, o comando para e diz quantas são: acrescente `--confirmed` para continuar. `--at-once` e `--tries` ajustam a [velocidade do download](#speed).

As mesmas etapas saem na saída de erro enquanto o comando trabalha. Um agente ligado por MCP em stdio recebe as etapas como notificações de progresso quando pede.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| **Incompleta**, com "Bad Gateway" ou tempo esgotado | o servidor do mapa falhou em alguns pedaços | clique em **Continuar** um pouco depois, ou diminua [**Consultas ao mesmo tempo**](#speed) |
| "… samples a side are too many" | a área é grande demais para essa distância | digite uma distância maior ou desenhe uma área menor |
| "Muitas consultas de ruas" | ruas de um estado ou país inteiro | escolha menos ruas, ou clique em **Continuar** e deixe trabalhar |
| As ruas param com tempo esgotado | o servidor está lento ou limita os pedidos | clique em **Continuar** mais tarde: o que chegou fica guardado |
| Um aviso sobre a escala | a área tem milhares de quilômetros, e um mapa plano tem uma escala só | divida em regiões menores |
| Picos brancos ou mar cinza | nuvens na foto do Sentinel-2 | escolha outra fonte de **Imagem** |

## Relacionados

- [Um lugar real na Unity, passo a passo](../real-place/index.md)
- [Tamanhos no mapa: lado, área e escala](sizes.md)
- [Mapas gigantes: um país inteiro, passo a passo](giant-maps.md)
- [Fontes do mapa](sources.md)
- [Estados Unidos: USGS e NAIP](usa.md)
- [Terreno na Unity](../export/unity-terrain.md)
