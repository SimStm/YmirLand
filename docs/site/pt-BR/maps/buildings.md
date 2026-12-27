# Prédios e ruas de um mapa real

Complete prédios que faltam no OpenStreetMap, e continue importando quando os servidores dele estão ocupados.

## TL;DR

1. Em **Mapa real**, ligue **Incluir ruas e prédios**.
2. Mude **Prédios** para **OpenStreetMap + Overture** quando o lugar tiver poucos prédios.
3. Deixe o **Overture Maps** em **Se falhar, usar**.
4. Clique em **Importar área** e confira a contagem de prédios e ruas.

## Completar prédios com o Overture Maps {#overture}

Em muitas cidades ainda faltam prédios no OpenStreetMap. O Overture Maps acrescenta prédios traçados a partir de fotos (Google Open Buildings, Microsoft ML Buildings e outros), sem chave.

1. Em **Mapa real**, ligue **Incluir ruas e prédios**.
2. Ponha **Prédios** em **OpenStreetMap + Overture**.
3. Clique em **Importar área**.
4. Ligue **Sobrepor vetores**. Os prédios novos aparecem ao lado dos antigos.

- Os prédios do OpenStreetMap ficam como estão. Se falta a altura, o número de andares ou a forma do telhado de um deles e o Overture tem, o YmirLand completa.
- Um prédio traçado com mais de 30% embaixo de um existente fica de fora, então nada aparece duas vezes.
- Se o Overture não responder, você fica com os prédios do OpenStreetMap.
- Uma área pode ter até 16 blocos no zoom 14, cerca de 7 km de lado no equador.

Exemplo: um quarteirão de 450 m em Goiânia não tem prédios no OpenStreetMap. Com o Overture, ganha 242. As contagens de cada importação ficam em `metadata.json`, em `overture`.

## Prédios e ruas quando um servidor está ocupado {#overture-source}

Os servidores públicos do OpenStreetMap vivem ocupados. Aí o YmirLand lê as mesmas ruas e prédios do Overture Maps, sem chave.

1. Em **Mapa real**, ligue **Incluir ruas e prédios**.
2. Escolha a fonte principal em **Ruas e prédios**. O padrão é **OpenStreetMap · Overpass**.
3. Escolha a segunda em **Se falhar, usar**. O padrão é **Overture Maps**, e **Nenhuma** desliga.
4. Clique em **Importar área**.
5. Leia o aviso em **Área pronta**. Se a segunda fonte foi usada, ele diz qual falhou.

![Mapa real depois de o Overpass falhar: o aviso diz qual fonte foi usada](/images/ui/vectorSources.webp)

O YmirLand lembra da escolha neste computador. Uma importação nunca mistura as duas fontes, então nada aparece duas vezes.

| | OpenStreetMap | Overture Maps |
| --- | --- | --- |
| Ruas | com o número de faixas | sem ele, então avenidas largas podem sair mais estreitas |
| Prédios | o que as pessoas mapearam | os mesmos, mais prédios traçados a partir de fotos |
| Primeiro uso | nada para baixar | baixa cerca de 28 MB, uma vez |
| Licença | ODbL 1.0 | ODbL 1.0 |

### Tempos de espera {#timeouts}

- Com uma segunda fonte, um servidor ocupado é tentado de novo uma vez. Uma área grande espera até uns 90 segundos antes da troca.
- Sem ela, cada servidor é tentado três vezes e pode levar até 105 segundos.
- Com **private.coffee** ligado, o YmirLand também tenta um segundo servidor do Overpass e, em áreas pequenas, a API do OpenStreetMap.
- Uma área importada fica no cache de downloads por 30 dias, então importar de novo não usa a rede.

### Pela linha de comando {#sources-cli}

```sh
ymirland-cli extract-area --south -23.550 --west -46.680 --north -23.532 --east -46.660 --zoom 14 --vectors --vector-sources="osm overture"
```

A lista é a ordem. Um nome sozinho significa sem segunda fonte. No ZIP, o `metadata.json` diz qual fonte e qual servidor foram usados (`sources.vectors`, `vector_source`), a versão do Overture (`overture`) e cada tentativa que falhou (`vector_failures`).

## Morros falsos sob prédios altos {#bare-ground}

O relevo mundial foi medido de cima, então um quarteirão de torres vira um morro, e as ruas sobem ladeiras que não existem. Com ruas e prédios ligados, **Tirar prédios do relevo** (ligado por padrão) abaixa esses morros antes de montar a cidade.

1. Em **Mapa real**, ligue **Incluir ruas e prédios**.
2. Deixe **Tirar prédios do relevo** ligado.
3. **Importar área**. **Área pronta** informa quanto o chão baixou no máximo.

Só mudam elevações com menos de uns 240 m de largura, perto de prédios de 18 m ou mais. Vale para o **Copernicus** e para o **Terrarium** onde a medição pegou os telhados (SRTM e EU-DEM). Modelos nacionais do solo limpo, e o Terrarium onde ele usa um deles, como nos Estados Unidos, ficam como estão.

O resultado é uma estimativa. Em três áreas centrais de São Paulo, comparadas com os pontos cotados oficiais da cidade, o pior morro falso caiu de 34–66 m para 13–23 m. Um morro real estreito e coberto de torres também abaixa: desligue a opção nesse caso ou use uma fonte nacional de [Fontes de mapas](sources.md).

Pela linha de comando: `--bare-ground false` desliga. O `metadata.json` informa a mudança em `bare_ground`.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A área veio sem ruas | todos os servidores estavam ocupados, e não havia reserva | ponha **Se falhar, usar** em **Overture Maps** e importe de novo |
| Poucos prédios | o OpenStreetMap não tem os prédios dali | ponha **Prédios** em **OpenStreetMap + Overture** |
| Um morro real ficou mais baixo | ele é estreito e coberto de torres | desligue **Tirar prédios do relevo** |

## Veja também

- [Ruas, prédios e árvores na Unity](../export/unity-city.md)
- [Quando um serviço de mapas cai](fallbacks.md)
