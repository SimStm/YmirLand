# Houdini

Carregue o terreno como campo de altura, pinte uma máscara no Houdini e traga de volta. Este caminho é experimental: tem testes locais, mas ainda não foi conferido dentro do Houdini.

## TL;DR

1. Em **Propriedades → Saída**, mude **Destino 3D** para **Houdini**, aperte `Ctrl+E` e extraia o ZIP.
2. Aponte `YML_BUNDLE` para essa pasta.
3. Cole o trecho de `houdini/README.md` em um Python SOP.
4. Pinte uma máscara, grave em PNG e carregue no YmirLand com **Máscara de arquivo**.

## Abrir o terreno no Houdini {#houdini}

1. Em **Propriedades → Saída**, escolha **Houdini** ou **Unreal + Houdini** em **Destino 3D**.
2. Aperte `Ctrl+E` e extraia o ZIP inteiro. Mantenha `height.npy` ao lado da pasta `houdini`.
3. Aponte `YML_BUNDLE` para a pasta em que você extraiu.
4. Crie um Python SOP vazio.
5. Cole o trecho de `houdini/README.md`. Ele cria quatro volumes.

| Função no trecho | Use para |
| --- | --- |
| **create** | criar volumes novos |
| **update** | mudar um campo de altura que já tem a mesma resolução e o mesmo espaçamento |

Quando exportar de novo por cima dos mesmos arquivos, recalcule o SOP.

## Trazer de volta uma máscara pintada {#mask}

1. No Houdini, pinte uma máscara sobre um pico fácil de reconhecer.
2. Rode o exemplo **write_mask** no console Python. Ele grava um PNG.
3. No YmirLand, adicione **Máscara de arquivo** e carregue o PNG.
4. Confira na vista 2D se a máscara está no mesmo pico.
5. Conecte na entrada **Máscara** de um node.

A máscara viaja com 8 bits: 256 níveis do preto ao branco.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| O script não acha os arquivos | `YML_BUNDLE` aponta para outra pasta | use a pasta em que o ZIP inteiro foi extraído |
| **update** recusa o campo de altura | a resolução ou o espaçamento é diferente | use **create** para fazer um novo |
| A máscara cai no pico errado | a imagem foi virada ou recortada | grave com o exemplo **write_mask** |

## Veja também

- [Landscape da Unreal](unreal.md)
- [Compartilhar uma coleção de terrenos](../projects/library.md)
