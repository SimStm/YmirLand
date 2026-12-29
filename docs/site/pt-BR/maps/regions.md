# Regiões grandes: ilhas e cidades inteiras

Traga uma área de dezenas de quilômetros em pedaços, com as ruas dela, e leve para a Unity com o detalhe que foi medido.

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
5. Em **Sobre o relevo**, escolha **Ruas principais** para uma ilha ou um estado, e **Todas as ruas** para uma cidade.
6. Confira o plano e clique em **Importar região**.

![Plano de uma região grande](/images/ui/large-region.webp)

A lista mostra todas as etapas desde o início: o que espera, o que está rodando com a contagem e o tempo, o que ficou pronto e o que falhou, com o motivo.

- **Parou ou falhou?** Importe de novo com os mesmos ajustes. Só os pedaços que faltam são pedidos.
- Uma região tem no máximo 16.640 amostras por lado.
- **Blocos sugeridos** mira blocos de cerca de 1,5 km, um bom tamanho para dirigir, e avisa quando mais amostras só suavizariam.
- As ruas vêm do Overture Maps. Os servidores públicos do OpenStreetMap não são para listas longas de pedidos.
- Onde a fonte do relevo não chega, como em mar aberto, o Terrarium preenche o pedaço e a borda é suavizada.

| Exemplo | Ajustes | Resultado |
| --- | --- | --- |
| Oahu, 72 km | USGS 3DEP, 20 m, ruas principais | 4078 × 4078 amostras, 1716 km de ruas, 6 minutos |
| Honolulu, 20 km | USGS 3DEP, 5 m, todas as ruas | 4504 × 4504 amostras, 2643 km de ruas, 5 minutos |

O tempo depende dos servidores no dia.

## Levar para a Unity {#unity}

1. Em **Regiões guardadas**, deixe os blocos em **Sugestão** ou escolha outros.
2. Clique em **Unity**. O ZIP é gravado em `regions/<nome>/exports`, na pasta do app.
3. Extraia e [importe a grade](../export/unity-terrain.md). As ruas estão em `unity/city.json`: importe com [Import Road Splines](../export/unity-city.md).

As [classes do chão](land-classes.md) vão junto. Quando o mapa tem poucas ruas para a área construída, a página avisa.

Na Unity, o [Terrain Builder](../export/unity-builder.md) pinta o chão, e as [cenas que carregam por distância](../export/unity-streaming.md) deixam leve uma região muito grande.

Os blocos vêm direto das amostras medidas. Para mudar o terreno com nodes, abra a região em um projeto: ela chega com até 1025 amostras por lado.

## Pela linha de comando {#cli}

```
ymirland-cli plan-region --south 21.2 --west -158.32 --north 21.75 --east -157.62 --spacing 20 --elevation usgs3dep
ymirland-cli import-region --south 21.2 --west -158.32 --north 21.75 --east -157.62 --spacing 20 --elevation usgs3dep --name Oahu
ymirland-cli list-regions
ymirland-cli export-region oahu-1a2b3c4d5e --tiles 16 --tile-resolution 257
```

As mesmas etapas saem na saída de erro enquanto o comando trabalha. Um agente ligado por MCP em stdio recebe as etapas como notificações de progresso quando pede.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| **Incompleta**, com "Bad Gateway" ou tempo esgotado | o servidor do mapa falhou em alguns pedaços | clique em **Continuar** um pouco depois |
| "… samples a side are too many" | a área é grande demais para essa distância | digite uma distância maior ou desenhe uma área menor |
| "… cells of vectors are too many" | ruas de um país inteiro | escolha **Ruas principais** ou **Nada** |
| Um aviso sobre a escala | a área pega muitos graus de norte a sul, e um mapa plano tem uma escala só | divida em regiões menores |
| Picos brancos ou mar cinza | nuvens na foto do Sentinel-2 | escolha outra fonte de **Imagem** |

## Relacionados

- [Fontes do mapa](sources.md)
- [Estados Unidos: USGS e NAIP](usa.md)
- [Terreno na Unity](../export/unity-terrain.md)
