# Um lugar real como terreno

Importe Telluride, uma cidade entre montanhas no Colorado, com relevo medido, foto aérea, ruas e prédios, e dê um inverno a ela com nodes.

[![Assista ao vídeo](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/map-pt.jpg)](https://cdn.sims.dev.br/forge/media/ymirland/0.1.0/map-pt.mp4)

## TL;DR

1. Abra **Mapa real**, digite `Telluride, Colorado`, aperte Enter e clique no resultado.
2. Ponha **Lado (m)** em 4000.
3. Escolha **USGS 3DEP** em **Relevo** e **NAIP** em **Imagem**.
4. Ligue **Incluir ruas e prédios**.
5. Clique em **Importar área** e espere **Área pronta**.
6. Clique em **Novo projeto**, adicione **Neve** e ponha a cor dela sobre a foto.

## O que você vai fazer {#result}

![Telluride no app: relevo, foto aérea e nodes](/images/ui/tutorial-map.webp)

## Escolha a área e as fontes {#area}

1. Clique em **Mapa real** no alto, busque o lugar e clique no resultado.
2. Ponha **Lado (m)** em 4000. O retângulo cobre 4 × 4 km. Arraste o retângulo, ou os cantos, para mudar.
3. Em **Fontes e qualidade**, escolha **USGS 3DEP** em **Relevo** e **NAIP** em **Imagem**. As duas cobrem os Estados Unidos, são de domínio público e não pedem chave. Para outros países, veja [Fontes](../maps/sources.md).
4. Ligue **Incluir ruas e prédios**: eles vêm do OpenStreetMap.

**Árvores vistas na foto** precisa de foto com pixels de 1 m ou menos, por isso não acha nada numa área tão larga. Use em áreas de cerca de 1 km, como em [Do mapa para a Unity](map-to-unity.md).

## Importe e confira {#import}

1. Clique em **Importar área**. Leva de segundos a poucos minutos, conforme os serviços.
2. Veja a imagem. Azul marca prédios e água, dourado marca ruas, verde marca o uso do solo.
3. Clique em **3D** para ver o relevo na escala real.

## Trabalhe sobre ela {#nodes}

1. Clique em **Novo projeto** e confirme o nome. A área vira nodes: a altura, a foto e uma **Superfície**.
2. Adicione **Neve** sobre a altura, em 60, com **Linha da neve** em 45. Nos mapas dela, clique em **Neve**: a máscara de onde há neve.
3. Adicione **Cor de satélite** sobre a **Neve**, em 15, com a paleta de calota de gelo.
4. Adicione uma **Camada de textura**: a foto em **A**, a cor da neve em **B** e a máscara **Neve** em **Máscara**.
5. Em **Superfície**, conecte **Neve** em **A** e a **Camada de textura** em **B**.

Os créditos das fontes ficam na imagem, no projeto e em toda exportação. Mantenha-os ao publicar.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| "USGS 3DEP covers the United States only" | a área fica em outro país | escolha uma fonte daquele país, ou **Terrarium** |
| Nenhuma árvore | a foto é grossa demais para copas soltas | escolha uma área menor ou aumente **Detalhe da imagem** |
| A importação parou | um serviço não respondeu | importe de novo; o que já baixou fica guardado |

## Veja também

- [Seu primeiro mapa real](../guide/first-map.md)
- [Do mapa para a Unity](map-to-unity.md)
- [Estados Unidos](../maps/usa.md)
