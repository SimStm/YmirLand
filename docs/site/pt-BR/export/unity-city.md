# Ruas, prédios e árvores na Unity

Transforme um lugar real em uma cena da Unity. O pacote do YmirLand monta malhas de ruas simples, prédios modulares e árvores sobre o terreno, a partir do `city.json` do mapa.

![Russian Hill na Unity, importado pelo pacote do YmirLand](/images/ui/unity-city.webp)

## TL;DR

1. Em **Mapa real**, importe uma área pequena com **Incluir ruas e prédios**. Salve o **city.json** e clique em **Novo projeto**.
2. Exporte o terreno com **Blocos Unity** e [importe na Unity](unity-terrain.md).
3. Selecione a grade na Hierarchy.
4. Escolha **Tools → YmirLand → Import Road Splines** e abra o `city.json`.
5. Faça o mesmo com **Import Modular Buildings**.
6. Escolha **Import Vegetation**, indique um modelo de árvore e abra o `city.json` de novo.
7. Salve a cena.

## O que o pacote monta {#what}

| Do mapa | Na Unity | Não inclui |
| --- | --- | --- |
| Relevo e foto | Terrains conectados, com colisor | |
| Ruas | uma malha simples por trecho, sobre o terreno, com uma spline editável | pistas, marcações, cruzamentos de verdade, pontes, túneis, trânsito |
| Prédios | paredes, portas, janelas e telhados feitos de módulos, com uma versão leve para longe | interiores, a aparência real de cada fachada |
| Árvores | o seu modelo em cada ponto mapeado | a espécie exata de cada árvore |
| Água e uso do solo | ficam no `city.json` | superfícies de água |

Ruas completas são o trabalho de outro produto, o [Arcade Road Builder](../about/arcade-road-builder.md), que sai em breve.

## Traga a área {#city}

1. Abra **Mapa real**, escolha uma região pequena e ative **Incluir ruas e prédios** antes de importar. Cada lado deve ter no máximo 0,1 grau. Use **Sobrepor vetores** para conferir a imagem. Azul indica construções e água, dourado indica vias e verde marca uso do solo e árvores.
2. Salve **city.json** ou extraia o arquivo do ZIP geográfico junto com o **osm.json**. Se o Overpass estiver indisponível, o download das imagens ainda funciona.
3. Use a região como nodes. Mantenha a Superfície original selecionada. Exporte uma grade para a Unity sem recorte. Os arquivos recebem o mesmo identificador de mapa.
4. Instale o pacote e importe a grade. Selecione a raiz, escolha **Tools → YmirLand → Import City Buildings** e abra **city.json**. Salve e reabra a cena. Projetos antigos sem identificador de mapa precisam de nova extração.

![Uma área importada, com ruas e prédios sobre a foto](/images/ui/map-area.webp)

Os telhados são planos, e os pátios ficam abertos. O importador usa o vértice mais baixo do contorno sobre o terreno e respeita a altura mínima das partes elevadas. As partes substituem o contorno geral. Se faltarem partes, podem aparecer lacunas. Água e uso do solo estão disponíveis apenas no arquivo de dados.

![Os prédios de Russian Hill na Unity](/images/ui/cityUnity.webp)

Este comando solicita dados reais. Preserve os créditos das fontes e a atribuição ao OpenStreetMap em city.json.

```sh
python -m ymirland extract-area --south -23.56 --west -46.64 --north -23.54 --east -46.62 --vectors
```

## Ruas {#streets}

Selecione novamente a raiz da grade e escolha **Tools → YmirLand → Import Road Splines**. Abra o mesmo city.json. O pacote usa Unity Splines 2.9.2. Cada trecho tem uma spline editável e uma malha estática de pavimento. Entre os pontos do OSM a rua segue uma curva Catmull-Rom centrípeta que passa por todos os pontos, então uma curva desenhada com poucos pontos sai redonda e os cruzamentos continuam ligados. Viradas acima de 50° continuam como esquinas. Editar os pontos não reconstrói o pavimento. Pontes e túneis ficam de fora. A importação limita o erro visual do terreno a 1 pixel e eleva o piso em 20 a 29 cm. Os cruzamentos têm sobreposição de malhas e ainda não têm regras de trânsito.

![As ruas de Russian Hill na Unity, sobre a foto](/images/ui/roadsUnity.webp)

### Materiais das ruas {#road-materials}

Coloque a pasta textures ao lado de city.json antes de importar as vias. Use road_asphalt_new para asfalto e pisos sem classificação, road_gravel para brita, road_rural_dirt para terra e road_cobblestone para paralelepípedos. Cada pasta aceita albedo.png, normal.png, ao.png e metallic_smoothness.png. O último mapa guarda metalicidade no canal vermelho e suavidade no alfa. A cor se repete a cada quatro metros. Sem albedo o importador usa uma cor sólida.

## Prédios modulares {#facades}

1. Selecione a raiz da grade e escolha **Tools → YmirLand → Import Modular Buildings**. Abra o `city.json`.
2. Espere: um bairro denso de 1 km leva alguns minutos.
3. Veja os filhos de um prédio. Cada malha agrupa os módulos de um acabamento. Importar de novo cria um grupo separado.

Os módulos vêm dentro do pacote, em sete estilos. Para usar os seus, ponha uma pasta `YmirLandKit` com as mesmas pastas de estilo e os mesmos nomes em `Assets`: ela tem prioridade sobre o pacote.

**Import City Buildings** faz caixas simples com telhado plano. É mais rápido e basta para uma vista de longe.

### Como o estilo é escolhido {#styles}

- O uso do prédio e os andares definem o estilo. Prédios de apartamentos viram torres a partir de sete andares.
- Sem o número de andares, o importador calcula pela altura.
- Sem altura também, vale a área: um andar abaixo de 150 m², dois abaixo de 400 m², três abaixo de 1.200 m², quatro acima disso. Casas vão até dois.

### Telhados {#roofs}

- Telhados de uma, duas ou quatro águas cobrem contornos próximos de um retângulo.
- Contornos em L, T e U são divididos em até quatro retângulos, e os telhados se encontram em rincões.
- O telhado ocupa no máximo 40% da altura do prédio. Outros contornos ficam com telhado plano.

### Portas e janelas {#windows}

- A porta fica voltada para uma rua a até 100 m. Sem rua, vai para a parede mais longa.
- Molduras e peitoris aparecem nos três andares mais próximos da rua. Os andares de cima, e as paredes a menos de 3 m de um vizinho, têm uma janela mais simples. A parede encostada em um vizinho não tem janela.
- **Tools → YmirLand → Full Facade Detail**, ligado antes de importar, mantém as molduras em toda parte.
- A partir de uns 150 m o prédio vira um volume simples com janelas pintadas. Aumente o **LOD Bias** nas configurações de Quality para a troca acontecer mais longe.

![Unity · Fachadas modulares](/images/ui/modularOffice.webp)

![Unity · Detalhe do telhado](/images/ui/roofDetail.webp)

### Prédios sólidos {#colliders}

Os prédios podem parar carros, pessoas e tiros. Escolha como em **Tools → YmirLand → Building Colliders** antes de importar:

| Opção | Os prédios são sólidos | Bom para |
| --- | --- | --- |
| **Near Players** (padrão) | até 150 m de cada jogador | dirigir e andar em uma cidade grande |
| **Everywhere** | sempre | áreas pequenas, e bots ou tiros longe dos jogadores |
| **None** | nunca | imagens e vistas aéreas |

Com **Near Players**, a cidade segue a câmera principal até você dizer quem são os jogadores. Ponha o componente **Physics Focus** no prefab do jogador, ou chame por script:

```csharp
using YmirLand;

CityColliders.AddFocus(player.transform);        // os prédios em volta ficam sólidos
CityColliders.AddFocus(jet.transform, 400);      // alcance maior, em metros
CityColliders.RemoveFocus(player.transform);
CityColliders.RefreshAll();                      // agora, sem esperar o próximo passo da física: após criar ou teleportar
city.Everywhere = true;                          // todos os prédios de uma cidade
```

- **Radius** e **Margin** ficam no componente *City Colliders* da cidade. Um prédio continua sólido durante a margem (40 m) atrás de você, então não fica ligando e desligando na borda.
- **Multiplayer:** o servidor adiciona um foco para cada jogador, e cada cliente só para o seu. Um servidor não tem câmera, então sem foco nada fica sólido. Partidas em cenas de física separadas no mesmo servidor não afetam umas às outras.
- O que precisa bater em um prédio longe dos jogadores, como um bot ou um tiro longo, precisa do próprio foco, ou de **Everywhere**.
- Os colisores usam o volume simples do prédio: molduras de janela e telhados inclinados não entram.
- Cidade já importada: chame `CityImporter.AddColliders(city, BuildingColliders.NearPlayers)` em um script de editor.

### Materiais dos prédios {#building-materials}

Mantenha a pasta textures ao lado de city.json ao extrair o exemplo. Cada acabamento usa a pasta correspondente, como facade_brick_red, window_glass ou roof_tiles_clay. O importador lê albedo.png como cor, normal.png como mapa de normais e ao.png e metallic_smoothness.png como dados lineares. Sem albedo, mantém a cor sólida. Telhados planos repetem o cascalho a cada quatro metros. O vidro das janelas é transparente e brilhante (Standard da pipeline padrão e URP Lit). Cada abertura envidraçada atravessa a parede. Um fundo escuro (window_interior) fica 5 cm atrás do vidro, logo fora do volume do prédio, então nem o vidro nem as janelas acesas mostram a parede. As portas continuam opacas. building:material e roof:material escolhem o acabamento da fachada e do telhado (tijolo, concreto, vidro, metal ou reboco; telha, metal ou ardósia), e building:colour e roof:colour tingem reboco, concreto, metal e telhados. Prédios com o mesmo acabamento e cor parecida dividem um único material. Tools > YmirLand > Lit Windows (Night) acende cerca de um terço dos interiores das janelas com uma luz quente (vitrines de loja com o dobro da chance). A escolha de cada janela é estável: o mesmo city.json acende as mesmas janelas em toda importação. Scripts definem CityImporter.LitWindows com uma fração entre 0 e 1. A luz é emissão, então também entra nos lightmaps.

![Unity · PBR](/images/ui/pbrHouse.webp)

## Árvores {#trees}

1. Exporte uma árvore em FBX pelo AskrGarden e arraste o arquivo para Assets na Unity. O pacote de exemplo inclui Vegetation/english_oak.fbx e Vegetation/scots_pine.fbx.
2. Selecione a raiz da grade importada. Abra **Tools → YmirLand → Import Vegetation** e atribua o FBX ou um prefab ao campo **Fallback model**. Se quiser, atribua um modelo por classe em **Broadleaved** (folhosas), **Needleleaved** (coníferas) e **Palm** (palmeiras).
3. Clique em **Choose city.json and plant** e selecione o arquivo da região. Salve a cena. Cada árvore mantém o vínculo com o modelo original.

Cada árvore usa o modelo da sua classe de folha. A classe vem do gênero ou da espécie no OSM, como Pinus, Picea ou Syagrus, ou então de leaf_type. Árvores sem classe conhecida, ou de uma classe sem modelo atribuído, usam o modelo padrão (fallback). Sem ele, essas árvores ficam de fora e o Console informa quantas. Fileiras de árvores (natural=tree_row) viram uma árvore a cada 8 m. As árvores geradas na mata seguem o leaf_type dela: mata mista alterna as duas classes, e as coníferas ficam com 10 a 18 m. Na ausência de altura, o importador usa 7 m. Uma segunda importação cria outro grupo. Desfaça a primeira para substituí-la. Para preencher áreas de mata, ative **Incluir ruas e prédios** e escolha **Espaçamento na floresta** antes de importar. Experimente 12 m. Reduza o espaçamento para aumentar a densidade. Deixe desativado para manter apenas os pontos mapeados.

Os pontos verde-água indicam árvores geradas em polígonos de floresta e mata. A grade inclui deslocamentos aleatórios e se repete com o mesmo recorte e ajustes. As alturas de 6 a 12 m são estimativas. O plantio evita construções, vias, água, vazios internos e a proximidade de árvores mapeadas. O limite é de 500 árvores adicionais por extração. Se aparecer o aviso de limite, escolha uma região menor.

![Uma rua com árvores do AskrGarden na Unity](/images/ui/forestUnity.webp)

![AskrGarden · Unity](/images/ui/oakUnity.webp)

## Resolução de problemas

| O que você vê | Por quê | Como resolver |
| --- | --- | --- |
| "Select the terrain exported from the same geographic area" | os dois arquivos vêm de importações diferentes | exporte os dois da mesma importação, sem recorte |
| "No building footprints in this area" | ninguém os mapeou | importe a área de novo com **OpenStreetMap + Overture** |
| Prédios na altura errada ao lado das ruas | eles foram importados antes das ruas | desfaça, importe as ruas e depois os prédios |
| O carro atravessa os prédios | a cidade foi importada sem colisores, ou não há ninguém por perto em **Near Players** | ponha **Physics Focus** no jogador, ou veja [Prédios sólidos](#colliders) |
| O Unity Editor fica lento com muitas árvores | cada árvore é um objeto | plante um prefab com níveis de detalhe, ou uma área menor |

## Veja também

- [Do mapa para a Unity](../tutorials/map-to-unity.md), o vídeo
- [Terreno na Unity](unity-terrain.md)
- [Prédios e ruas de um mapa real](../maps/buildings.md)
