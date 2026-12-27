# Rocha

Mostre do que o chão é feito: camadas cortadas em degraus, lajes, fendas, pedras que se soltam e rolam, e paredões que avançam sobre o vazio.

## TL;DR

1. Adicione **Camadas de rocha** depois de uma forma de relevo. Escolha **Degraus** para patamares ou **Lâminas inclinadas** para camadas longas.
2. Suba a intensidade até as camadas aparecerem nas encostas.
3. Adicione **Queda de rochas** por último, para os pedaços se soltarem das paredes e se acumularem embaixo.
4. Em **Mapas desta simulação**, clique em **Pedras** ou **Cascalho** para colorir só os detritos.

## Mostrar as camadas da rocha {#layers}

1. Adicione **Camadas de rocha** depois de uma forma de relevo.
2. Escolha o **Tipo**: **Lâminas inclinadas** para camadas longas em todo lugar, até no plano, ou **Degraus** para patamares que seguem a altitude.
3. Suba a intensidade até as camadas aparecerem.
4. Suba **Força do relevo** para as camadas remodelarem o terreno.

## Rachar o chão em blocos {#cracks}

1. Adicione **Fraturas** depois das camadas.
2. Mova **Células por lado** para ter blocos maiores ou menores.
3. Suba **Blocos deslocados**. Cada bloco afunda e inclina por conta própria.

Para blocos que rompem as encostas, use [Afloramentos](../nodes/rock-slabs.md) e suba **Cobrir o terreno**.

## Deixar as pedras caírem {#rockfall}

1. Adicione **Queda de rochas** como último node de altura.
2. Baixe o **Ângulo de repouso** para mais paredes se quebrarem.
3. Ajuste **Número de pedras** e **Tamanho das pedras**. O tamanho é o da maior pedra.
4. Suba **Quique** para mandar as pedras mais longe.
5. Em **Mapas desta simulação**, clique em **Pedras**, **Cascalho**, **Caminhos** ou **Cicatrizes** para usar como máscaras.

Os pedaços pequenos se acumulam como cascalho, e os grandes ficam como pedras soltas, até 120.000 delas.

As pedras são medidas em metros, pela **Largura** do terreno. Uma pedra menor que uma amostra só conta como cascalho, então suba a **Resolução** para ver as pequenas.

## Modelar um penhasco com saliência {#cliff}

1. Salve o projeto, porque um modelo pronto substitui o grafo.
2. Clique no modelo **Penhasco** da **Biblioteca**.
3. Selecione **Superfície**.
4. Ponha **Avanço** em 16. Em um terreno de 2.000 m, o topo avança até 320 m.
5. Ajuste a **Direção**: 0° é norte e 90° é leste.
6. Clique em **Perfil** na vista 3D.
7. Suba a **Altura da borda** para mover só o topo.
8. Baixe a **Transição** para uma dobra mais marcada.
9. Confira se o penhasco não atravessa a si mesmo. Avanço 0 desliga o efeito.

![Penhasco e conexões](/images/ui/cliff.webp)

![Silhueta da saliência](/images/ui/cliffSide.webp)

## Exportar o penhasco {#cliff-export}

1. Selecione **Superfície** e use como saída final.
2. Aperte `Ctrl+E`.
3. No seu motor, importe o OBJ ou o USD do ZIP como malha.

Só as malhas têm a saliência. Mapas de altura e Terrains da Unity guardam uma altura para cada ponto, então ficam com o terreno sem ela. A grade completa está em `terrain-full.ply`. Se `mesh.target_met` for falso em `manifest.json`, a malha leve não chegou ao erro que você pediu.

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
