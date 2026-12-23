# Fontes de mapa

De onde vêm o relevo, a foto e as ruas de um mapa real, o quanto cada fonte é nítida e que lugares ela cobre. Todas as fontes das tabelas funcionam sem conta.

## TL;DR

1. Abra **Mapa real** e ponha o retângulo no lugar.
2. Abra **Fontes e qualidade**. As fontes que não cobrem o lugar avisam.
3. Escolha o **Relevo** e a **Imagem** mais nítidos que o cobrem, com ajuda das tabelas abaixo.
4. Deixe uma reserva em **Se falhar, usar**.
5. Clique em **Importar área**. Os créditos entram sozinhos.

## Relevo {#relief}

| Fonte | Cobre | Detalhe real | Mais |
| --- | --- | --- | --- |
| **Terrarium** (padrão) | o mundo | cerca de 30 m, melhor em alguns países | |
| **Copernicus GLO-30 · AWS** | o mundo | cerca de 30 m, com árvores e prédios nas alturas | [Mundo](world.md) |
| **USGS 3DEP** | Estados Unidos | 1 m na maior parte do país, 10 m no resto | [Estados Unidos](usa.md) |
| **AHN** | Países Baixos | 0,5 m | [Europa](europe.md#ahn) |
| **IGN RGE ALTI** | França | 1 m, 5 m em partes das montanhas | [Europa](europe.md#ign) |
| **DGM1 NRW** | Renânia do Norte-Vestfália | 1 m | [Europa](europe.md#nrw) |
| **DGM1 Bayern** | Baviera | 1 m | [Europa](europe.md#bavaria) |

## Foto {#photo}

| Fonte | Cobre | Tamanho de um pixel |
| --- | --- | --- |
| **Sentinel-2 · EOX** (padrão) | o mundo | 10 m |
| **Sentinel-2 · AWS** | o mundo, cenas recentes | 10 m |
| **NAIP** | Estados Unidos | 0,3 a 1 m |
| **PDOK Luchtfoto**, **IGN BD ORTHO**, **NRW DOP**, **Bayern DOP** | Países Baixos, França, Renânia do Norte-Vestfália, Baviera | 0,1 a 0,6 m |
| **GeoSampa** | cidade de São Paulo | 0,1 a 0,6 m |

## Ruas, prédios e árvores {#vectors}

Vêm do **OpenStreetMap**, com o **Overture Maps** de reserva. O Overture também completa prédios que ninguém mapeou ([Prédios e ruas](buildings.md)).

## Licenças {#licences}

Cada importação grava as fontes e os créditos em `metadata.json` e os mostra na imagem. Mantenha-os no seu jogo ou mapa. Google Maps, Mapbox e serviços parecidos não estão aqui porque os termos deles proíbem guardar ou exportar os dados.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| **não cobre esta área** | a fonte é nacional | escolha outra, ou uma fonte mundial |
| Relevo nítido sob uma foto borrada | a foto é a de 10 m | escolha uma foto nacional e suba o **Detalhe da imagem** |
| Falta um país | ninguém o adicionou ainda | [adicione a sua fonte](own-sources.md) |

## Veja também

- [Seu primeiro mapa real](../guide/first-map.md)
- [Quando um serviço de mapas cai](fallbacks.md)
- [Fontes com chave de API](keys.md)
