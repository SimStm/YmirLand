# Arquivos da exportação

Um ZIP leva o terreno em vários formatos, para você escolher o que o seu programa lê melhor.

## TL;DR

1. Confira se a bandeira está na **Superfície**, ou no node que você quer.
2. Em **Propriedades → Saída**, escolha um **Destino 3D** e marque **Mais arquivos no ZIP**.
3. Aperte `Ctrl+E`.
4. Extraia o ZIP inteiro e abra o arquivo indicado na tabela abaixo.

## Qual arquivo eu uso? {#choose}

| Programa | Arquivo | Como |
| --- | --- | --- |
| Unity | `unity/terrain.json` | [Terreno na Unity](unity-terrain.md) |
| Unreal | `unreal/` | [Landscape da Unreal](unreal.md) |
| Houdini | `houdini/` | [Houdini](houdini.md) |
| Blender, Godot, páginas web | `terrain.glb` | abra como qualquer GLB |
| Outras ferramentas de terreno | `height.tif`, `height.exr` ou o PNG de 16 bits | importe como mapa de altura |
| Seu próprio código | `height.npy` e `manifest.json` | leia a matriz e a escala |

## Levar alturas para outros programas {#exchange-formats}

Em **Propriedades → Saída**, marque os arquivos que entram no ZIP em **Mais arquivos no ZIP**:

| Arquivo | O que tem | Para que serve |
| --- | --- | --- |
| `height.exr` | alturas em metros, 32 bits | deslocamento no Blender, Houdini, Maya e em programas de composição |
| `height.tif` | alturas em metros, 32 bits, com os metros por amostra | mapas e outras ferramentas de terreno |
| `terrain.glb` | malha com cor, rugosidade, sombra e relevo | páginas web, Blender, Godot e visualizadores |

- Uma saída de máscara gera `mask.exr` e `mask.tif`, e os nodes marcados para exportar ganham os deles em `layers/`.
- Os arquivos de 32 bits guardam todos os dígitos; o PNG de 16 bits e o R16 têm 65.536 degraus entre o ponto mais baixo e o mais alto.
- A malha do GLB tem 513 vértices por lado, ou os escolhidos por **Erro alvo da malha**. O relevo mais fino fica no mapa de normais. As imagens têm até 4097 pixels por lado.
- O app também lê alturas em `.exr`: adicione como os outros [arquivos de altura](../terrain/import.md#height-files).

Pela linha de comando: `ymirland-cli build-terrain Fjord --formats '["exr","tiff","glb"]'`.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| O ZIP não tem cor | a saída final é uma altura | use **Superfície** como saída final |
| A malha parece mais simples do que a vista | o GLB tem 513 vértices por lado e guarda o relevo mais fino no mapa de normais | diminua **Erro alvo da malha**, ou use um arquivo de altura |
| As alturas saem erradas em outro programa | a imagem de 16 bits guarda só de 0 a 1 | use `height.exr` ou `height.tif`, que estão em metros |

## Veja também

- [Trazer alturas e modelos de outros programas](../terrain/import.md)
- [Terrenos grandes e a placa de vídeo](../terrain/large-terrains.md)
- [Fila e memória](queue.md)
