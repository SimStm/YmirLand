# Trazer alturas e modelos de outros programas

Comece de um arquivo de alturas feito em outra ferramenta, ou de um modelo 3D, e continue com nodes.

## TL;DR

1. Solte o arquivo sobre o grafo. Alturas: `.ter`, `.asc`, `.hgt`, `.tif`, `.exr`, `.r16`, `.raw`, `.r32` ou `.png` de 16 bits. Modelos: `.obj`.
2. Confira **Altitude máxima** e **Largura** na aba **Terreno**.
3. Conecte o node novo como qualquer forma de relevo.

## Trazer alturas de outras ferramentas de terreno {#height-files}

Solte um arquivo de altura no grafo, ou insira **Mapa de altura** e escolha o arquivo em Propriedades.

| Arquivo | Observações |
| --- | --- |
| `.ter` | terreno do Terragen, com alturas e largura |
| `.asc` | grade ASCII da Esri; falhas são preenchidas pelo chão em volta |
| `.hgt` | bloco SRTM; use um nome como `S23W044.hgt` para a largura certa |
| `.tif`, `.tiff` | 16 bits ou ponto flutuante de 32 bits |
| `.exr` | primeiro canal de um arquivo plano, sem compressão ou com ZIP |
| `.r16`, `.raw`, `.r32` | grade quadrada sem cabeçalho, little-endian |
| `.png` | cinza de 16 bits |

Quando o arquivo informa alturas e largura em metros, o YmirLand preenche os campos; senão, do preto ao
branco vale a altura definida na aba **Terreno**. Uma grade que não é quadrada fica só com o meio. Até 40 MB no app e 256 MB com
`ymirland-cli read-height-file --file Hills.ter`.

Estes são os formatos abertos que a maioria das ferramentas de terreno exporta. Arquivos de projeto de outras
ferramentas (os nodes e ajustes delas) não são lidos.

## Importar e exportar malhas {#meshes}

1. Arraste um OBJ ao grafo ou escolha **Modelo OBJ** e abra o arquivo em Propriedades. Escolha o eixo vertical Y ou Z e a unidade. Use triângulos ou polígonos convexos. O limite de entrada pela interface é 5 MB, 100 mil vértices e 120 mil triângulos.
2. A projeção usa a face mais alta em cada ponto. Cavernas, paredes verticais e materiais do OBJ não são preservados. A maior dimensão horizontal ocupa o quadrado do terreno. Para manter a escala, informe essa largura em metros no painel de exportação.
3. Selecione uma saída de altura. Em **Erro alvo da malha**, escolha 5 m e use Ctrl+E. A grade uniforme usa até 129 amostras por eixo. O modo adaptativo adiciona linhas e colunas até a meta ou o limite de 200 por eixo.
4. Extraia terrain.obj ou terrain.usda do ZIP. Ambos usam Y para cima, metros e coordenadas UV. O campo mesh.max_error_m em manifest.json mede o maior desvio vertical nas amostras do terreno. Se target_met for falso, confira o aviso e use height.npy para preservar a grade exportada.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| O arquivo raw é recusado | grades raw não têm cabeçalho e precisam ser quadradas | exporte uma grade quadrada, ou use TIFF ou EXR |
| O terreno sai plano ou alto demais | o arquivo não diz as alturas em metros | ajuste a **Altitude máxima** à mão |
| As cavernas sumiram | uma grade de alturas guarda só a face mais alta | mantenha a caverna como malha separada na engine |

## Veja também

- [Formatos](../export/formats.md)
- [Como os nodes funcionam](nodes.md)
