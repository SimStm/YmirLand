# Rocha

Mostre do que o chão é feito: camadas cortadas em degraus, lajes, fendas, pedras que se soltam e rolam, e paredões que avançam sobre o vazio.

## TL;DR

1. Adicione **Camadas de rocha** depois de uma forma de relevo. Escolha **Degraus** para patamares ou **Lâminas inclinadas** para camadas longas.
2. Suba a intensidade até as camadas aparecerem nas encostas.
3. Adicione **Queda de rochas** por último, para os pedaços se soltarem das paredes e se acumularem embaixo.
4. Em **Mapas desta simulação**, clique em **Pedras** ou **Cascalho** para colorir só os detritos.

## Quebrar a rocha e deixar cair {#rockfall}

1. Adicione **Camadas de rocha** depois de um relevo. **Lâminas inclinadas** desenha camadas longas pelo terreno todo, inclusive no plano, com algumas falhas; **Degraus** segue a altitude, como antes. **Força do relevo** passa do tamanho natural: em 100 as camadas remodelam o terreno.
2. Em **Fraturas**, **Blocos deslocados** faz cada pedaço entre as fendas afundar e inclinar por conta própria.
3. Adicione **Queda de rochas** por último. Pedaços se soltam das paredes mais íngremes que o **ângulo de repouso**, rolam e param. Os pequenos se acumulam como cascalho; os grandes ficam como pedras soltas.
   - **Número de pedras** chega a 120.000 pedaços, cada um acompanhado separadamente. **Tamanho das pedras** é o da maior.
   - **Quique** leva as pedras mais longe e espalha para os lados.
4. Em **Mapas desta simulação**, adicione **Pedras**, **Cascalho**, **Caminhos** ou **Cicatrizes** como máscaras, por exemplo para colorir só o entulho.

Pedras e encostas são medidas em metros: elas usam a largura do terreno. Uma pedra menor que uma amostra só conta como cascalho, então aumente a resolução para ver as pequenas. Pelo mesmo motivo, a Erosão por rios em **Vales abertos** suaviza as margens de um terreno alto para a sua largura.

## Modelar um penhasco com saliência {#cliff}

1. Salve o projeto antes de escolher **Penhasco** na biblioteca. O preset substitui o grafo. A altura de **Chapada** entra em A de **Superfície** e a textura entra em B.
2. Selecione **Superfície**. Em **Avanço**, experimente 16%. Para um terreno de 2.000 m, o topo avança até 320 m. A direção parte do norte em 0° e passa pelo leste em 90°. Uma máscara opcional limita tanto o deslocamento quanto a mistura de cores.

![Penhasco e conexões](/images/ui/cliff.webp)

3. Clique em **Perfil** na vista 3D. Aumente a altura da borda para deslocar só o topo. Reduza a transição para concentrar a dobra. Verifique se há cruzamentos na malha. Para desativar o efeito, zere o avanço.

![Silhueta da saliência](/images/ui/cliffSide.webp)

Exporte com **Superfície** selecionada. O ZIP inclui a grade completa em `terrain-full.ply` com UVs, a malha simplificada em OBJ e USD e os pontos em XYZ. Confira `mesh.target_met` em `manifest.json` antes de usar a malha adaptativa. O deslocamento é aplicado na saída 3D. Os mapas de altura, as normais de relevo e os Terrains nativos da Unity mantêm o relevo sem avanço. Para representar a saliência na Unity, importe o OBJ como malha.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Nenhuma pedra | cada uma é menor que uma amostra | suba a **Resolução** ou o **Tamanho das pedras** |
| Sem saliência na Unity | um Terrain da Unity guarda uma altura por ponto | importe a malha OBJ do ZIP |
| Camadas só nas paredes | o resto do chão é plano | escolha **Lâminas inclinadas** |

## Veja também

- [Cânions e desfiladeiros](../tutorials/canyon.md)
- [Floresta, paredões e quedas d'água](../tutorials/forest.md)
- [Erosão, rios, neve e gelo](erosion.md)
