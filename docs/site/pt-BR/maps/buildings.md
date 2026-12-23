# Prédios e ruas de um mapa real

Complete prédios que faltam no OpenStreetMap, e continue importando quando os servidores dele estão ocupados.

## TL;DR

1. Em **Mapa real**, ligue **Incluir ruas e prédios**.
2. Mude **Prédios** para **OpenStreetMap + Overture** quando o lugar tiver poucos prédios.
3. Deixe o **Overture Maps** em **Se falhar, usar**.
4. Clique em **Importar área** e confira a contagem de prédios e ruas.

## Completar prédios com o Overture Maps {#overture}

Em muitas cidades ainda faltam prédios no OpenStreetMap. O Overture Maps publica os prédios do OSM e contornos traçados a partir de imagens (Google Open Buildings, Microsoft ML Buildings e outros), sem chave.

1. Em **Mapa real**, ligue **Incluir ruas e prédios** e escolha **OpenStreetMap + Overture** em **Prédios**.
2. Busque a região. O YmirLand lê só os blocos do Overture de que a região precisa, da versão mais recente.
3. Os prédios do OSM ficam como estão. Quando o Overture tem altura, número de andares ou forma do telhado de um deles e o OSM não tem, a tag é completada. Prédios que faltam no OSM entram com o id `overture:<id GERS>` e uma tag `source` com o nome da base. Um contorno com mais de 30% sob um prédio do OSM é ignorado, então nenhum prédio aparece duas vezes.

O `metadata.json` informa as contagens em `overture` (`added`, `enriched`, `skipped`, `release`) e acrescenta o crédito do Overture. O tema de prédios é ODbL 1.0, como o OpenStreetMap. Se o Overture não responder, a extração mantém os prédios do OSM e registra `overture.unavailable`. A região vai até 16 blocos no zoom 14 (qualquer região de até cerca de 7 km de lado no equador; os blocos encolhem rumo aos polos).

Exemplo: um quarteirão de 450 m em Goiânia não tem prédios no OSM. Com o Overture ganha 242, e o importador da Unity monta todos como prédios modulares.

## Prédios e ruas sem o Overpass {#overture-source}

Os servidores públicos do Overpass vivem ocupados (502, 504 ou uma página HTML no lugar dos dados). O Overture Maps publica as feições do OpenStreetMap, mais contornos de prédios traçados a partir de imagens, em arquivos que o YmirLand lê com o DuckDB, sem chave.

![Mapa real depois de o Overpass falhar: o aviso diz qual fonte foi usada](/images/ui/vectorSources.webp)

1. Em **Mapa real**, ligue **Incluir ruas e prédios**. **Ruas e prédios** é a fonte principal e **Se falhar, usar** é a reserva. O padrão é **OpenStreetMap · Overpass** com o **Overture Maps** de reserva.
2. Para mudar:
   - escolha **Nenhuma** em **Se falhar, usar** para usar só a fonte principal; se ela falhar, a região vem sem ruas e prédios;
   - escolha **Overture Maps** em **Ruas e prédios** para consultar o Overture primeiro; as duas fontes trocam de lugar.
3. **Importar área**. Se a reserva foi usada, um aviso em **Área pronta** diz qual fonte falhou e qual respondeu. A escolha fica guardada neste computador.

O próprio OpenStreetMap tenta mais de um servidor: o Overpass e, com **private.coffee** ligado, o segundo servidor do Overpass e, em regiões pequenas, a API do OSM. Com uma reserva escolhida, um servidor ocupado é tentado de novo uma vez em vez de três, para a reserva começar antes, e o Overpass tem no máximo 60 segundos de silêncio por servidor e cerca de 90 segundos no total numa região grande. Sem reserva, cada servidor pode levar até 105 segundos.

A primeira importação pelo Overture baixa a extensão `httpfs` do DuckDB (cerca de 28 MB, uma vez) para a pasta do app.

Pela linha de comando: `ymirland-cli extract-area --south -23.550 --west -46.680 --north -23.532 --east -46.660 --zoom 14 --vectors --vector-sources="osm overture"`. A lista é a ordem; um id sozinho significa sem reserva.

O `city.json` tem o mesmo formato nas duas fontes: prédios e `building:part`, ruas com nome, pontes, túneis, níveis e pavimento, água, uso do solo, florestas e árvores mapeadas. Os ids do Overture são `overture:<id GERS>`. O `metadata.json` diz qual fonte foi usada (`sources.vectors`, e o servidor em `vector_source`), a versão e as contagens do Overture (`overture`) e cada tentativa que falhou (`vector_failures`). Um resultado nunca mistura as duas, então nenhuma rua ou prédio aparece duas vezes.

**O que o Overture não tem:** o número de faixas das ruas. Uma rua sem largura própria recebe a largura da sua classe, então avenidas largas podem sair mais estreitas que com o OpenStreetMap. Numa região de 2 km de São Paulo, isso mudou a largura de 10% da extensão das ruas; prédios, alturas, partes, nomes, pontes e árvores bateram, e o Overture trouxe 6% mais prédios.

A versão é descoberta sozinha. Cada região fica no cache de downloads por 30 dias, e importá-la de novo não usa a rede. Os dados são ODbL 1.0, como os do OpenStreetMap.

## Morros falsos sob prédios altos {#bare-ground}

O relevo mundial foi medido de cima, então um quarteirão de torres vira um morro, e as ruas sobem ladeiras que não existem. Com ruas e prédios ligados, **Tirar prédios do relevo** (ligado por padrão) abaixa esses morros antes de montar a cidade.

1. Em **Mapa real**, ligue **Incluir ruas e prédios**.
2. Deixe **Tirar prédios do relevo** ligado.
3. **Importar área**. **Área pronta** informa quanto o chão baixou no máximo.

Só mudam elevações com menos de uns 240 m de largura, perto de prédios de 18 m ou mais. Vale para o **Copernicus** e para o **Terrarium** onde a medição pegou os telhados (SRTM e EU-DEM). Modelos nacionais do solo limpo, e o Terrarium onde ele usa um deles, como nos Estados Unidos, ficam como estão.

O resultado é uma estimativa. Em três áreas centrais de São Paulo, comparadas com os pontos cotados oficiais da cidade, o pior morro falso caiu de 34–66 m para 13–23 m. Um morro real estreito e coberto de torres também abaixa: desligue a opção nesse caso ou use uma fonte nacional de [Fontes de mapas](sources.md).

Pela linha de comando: `--bare-ground false` desliga. O `metadata.json` informa a mudança em `bare_ground`.

## Veja também

- [Ruas, prédios e árvores na Unity](../export/unity-city.md)
- [Quando um serviço de mapas cai](fallbacks.md)
