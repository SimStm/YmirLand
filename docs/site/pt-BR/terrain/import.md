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

## Trazer um modelo 3D {#meshes}

1. Solte um OBJ no grafo, ou adicione **Modelo OBJ** e abra o arquivo em **Propriedades**.
2. Escolha qual eixo aponta para cima, **Y** ou **Z**.
3. Escolha a unidade do arquivo.
4. Na aba **Terreno**, ponha em **Largura** o lado maior do modelo, em metros.

| Limite | Valor |
| --- | --- |
| Tamanho do arquivo | 5 MB |
| Vértices | 100.000 |
| Triângulos | 120.000 |

O terreno usa a face mais alta em cada ponto. Cavernas, paredes verticais e os materiais do OBJ se perdem. As faces precisam ser triângulos ou polígonos convexos.

## Exportar uma malha leve {#mesh-export}

1. Selecione uma altura.
2. Em **Propriedades → Saída**, ponha **Erro alvo da malha** em 5 m.
3. Aperte `Ctrl+E`.
4. Pegue `terrain.obj` ou `terrain.usda` no ZIP. Os dois têm Y para cima, metros e UVs.
5. Abra `manifest.json` e veja `mesh.max_error_m`, a maior diferença de altura.

Se `target_met` for falso, a malha chegou ao limite de 200 linhas por lado antes do erro que você pediu. Use `height.npy` quando precisar de todas as alturas.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| O arquivo raw é recusado | grades raw não têm cabeçalho e precisam ser quadradas | exporte uma grade quadrada, ou use TIFF ou EXR |
| O terreno sai plano ou alto demais | o arquivo não diz as alturas em metros | ajuste a **Altitude máxima** à mão |
| As cavernas sumiram | uma grade de alturas guarda só a face mais alta | mantenha a caverna como malha separada na engine |

## Veja também

- [Formatos](../export/formats.md)
- [Como os nodes funcionam](nodes.md)
