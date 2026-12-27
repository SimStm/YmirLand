# Erosão, rios, neve e gelo

Água, gelo e gravidade transformam um ruído simples em paisagem. Estes nodes fazem esse trabalho e deixam mapas para você pintar.

## TL;DR

1. Adicione **Erosão por rios** depois de uma forma de relevo e deixe **Tipo** em **Vales abertos**.
2. Suba a intensidade até os vales se encontrarem. Perto de 60 funciona para a maioria das montanhas.
3. Suba **Encher os vales** para ter fundos planos.
4. Adicione **Neve** e mova a **Linha da neve** para cobrir os cumes.
5. Em **Mapas desta simulação**, clique em um mapa para usar como máscara.

## De qual eu preciso? {#choose}

| Você quer… | Node |
| --- | --- |
| vales que se encontram como uma rede de rios | **Erosão por rios** |
| pedras soltas ao pé dos paredões | **Deslizamento**, tipo **Encosta de cascalho** |
| marcas de chuva, poças e lama em detalhe | **Erosão hidráulica** |
| vales em forma de U | **Vales de geleira** |
| neve, avalanches, acúmulos do vento | **Neve** |
| uma geleira que chega ao mar | **Geleira e mar** |

## Erodir com rios {#rivers}

1. Adicione **Erosão por rios** depois de uma forma de relevo.
2. Deixe **Tipo** em **Vales abertos** para ter planos limpos, ou escolha **Ravinas finas** para muitos cortes pequenos.
3. Suba a intensidade até os vales se encontrarem.
4. Suba **Corte vertical** para rios mais fundos.
5. Suba **Encher os vales** para fundos planos.
6. Mude a **Variante** para ter outros rios com os mesmos ajustes.

Todos os ajustes estão em [Erosão por rios](../nodes/river-erosion.md).

::: info Formas que já nascem com vales
**Montanha**, **Cristas**, **Vulcão**, **Cânion** e **Arquipélago** têm um **Tipo**. **Natural (cristas e vales)** ergue o chão enquanto os rios cortam, então a forma já nasce com vales conectados. **Clássico** é a forma anterior: projetos salvos continuam com ela, e a **Grade de mundo** sempre a usa.
:::

## Acumular pedras ao pé dos paredões {#scree}

1. Adicione **Deslizamento** depois da erosão.
2. Ponha **Tipo** em **Encosta de cascalho**. As cristas ficam nítidas e as pedras param abaixo delas.
3. Mova o **Ângulo de repouso** para escolher quão íngremes são os montes.

**Assentar no ângulo** é o outro tipo: acomoda todas as encostas nesse ângulo e enche as dobras com material fino. Veja [Deslizamento](../nodes/rockslide.md).

## Cobrir os cumes de neve {#snow}

1. Adicione **Neve**.
2. Mova a **Linha da neve** até a neve começar onde você quer.
3. Suba **Avalanches** para limpar as encostas íngremes.
4. Suba **Derretimento** para tirar mais neve do lado do sol.
5. Suba **Vento** para acumular no lado abrigado.
6. Suba **Cobrir o detalhe** e **Neve funda** para uma camada grossa que esconde o chão.

Todos os ajustes estão em [Neve](../nodes/snowfield.md).

## Usar a água e a neve como máscaras {#maps}

1. Selecione **Erosão por rios** ou **Neve**.
2. Em **Propriedades**, ache **Mapas desta simulação**.
3. Clique em um mapa, como **Fluxo** ou **Depósitos**. Aparece um node de máscara.
4. Conecte na **Máscara** de uma cor ou de outro node.

A máscara usa a mesma simulação, então nada é calculado duas vezes.

Estes nodes são modelos numéricos ajustados pela aparência. Eles não preveem um lugar real.

## Erodir uma encosta com chuva {#rain}

1. Adicione **Erosão hidráulica** e conecte **Montanha** em **A**.
2. Ponha 12 passos, chuva 50 e evaporação 4.
3. Veja os canais pequenos e a lama que assenta nos lugares baixos.
4. Ponha 24 passos e compare.
5. Para fazer uma nascente, pinte um **Pincel** e conecte em **Máscara**. A chuva cai só ali, e a água pode correr para fora.

![Erosão hidráulica com chuva e evaporação](/images/ui/hydroYL.webp)

As bordas do terreno são fechadas: a água não sai do mapa.

## Ver para onde vão a água e a lama {#water-maps}

1. Adicione o node do mapa que você quer, pela tabela.
2. Conecte nele a montanha **original**, não a erodida.
3. Copie os ajustes e a máscara do node de erosão.

| Node | O que mostra |
| --- | --- |
| [Vazão acumulada](../nodes/cumulative-discharge.md) | quanta água passou em cada lugar |
| [Mapas da erosão](../nodes/erosion-maps.md) | a lama que ainda está na água, o fluxo, o chão gasto ou os depósitos |
| [Inundação](../nodes/flood.md) | a superfície da água |

Plantas podem crescer no mesmo terreno: veja [Competição de espécies](../nodes/species-competition.md) e [Colonização vegetal](../nodes/plant-colonization.md).

## Parar a erosão e continuar depois {#checkpoints}

1. Selecione **Erosão hidráulica** e ponha 12 passos com chuva 50.
2. Clique em **Guardar etapa**.
3. Ponha a chuva em 0 e suba a evaporação.
4. Clique em **Continuar**. A água e a lama que sobraram seguem em movimento, com os ajustes novos.
5. Clique em **Guardar etapa** de novo para manter esta parte também.

![Etapa guardada após 12 passos](/images/ui/erosionSaved.webp)

![Continuação com mais 12 passos](/images/ui/erosionResume.webp)

Em **12 + 12**, o primeiro número são os passos guardados e o segundo, os passos em edição.

| Botão | O que faz |
| --- | --- |
| **Guardar etapa** | mantém o resultado até ali |
| **Continuar** | roda mais passos a partir do resultado guardado |
| **Voltar à etapa** | descarta os passos em edição |
| **Reiniciar** | apaga as etapas e começa de novo pela entrada |

Cada node guarda até 12 etapas ou 240 passos, e um projeto até 480 passos. As etapas são salvas com o projeto. Se você mudar a entrada, a máscara ou a resolução, o YmirLand roda todas de novo, e a exportação faz o mesmo.

## Criar uma ilha polar {#polar}

1. Salve o projeto, porque um modelo pronto substitui o grafo.
2. Clique no modelo **Polar** da **Biblioteca**.
3. Selecione **Geleira e mar**.
4. Baixe a linha de neve para ter mais gelo.
5. Se o gelo terminar acima da costa, suba o nível do mar.
6. Suba **Passos** e **Deriva** para mandar as placas para longe.
7. Mude a **Corrente** para escolher a direção delas: 0° é leste e 90° é sul.
8. Clique em **Copiar ajustes para saídas polares**. A cor passa a seguir o mesmo gelo.
9. Selecione **Superfície** para ver tudo junto.

![Terreno polar e os dois ramos do grafo](/images/ui/polarPreset.webp)

## Ter uma máscara das placas de gelo {#floes}

1. Adicione **Placas de gelo**.
2. Conecte a montanha original em **A**.
3. Selecione **Geleira e mar** e clique em **Copiar ajustes para saídas polares** de novo.
4. Use a máscara nova para misturar duas texturas, ou exporte.

O gelo é calculado em até 257 × 257 células e ampliado para o tamanho do terreno. Os passos não têm duração real.

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| A erosão muda em outra resolução | a água segue a grade | escolha a **Resolução** final antes do ajuste fino |
| Margens de rio moles | o terreno é alto para a **Largura** dele | suba a **Largura** ou baixe a **Altitude máxima** |
| Um mapa não combina com o terreno | o mapa vem de outra simulação | crie de novo em **Mapas desta simulação** do node certo |

## Veja também

- [Terreno montanhoso](../tutorials/mountains.md)
- [Rocha](rock.md)
- [Terrenos grandes e a placa de vídeo](large-terrains.md)
