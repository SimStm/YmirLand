# Landscape da Unreal

Prepare as alturas e as camadas de material para um Landscape da Unreal. Este caminho é experimental: tem testes locais, mas ainda não foi conferido dentro do Unreal Editor.

## TL;DR

1. Em **Propriedades → Saída**, mude **Destino 3D** para **Unreal Landscape**.
2. Ajuste a largura e a faixa de altitude, aperte `Ctrl+E` e extraia o ZIP inteiro.
3. Na pasta `unreal`, rode `python landscape.py ../LandscapeImport`.
4. No modo Landscape, importe `LandscapeImport/height.r16` com os valores de `unreal/README.md`.

## Exportar do YmirLand {#landscape}

1. Selecione a superfície final.
2. Em **Propriedades → Saída**, escolha **Unreal Landscape** ou **Unreal + Houdini** em **Destino 3D**.
3. Ponha a largura total do terreno em metros. Faça isso antes de recortar.
4. Escolha uma faixa de altitude que cubra todos os picos e vales. Mantenha a mesma faixa nas próximas exportações.
5. Aperte `Ctrl+E`.
6. Extraia o ZIP inteiro.

![Seleção dos dois formatos em Propriedades](/images/ui/engines.webp)

Com uma faixa de ±2048 m, cada degrau de altura tem 6,25 cm. Uma faixa maior deixa os degraus maiores.

## Importar na Unreal {#import}

1. Abra um terminal na pasta `unreal` do ZIP.
2. Rode `python landscape.py ../LandscapeImport`. O destino precisa estar vazio na primeira vez.
3. Na Unreal, abra o modo **Landscape** e importe `LandscapeImport/height.r16`.
4. Copie o número de seções, a posição e a escala de `unreal/README.md`.
5. Adicione as três camadas de material listadas no mesmo arquivo.

::: warning
Não importe o R16 da pasta principal. Ele guarda as alturas de outro jeito.
:::

## Atualizar o terreno {#update}

1. Guarde uma cópia das camadas que você pintou à mão na Unreal.
2. Exporte de novo do YmirLand com a mesma largura e a mesma faixa de altitude.
3. Rode o script no mesmo destino.
4. Importe as alturas de novo na Unreal.

Uma resolução, largura ou faixa de altitude nova precisa de uma pasta de destino nova.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A Landscape fica alta ou plana demais | a escala é diferente da exportação | copie os valores de `unreal/README.md` |
| Pontas em todo lugar depois da importação | foi usado o R16 da pasta principal | importe `LandscapeImport/height.r16` |
| O script recusa a pasta | a grade ou a escala mudou desde a última vez | escolha um destino novo |

## Veja também

- [Houdini](houdini.md)
- [Arquivos da exportação](formats.md)
