# Houdini

Carregue o terreno como campo de altura, pinte uma máscara no Houdini e traga de volta. Este caminho é experimental: tem testes locais, mas ainda não foi conferido dentro do Houdini.

## TL;DR

1. Em **Propriedades → Saída**, mude **Destino 3D** para **Houdini**, aperte `Ctrl+E` e extraia o ZIP.
2. Aponte `YML_BUNDLE` para essa pasta.
3. Cole o trecho de `houdini/README.md` em um Python SOP.
4. Pinte uma máscara, grave em PNG e carregue no YmirLand com **Máscara de arquivo**.

## Trazer uma máscara pintada no Houdini {#houdini}

1. Exporte para **Houdini** ou para os dois destinos. Extraia todo o ZIP. Mantenha **height.npy** ao lado da pasta houdini.
2. Defina YML_BUNDLE com o caminho da extração e cole o exemplo de **houdini/README.md** em um Python SOP vazio. Use **create** para criar quatro volumes. Para atualizar um heightfield alinhado, use **update** com a mesma resolução e espaçamento. Recalcule o SOP quando substituir os arquivos.
3. Pinte uma máscara sobre um pico reconhecível. Execute o exemplo **write_mask** no console Python do Houdini. No YmirLand, adicione o node de máscara de arquivo, carregue o novo PNG e conecte a uma entrada de máscara. Confira a posição do pico antes de misturar. A transferência usa 8 bits.

Os dois fluxos são experimentais. Os adaptadores têm testes locais. A validação nos editores nativos está pendente.

## Veja também

- [Landscape da Unreal](unreal.md)
- [Compartilhar uma coleção de terrenos](../projects/library.md)
