# Exibição e luz

Mude como o terreno aparece na tela: estilo, sol, céu, névoa e detalhe. Nada aqui muda o terreno nem a exportação.

## TL;DR

1. Clique em **Exibição** na vista 3D.
2. Escolha um estilo: **Realista**, **Argila**, **Dados** ou **Malha**.
3. Gire a **Luz solar** e baixe a **Elevação solar** para ter sombras mais longas.
4. Suba a **Qualidade na tela** quando quiser olhar de perto.

![O cartão Exibição](/images/ui/display.webp)

## Mostrar o relevo pequeno com luz {#lighting}

1. Abra **Exibição** na vista 3D.
2. Baixe a **Qualidade na tela** para 129.
3. Ligue **Normais e oclusão da grade**. As ravinas voltam a aparecer, na mesma malha leve.
4. Suba **Oclusão do céu** para escurecer os vãos.

![Normais da grade completa e oclusão do céu](/images/ui/lightGrid.webp)

A luz muda só a aparência, nunca as alturas. Penhascos com saliência usam a luz da malha.

## Pintar o que a água fez {#alluvial}

1. Salve o projeto e clique no modelo **Material aluvial** da **Biblioteca**.
2. Selecione **Material aluvial**. A altura erodida está em **A**, o fluxo em **B** e os depósitos na máscara.
3. Suba a intensidade para ter chão molhado mais escuro e mais areia. As encostas íngremes mostram rocha.
4. Selecione **Superfície** para ver no terreno.

![Grafo aluvial](/images/ui/alluvial.webp)

![Grade na Unity depois de reabrir a cena](/images/ui/alluvialUnity.webp)

Os dois mapas da erosão recebem a altura **original**, não a erodida, e precisam dos mesmos ajustes da erosão. Veja [Mapas da erosão](../nodes/erosion-maps.md) e [Material aluvial](../nodes/alluvial-material.md).

## Escavar vales largos e manter os mapas iguais {#broad}

1. Selecione **Erosão hidráulica**.
2. Suba **Erosão em escala ampla** para 85. Uma erosão larga roda antes da fina.
3. Clique em **Sincronizar erosão e mapas**. Os mapas que recebem a mesma altura ganham os mesmos ajustes.
4. Selecione **Superfície** de novo.

![Controle de escala ampla e sincronização](/images/ui/hydroSync.webp)

Nodes com etapas guardadas não são mudados pelo botão.

## Desenhar menos triângulos de longe {#distance}

1. Abra **Exibição** e ponha a **Qualidade na tela** em 513.
2. Ligue **Detalhe por distância**.
3. Aproxime a vista de um pico. O contador mostra quantos triângulos são desenhados.
4. Baixe a **Tolerância visual** para manter as formas pequenas, ou suba para desenhar menos.

![Malha distante](/images/ui/lodFar.webp)

![Malha de perto](/images/ui/lodNear.webp)

Isto muda só a vista. As fotos grandes (de 2K a 8K) usam a malha inteira, e a exportação usa a **Resolução** do terreno.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| Girar a vista está lento | a malha é densa | baixe a **Qualidade na tela**, ou ligue **Detalhe por distância** |
| O terreno está todo cinza | o estilo é **Argila**, ou a vista mostra uma altura sem cor | escolha **Realista** e selecione a **Superfície** |
| A exportação tem outras cores | as cores de exibição valem só na tela | conecte uma cor na **Superfície** |

## Veja também

- [Fotos em até 8K e caminhada](photo.md)
- [Vistas, no tour pela interface](../guide/interface.md#views)
- [Cor](../terrain/colour.md)
