# Estados Unidos: USGS e NAIP

Os dados livres mais nítidos do YmirLand: relevo de lidar e fotos aéreas do país inteiro, em domínio público e sem chave.

## TL;DR

1. Ponha o retângulo em um lugar dos Estados Unidos.
2. Mude **Relevo** para **USGS 3DEP** e **Imagem** para **NAIP**.
3. Ponha **Zoom** em 16 e **Detalhe da imagem** em ×4 para uma área de cerca de 1 km.
4. Clique em **Importar área**.

## Relevo e imagem mais nítidos nos EUA com o USGS 3DEP e o NAIP {#usgs}

O relevo padrão (Terrarium) tem cerca de 30 m de detalhe real na maior parte do mundo, então zooms acima de 14 quase só acrescentam amostras suaves. Nos Estados Unidos, o USGS 3D Elevation Program publica relevo de lidar (1 m na maior parte do país, 10 m no resto), sem chave e em domínio público.

1. Em **Mapa real**, escolha **USGS 3DEP** em **Relevo**.
2. Suba o **Zoom** para 16, ou para 17 em uma área de até uns 600 m.
3. Escolha **NAIP** em **Imagem**, as fotos aéreas do USDA. A foto do mundo todo, de 10 m, parece borrada sobre um relevo nítido.
4. Ponha **Detalhe da imagem** em ×4.
5. Clique em **Importar área**.

| Ajuste | Um pixel em San Francisco |
| --- | --- |
| Terrarium, zoom 15 (o limite dele) | 3,8 m |
| USGS 3DEP, zoom 16 | 1,9 m |
| USGS 3DEP, zoom 17 | 0,9 m |
| NAIP, zoom 16 com **Detalhe da imagem** ×4 | 0,5 m |

- As duas fontes são de domínio público, e o YmirLand escreve os créditos em `metadata.json`.
- Falhas no relevo, como o mar ao lado da terra, recebem a altura do chão em volta.
- Quando a área vai direto para o terreno, a exportação mantém a foto no tamanho dela, mesmo sobre um terreno menor. Uma área de 1,4 km com NAIP ×4 dá uma foto de 2984 pixels.

Em Twin Peaks, em San Francisco, o 3DEP mostra os cortes das ruas, as bordas dos terraços e as cristas que a fonte do mundo todo borra.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| "USGS 3DEP covers the United States only" | o retângulo está fora do país | escolha outra fonte em [Fontes de mapa](sources.md) |
| A foto fica borrada sobre um relevo nítido | a imagem ainda é a do Sentinel-2 | ponha **Imagem** em **NAIP** e aumente **Detalhe da imagem** |
| A área é recusada no zoom 17 | uma importação cobre no máximo 16 blocos | escolha um lado de uns 600 m, ou zoom 16 |

## Veja também

- [Um lugar real como terreno](../tutorials/real-map.md)
- [Fontes de mapa](sources.md)
