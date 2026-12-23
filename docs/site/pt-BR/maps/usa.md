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
2. Suba o **Zoom** para 16 ou 17 (o Terrarium para no 15). No zoom 16 um pixel tem cerca de 1,9 m em San Francisco; no 17, cerca de 0,9 m. O limite de 16 blocos continua valendo, então o zoom 17 cobre cerca de 600 m.
3. Busque a região. O YmirLand pede ao serviço do USGS um GeoTIFF de ponto flutuante sobre o quadro de blocos e o reamostra para Web Mercator.

A extração credita o USGS no `metadata.json`. Falhas nos dados (mar ao lado de terra coberta) recebem a altura do terreno em volta. Fora dos Estados Unidos o serviço não tem dados, e a extração para com "USGS 3DEP covers the United States only".

Exemplo: em Twin Peaks (San Francisco, 880 m), o Terrarium no zoom 15 dá pixels de 3,8 m; o USGS 3DEP no zoom 16 dá pixels de 1,9 m, com cortes de rua, bordas de terraço e cristas que o Terrarium borra.

Relevo nítido sob imagem Sentinel-2 de 10 m parece borrado. Nas mesmas regiões, escolha **NAIP** em **Imagem**: fotos aéreas dos Estados Unidos (0,3 a 1 m, USDA National Agriculture Imagery Program pelo USGS, domínio público, sem chave). Com **Detalhe da imagem** ×4 no zoom 16, um pixel da textura tem cerca de 0,5 m. O NAIP vai até o zoom de imagem 19. Fora dos Estados Unidos o serviço devolve imagens pretas, e a extração para com "NAIP covers the United States only".

As fotos da região são salvas em JPEG (`texture.jpg` no ZIP), então os detalhes ×4 e ×8 ficam abaixo do limite de 6 MB de imagem de um grafo. Quando a região vai direto para o terreno (foto sobre o relevo a 100%, sem máscara), a exportação mantém a foto na resolução própria em `base-color.png` e nas texturas dos blocos da Unity, mesmo com um terreno menor. Exemplo: 1,4 km com NAIP ×4 e terreno 1025 dá uma foto de 2984 px (cerca de 0,5 m por pixel) sobre uma grade de alturas de 1,4 m.

## Veja também

- [Um lugar real como terreno](../tutorials/real-map.md)
- [Fontes de mapa](sources.md)
