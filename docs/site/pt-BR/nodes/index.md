# Todos os nodes

Todos os nodes da Biblioteca, por grupo. Cada um tem uma página com imagem, o que ligar e o que cada ajuste faz.

## TL;DR

1. Ponha o ponteiro sobre o grafo e aperte `Tab`.
2. Digite o nome de um node das tabelas abaixo e aperte **Enter**.
3. Clique no nome dele aqui para ver o que cada ajuste faz.

## Formas e alturas {#shapes}

| Node | Para que serve |
| --- | --- |
| [Arquipélago](archipelago.md) | Várias ilhas separadas por terreno baixo, prontas para o mar. |
| [Cânion](canyon.md) | Uma garganta de rio cortada em um terreno alto. |
| [Células](cells.md) | Divide o chão em células: picos, fendas ou placas. |
| [Cratera](crater.md) | Uma cratera redonda com a borda mais alta. |
| [Dunas](dunes.md) | Fileiras de dunas regulares que cobrem o terreno inteiro. |
| [Mapa de altura](height-file.md) | Começa por um mapa de altura que você já tem: PNG, JPEG ou um arquivo geográfico de elevação. |
| [Chapada](mesa.md) | Um morro de topo plano e paredes íngremes. |
| [Montanha](mountain.md) | Um maciço no meio do terreno. |
| [Ruído](noise.md) | Morros irregulares, sem direção. É o começo mais comum de uma paisagem natural, antes da erosão. |
| [Modelo OBJ](obj-model.md) | Transforma um modelo 3D em relevo, visto de cima. |
| [Rampa](ramp.md) | Uma ladeira, um cone ou uma cúpula simples. Use para inclinar um terreno ou montar uma forma à mão. |
| [Cristas](ridges.md) | Cadeias longas de montanhas para começar um terreno. |
| [Vulcão](volcano.md) | Um vulcão com cratera no topo e sulcos nas encostas. |

## Modificadores {#modifiers}

| Node | Para que serve |
| --- | --- |
| [Somar](add.md) | Põe um relevo em cima de outro. |
| [Congelar](bake.md) | Guarda o resultado de tudo o que vem antes, para que as mudanças depois dele fiquem mais rápidas. |
| [Combinar alturas](combine-heights.md) | Junta duas alturas com um entre nove modos, como as camadas de um editor de imagens. |
| [Pilha de filtros](filter-stack.md) | Roda vários filtros simples em um só node, em ordem. |
| [Fraturas](fractures.md) | Abre fendas na rocha e pode deslocar os blocos entre elas. |
| [Inverter](invert.md) | Vira o terreno de cabeça para baixo: cumes viram bacias. |
| [Lago](lake.md) | Enche o terreno de água até um nível. |
| [Níveis](levels.md) | Muda a faixa e a curva das alturas, como os Níveis de um editor de imagens. |
| [Máximo](maximum.md) | Junta dois terrenos e fica com o ponto mais alto em cada lugar. |
| [Espelhar](mirror.md) | Troca o lado leste e o lado oeste do terreno. |
| [Misturar](mix.md) | Mistura dois terrenos. |
| [Portal](portal.md) | Leva uma altura para outra parte do grafo sem uma linha comprida. |
| [Erosão pluvial](rain-erosion.md) | Corta sulcos finos por onde a água da chuva correria. É imediato. Para vales de verdade, use **Erosão por rios**. |
| [Receber portal](receive-portal.md) | A outra ponta de um **Portal**: devolve a altura em outra parte do grafo. |
| [Relevo](relief.md) | Deixa o relevo inteiro mais alto ou mais baixo. |
| [Repetir filtro](repeat-filter.md) | Roda o filtro **Térmica** várias vezes em um só node. |
| [Canais de rio](river-channels.md) | Escava canais nos caminhos em que mais água se junta. |
| [Estrada](road.md) | Nivela o chão ao longo de um caminho, para fazer o leito de uma estrada. |
| [Camadas de rocha](rock-layers.md) | Mostra as camadas da rocha como degraus nas encostas ou como lâminas longas e inclinadas. |
| [Afloramentos](rock-slabs.md) | Quebra as encostas em lajes de rocha que saem do chão. |
| [Rochas](rocks.md) | Cobre o terreno com um padrão regular de blocos. Para lajes naturais, use **Afloramentos**. |
| [Girar](rotate.md) | Gira o terreno em volta do centro. |
| [Pintar relevo](sculpt.md) | Sobe ou desce o chão onde você desenha. |
| [Suavizar](smooth.md) | Desfoca o relevo e tira os detalhes pequenos. |
| [Neve](snow.md) | Põe uma camada simples de neve acima de uma altura. É imediato. Para avalanches, derretimento e vento, use **Neve** do grupo Simulações. |
| [Subtrair](subtract.md) | Escava a forma de um relevo em outro. |
| [Condição](switch.md) | Deixa passar um entre dois terrenos, para comparar duas versões com um só controle. |
| [Terraços](terraces.md) | Corta o terreno em degraus planos. |
| [Térmica](thermal.md) | Solta as encostas íngremes, que escorregam um pouco e param mais abaixo. É rápido e bom para suavizar um começo irregular. |
| [Transladar](translate.md) | Desliza o terreno para leste ou para oeste. |
| [Transpor relevo](transplant-relief.md) | Copia um pedaço redondo de um terreno para outro e mistura a borda. |
| [Mistura tripla](triple-mix.md) | Mistura três terrenos com um só controle. |
| [Distorcer](warp.md) | Entorta o terreno em ondas, para que formas retas ou regulares pareçam naturais. |
| [Areia ao vento](wind-transport.md) | Faz o material solto escorrer de oeste para leste, como um vento constante. Para dunas de verdade, use **Dunas ao vento**. |

## Máscaras {#masks}

| Node | Para que serve |
| --- | --- |
| [Altitude e inclinação](altitude-and-slope.md) | Seleciona o terreno por altitude, por inclinação e pela direção da encosta, tudo em um node. |
| [Por altitude](altitude-mask.md) | Seleciona o terreno acima de uma altura. |
| [Pincel](brush-mask.md) | Pinta uma máscara à mão com traços retos. |
| [Curvatura](curvature.md) | Separa os vãos das cristas, para pôr sujeira em um e luz na outra. |
| [Depósitos](deposits.md) | Mostra onde o material solto pararia se as encostas escorregassem. |
| [Drenagem](drainage.md) | Mostra onde a água se junta ao descer. |
| [Habitat](habitat.md) | Seleciona o terreno plano perto de uma altitude, onde um tipo de planta viveria. |
| [Negar máscara](invert-mask.md) | Troca o preto e o branco de uma máscara. |
| [Máscara de classe](land-class-mask.md) | Escolhe uma classe do mapa do chão, como árvores ou água, e faz dela uma máscara. |
| [Lógica](logic.md) | Junta duas máscaras com E, OU ou OU exclusivo. O resultado tem só preto e branco. |
| [Máscara de arquivo](mask-file.md) | Abre uma imagem em preto e branco como máscara. |
| [Multiplicar máscaras](multiply-masks.md) | Fica só com os lugares brancos nas duas máscaras. |
| [Oclusão](occlusion.md) | Escurece os vãos, onde chega menos luz do céu. |
| [Traçado](path.md) | Desenha uma curva suave como máscara, para uma estrada ou um rio. |
| [Margens](shoreline.md) | Seleciona uma faixa fina na margem de um lago ou do mar. |
| [Mapa da simulação](simulation-map.md) | Lê um dos mapas que uma simulação deixa, como fluxo, neve ou areia. |
| [Por inclinação](slope-mask.md) | Seleciona o terreno íngreme. |
| [Estratos](strata.md) | Desenha listras por altura, como as camadas de uma parede de rocha. |

## Texturas e saída {#textures}

| Node | Para que serve |
| --- | --- |
| [Material aluvial](alluvial-material.md) | Pinta um terreno com canais úmidos e depósitos claros, a partir dos mapas de uma erosão. |
| [Paleta de bioma](biome-palette.md) | Três paletas prontas: litoral, deserto e gelo. |
| [Mesclar texturas](blend-textures.md) | Mistura duas cores com uma máscara ou em partes iguais. |
| [Correção de cor](color-grade.md) | Muda o contraste de uma cor. |
| [Cor levada pela água](colour-carried-by-water.md) | Faz a água arrastar as cores morro abaixo, pelos riachos. |
| [Desgaste da cor](colour-weathering.md) | Envelhece uma cor com sujeira nos vãos, bordas gastas e escorridos. |
| [Curvas de nível](contours.md) | Desenha as curvas de nível de um mapa topográfico sobre uma paleta. |
| [Pedra exposta](exposed-rock.md) | Mostra pedra exposta nas partes íngremes, sobre uma paleta pronta. |
| [Gradiente](gradient.md) | Uma paleta pronta, do verde escuro à neve, por altura. É um resultado rápido, sem nada para escolher. |
| [Paleta da imagem](image-palette.md) | Tira as cores de uma imagem e as espalha por altura. |
| [Classes do chão](land-classes.md) | Guarda o mapa do que cobre o chão, uma cor para cada classe, e o corrige. |
| [Paleta linear](linear-palette.md) | Uma paleta com as suas cores, dos vales aos cumes. |
| [Normais](normals.md) | Faz um mapa de normais: a direção do chão em forma de cor, para materiais em uma engine. |
| [Cor de satélite](satellite-colour.md) | Pinta o terreno com cores naturais medidas em imagens de satélite. |
| [Superfície](surface.md) | Junta uma altura e uma cor. Normalmente é o último node, e o que você exporta. |
| [Textura](texture.md) | Abre uma imagem como a cor do chão. |
| [Camada de textura](texture-layer.md) | Põe uma cor sobre outra e escolhe o lugar por altitude e inclinação. |
| [Cor da água](water-depth.md) | Pinta a água pela profundidade e a terra pela altura. |
| [Desgaste](weathering.md) | Mostra terra exposta nos caminhos da água, sobre uma paleta pronta. |

## Simulações {#simulations}

| Node | Para que serve |
| --- | --- |
| [Vazão acumulada](cumulative-discharge.md) | Soma toda a água que passou por cada lugar durante a chuva. |
| [Mapas da erosão](erosion-maps.md) | Dá os mapas da **Erosão hidráulica**: lama na água, fluxo, desgaste ou depósitos. |
| [Inundação](flood.md) | Chove no terreno e dá a superfície da água que se junta. |
| [Vale glacial](glacial-valley.md) | Uma geleira rápida que desgasta os vales altos. Para vales em U pelo terreno todo, use **Vales de geleira**. |
| [Vales de geleira](glacial-valleys.md) | Esculpe o terreno como o gelo: vales largos de fundo redondo. |
| [Geleira e mar](glacier-and-sea.md) | Monta um litoral com uma geleira que chega ao mar e se quebra em gelo flutuante. |
| [Erosão hidráulica](hydraulic-erosion.md) | Acompanha a chuva, a água em movimento e a lama, um passo por vez. Dá detalhe fino, e você pode parar e continuar. |
| [Placas de gelo](ice-floes.md) | Dá o gelo flutuante de **Geleira e mar** como máscara. |
| [Rio sinuoso](meandering-river.md) | Acha o rio mais longo do terreno e deixa as curvas crescerem, andarem e se soltarem. |
| [Pigmento no fluxo](pigment-transport.md) | Faz a água da chuva levar as cores de uma textura e misturá-las no caminho. |
| [Colonização vegetal](plant-colonization.md) | Uma máscara rápida de onde as plantas se espalham, por umidade e inclinação. Para tipos de planta e clareiras, use **Vegetação em cadeia**. |
| [Vegetação em cadeia](plant-succession.md) | Faz crescer capim, arbustos, árvores jovens e floresta madura, um depois do outro. |
| [Paleta polar](polar-palette.md) | Pinta a terra, o mar e o gelo de **Geleira e mar**. |
| [Leito fluvial](river-bed.md) | Escava um leito por onde passa a maior parte da água da chuva. |
| [Erosão por rios](river-erosion.md) | Deixa os rios cortarem o terreno até os vales se juntarem. É o node que faz uma paisagem parecer real. |
| [Queda de rochas](rockfall.md) | Solta pedras das paredes íngremes e as deixa rolar até parar. |
| [Deslizamento](rockslide.md) | Faz o terreno íngreme cair e se juntar no pé da encosta. |
| [Espessura da neve](snow-depth.md) | Dá a profundidade da neve do node simples **Neve** (Modificadores) como máscara. |
| [Neve](snowfield.md) | Cobre o terreno com neve que desliza, derrete e se junta com o vento. |
| [Competição de espécies](species-competition.md) | Pinta o terreno com árvores e capim que disputam espaço. |
| [Profundidade da água](water-depth-mask.md) | Dá a profundidade da água de uma inundação como máscara. |
| [Dunas ao vento](wind-blown-sand.md) | Deixa o vento levar a areia e formar dunas. |

## Relacionados

- [Como os nodes funcionam](../terrain/nodes.md)
- [Erosão, rios, neve e gelo](../terrain/erosion.md)
- [Cor](../terrain/colour.md)
