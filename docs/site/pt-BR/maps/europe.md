# Europa e São Paulo: relevo e fotos nacionais

Relevo de lidar dos Países Baixos, da França e de dois estados alemães, e fotos aéreas desses lugares e da cidade de São Paulo.

## TL;DR

1. Ponha o retângulo no lugar.
2. Escolha o par certo: **AHN** com **PDOK Luchtfoto**, **IGN RGE ALTI** com **IGN BD ORTHO**, **DGM1 NRW** com **NRW DOP**, ou **DGM1 Bayern** com **Bayern DOP**.
3. Ponha **Zoom** em 16.
4. Clique em **Importar área**.

## Relevo de lidar holandês com o AHN {#ahn}

Nos Países Baixos, o Terrarium é quase um ruído plano: o país tem pouco relevo, e dados de 30 m não mostram diques, pedreiras ou aterros de estrada. O AHN (Actueel Hoogtebestand Nederland) é o modelo nacional de terreno por lidar, de 0,5 m, CC0, sem chave, servido pelo PDOK.

1. Em **Mapa real**, escolha **AHN** em **Relevo**.
2. Use **Zoom** 16 ou 17. No zoom 16 um pixel tem cerca de 1,5 m em Maastricht.
3. Busque a região.

O AHN é um modelo do chão: sob prédios e água não tem dado. O YmirLand preenche cada falha com o terreno em volta e suaviza o preenchimento, então um prédio não deixa degrau. Fora dos Países Baixos a extração para com "AHN covers the Netherlands only".

Exemplo: Sint-Pietersberg, em Maastricht (1,1 km). No zoom 15 o Terrarium mostra colinas suaves entre 46 e 103 m. O AHN no zoom 16 mostra a parede da pedreira, o Forte Sint Pieter, as trilhas e as margens do Jeker.

## Relevo francês com o IGN RGE ALTI {#ign}

Na França, escolha **IGN RGE ALTI** em **Relevo**: o modelo nacional de terreno do IGN, de 1 m na maior parte do país e 5 m em parte das montanhas, sob a Licence Ouverte 2.0, sem chave, servido pela Géoplateforme. O zoom vai até 17.

O serviço reprojeta a grade Lambert-93 pelo vizinho mais próximo, então linhas e colunas se repetem, ainda mais onde o modelo é de 5 m. O YmirLand detecta as repetições, reconstrói a grade entre as linhas reais e suaviza na escala da ampliação, então as encostas saem sem degraus. A mesma correção vale para qualquer fonte GeoTIFF que repita linhas. Fora da França a extração para com "IGN RGE ALTI covers France only".

Exemplo: a encosta do vale de Chamonix sob o Mer de Glace (1,1 km, de 1.023 a 1.682 m). O Terrarium no zoom 15 mostra encostas suaves; o IGN no zoom 16 mostra as ruas e os prédios do fundo do vale, um aterro de ferrovia e as dobras da encosta.

## Relevo alemão com o DGM1 NRW {#nrw}

Na Renânia do Norte-Vestfália, escolha **DGM1 NRW** em **Relevo**: o modelo de terreno por lidar de 1 m do estado, do Geobasis NRW, sob a Data Licence Germany Zero 2.0, sem chave. O zoom vai até 17. A Alemanha não tem um serviço nacional único: cada estado publica o próprio DGM1, então esta fonte cobre só a NRW. Fora dela o serviço recusa a região e a extração para com "DGM1 NRW covers North Rhine-Westphalia only".

Exemplo: Drachenfels, no Siebengebirge, sobre o Reno (1,1 km, de 47 a 324 m). O Terrarium no zoom 15 mostra duas colinas suaves; o DGM1 no zoom 16 mostra os penhascos, as pedreiras antigas, os terraços de vinhedo, as trilhas da floresta e a ferrovia à beira do rio.

## Relevo da Baviera com o DGM1 Bayern {#bavaria}

Na Baviera, escolha **DGM1 Bayern** em **Relevo**: o modelo de terreno por lidar de 1 m do estado, da Bayerische Vermessungsverwaltung, sob CC BY 4.0, sem chave. O zoom vai até 17. O estado publica o modelo em blocos de 1 km no fuso UTM 32 (EPSG:25832); o YmirLand baixa os blocos que cobrem a região (no máximo 25, ou 25 km²) e amostra cada pixel neles. Se ele pedir, escolha uma região menor ou um zoom maior.

Regiões na fronteira são comuns nos Alpes. Onde o DGM1 não tem dados (Áustria, Tchéquia, os estados vizinhos), o YmirLand completa com o Terrarium e mistura os dois ao longo de 16 pixels do lado bávaro, para a fronteira não virar um paredão; as duas fontes entram nos créditos. Uma região sem nenhum bloco bávaro para com "DGM1 Bavaria covers Bavaria only".

Exemplo: o cume do Zugspitze, na fronteira com a Áustria (1,1 km, de 2.170 a 2.962 m). O Terrarium no zoom 15 mostra um maciço suave; o DGM1 no zoom 16 mostra as cristas, as ravinas e o cume a 2.962 m, com o lado austríaco vindo do Terrarium.

## Fotos aéreas nos Países Baixos, na França, na Alemanha e em São Paulo {#aerial}

Onde uma fonte nacional de lidar cobre a região, uma foto aérea nacional costuma cobrir também. Em **Imagem**, escolha:

- **PDOK Luchtfoto** nos Países Baixos (Beeldmateriaal Nederland, CC BY 4.0);
- **IGN BD ORTHO** na França (Licence Ouverte 2.0);
- **NRW DOP** na Renânia do Norte-Vestfália (Geobasis NRW, Data Licence Germany Zero 2.0);
- **Bayern DOP** na Baviera (DOP40, Bayerische Vermessungsverwaltung, CC BY 4.0);
- **GeoSampa** na cidade de São Paulo (ortofoto de 2020, Prefeitura de São Paulo, CC BY-SA 4.0). A licença é de compartilhamento igual: se você publicar algo feito com essa foto, credite a prefeitura e mantenha a mesma licença. Aqui não há uma fonte de lidar da cidade, então o relevo continua com uma fonte mundial.

Todas são sem chave e vão até o zoom de imagem 19 (**Detalhe da imagem** ×8 no zoom 16), com pixels entre 0,1 e 0,6 m. O YmirLand pede uma imagem em Web Mercator por bloco, como no NAIP. Fora da cobertura os serviços devolvem uma imagem lisa, e a extração para com "… covers … only". Pares que combinam: AHN com PDOK, IGN RGE ALTI com IGN BD ORTHO, DGM1 NRW com NRW DOP, DGM1 Bayern com Bayern DOP.

Na fronteira os serviços pintam o lado de fora de branco ou preto puro. Onde um bloco tem esses pixels, o YmirLand pede ao serviço uma pequena máscara de transparência, para que neve e telhados brancos fiquem, e completa o lado de fora com o Sentinel-2 (EOX), que também entra nos créditos. O preenchimento é mais grosso (10 m), mas a região não fica com mancha em branco.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| "… covers … only" | o retângulo está fora da região daquela fonte | escolha o par do país certo |
| Parte da foto é menos nítida | depois da fronteira a imagem vem do Sentinel-2 | afaste o retângulo da fronteira |
| A Baviera pede uma área menor | ela baixa no máximo 25 blocos de 1 km | escolha um **Lado (m)** menor |

## Veja também

- [Fontes de mapa](sources.md)
- [Adicionar a sua fonte de mapa](own-sources.md)
