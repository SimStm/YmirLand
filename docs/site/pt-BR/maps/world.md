# Relevo do mundo: Copernicus

Um segundo relevo mundial, para lugares onde o padrão está errado ou fora do ar.

## TL;DR

1. Em **Mapa real**, mude **Relevo** para **Copernicus GLO-30 · AWS**.
2. Clique em **Importar área**.
3. Lembre que as alturas incluem árvores e prédios.

## Relevo do mundo com o Copernicus DEM {#copernicus}

O Copernicus DEM GLO-30 cobre o mundo com cerca de 30 m, direto do bucket público da AWS, sem chave.

1. Em **Mapa real**, escolha **Copernicus GLO-30 · AWS** em **Relevo**. O zoom do bloco vai até 14.
2. **Importar área**. Só são baixadas as partes dos arquivos que a região usa, e elas ficam em cache.

Ele é um modelo de **superfície**: copas de árvores e prédios entram nas alturas. Numa cidade ou floresta, o chão fica abaixo do que você recebe; com ruas e prédios ligados, [os morros sob prédios altos são tirados](buildings.md#bare-ground). O mar vale 0 m. Alguns países (Armênia e Azerbaijão, por exemplo) não são publicados a 30 m; ali o YmirLand usa o modelo de 90 m.

O Terrarium continua sendo o padrão. Na mesma região de São Paulo os dois concordam bem (correlação 0,96); o Copernicus fica 5,7 m mais baixo em média e vai de 733 a 822 m, contra 739 a 835 m.

A licença pede este aviso, que o YmirLand acrescenta aos metadados e mostra sobre a vista: "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved". As organizações responsáveis pelo programa Copernicus não assumem responsabilidade pelo seu uso.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Morros onde só há prédios | o Copernicus mede telhados e copas | deixe **Tirar prédios do relevo** ligado |
| O relevo tem pouco detalhe | os dados têm um ponto a cada 30 m | use uma fonte nacional em [Fontes de mapa](sources.md) |

## Veja também

- [Fontes de mapa](sources.md)
- [Quando um serviço de mapas cai](fallbacks.md)
