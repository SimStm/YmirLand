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

O [Terrain Builder](unity-builder.md#import) faz os passos 3 a 6 em uma janela só, na ordem certa. O menu faz um de cada vez.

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

1. No YmirLand, abra **Mapa real** e escolha uma região pequena, de até 0,1 grau de cada lado.
2. Ligue **Incluir ruas e prédios**.
3. Para encher as matas de árvores, escolha **Espaçamento na floresta**. 12 m é um bom começo.
4. Clique em **Importar área**.
5. Ligue **Sobrepor vetores** e compare as linhas com a foto.
6. Salve o **city.json**.
7. Clique em **Novo projeto** e exporte o terreno para a Unity, sem recorte.

![Uma área importada, com ruas e prédios sobre a foto](/images/ui/map-area.webp)

| Cor no mapa | O que é |
| --- | --- |
| Azul | prédios e água |
| Dourado | ruas |
| Verde | uso do solo e árvores |
| Pontos verde-água | árvores acrescentadas nas matas |

O terreno e o `city.json` levam o mesmo número de mapa, então o pacote percebe quando não combinam. Um projeto feito antes de esse número existir precisa de uma importação nova.

Pela linha de comando:

```sh
python -m ymirland extract-area --south -23.56 --west -46.64 --north -23.54 --east -46.62 --vectors
```

::: warning Créditos
Mantenha os créditos que vêm no `city.json`, inclusive o do OpenStreetMap, quando publicar a cena.
:::

## Ruas {#streets}

1. Selecione a raiz da grade na Hierarchy.
2. Escolha **Tools → YmirLand → Import Road Splines**.
3. Abra o `city.json`. Cada trecho ganha uma malha e uma spline.

![As ruas de Russian Hill na Unity, sobre a foto](/images/ui/roadsUnity.webp)

- As ruas ficam de 20 a 29 cm acima do chão, para o terreno não aparecer através delas.
- As curvas saem redondas. Viradas acima de 50° continuam como esquinas.
- As malhas se sobrepõem nos cruzamentos, e não há regras de trânsito.
- Pontes e túneis ficam de fora.
- Mover os pontos de uma spline não refaz a malha dela.
- A partir de 50 mil trechos, como em um país inteiro, as ruas são juntadas por bloco e por piso e ficam sem splines. Um objeto para cada trecho pediria mais memória do que a maioria dos computadores tem.

O pacote instala o Unity Splines 2.9.2.

### Materiais das ruas {#road-materials}

1. Ponha uma pasta `textures` ao lado do `city.json` antes de importar as ruas.
2. Dentro dela, crie uma pasta para cada piso da tabela.
3. Ponha as imagens em cada pasta: `albedo.png`, `normal.png`, `ao.png` e `metallic_smoothness.png`.
4. Importe as ruas.

| Pasta | Onde é usada |
| --- | --- |
| `road_asphalt_new` | asfalto, e ruas sem piso conhecido |
| `road_gravel` | brita |
| `road_rural_dirt` | terra |
| `road_cobblestone` | paralelepípedo |

A textura se repete a cada 4 m. Em `metallic_smoothness.png`, o vermelho é o metálico e o alfa é a suavidade. Sem `albedo.png`, a rua fica com uma cor lisa.

## Prédios modulares {#facades}

1. Selecione a raiz da grade e escolha **Tools → YmirLand → Import Modular Buildings**. Abra o `city.json`.
2. Espere: um bairro denso de 1 km leva alguns minutos.
3. Veja os filhos de um prédio. Cada malha agrupa os módulos de um acabamento. Importar de novo cria um grupo separado.

Os módulos vêm dentro do pacote, em sete estilos. Para usar os seus, ponha uma pasta `Kit` com as mesmas pastas de estilo e os mesmos nomes em `Assets/SIMSDEV/YmirLand`: ela tem prioridade sobre o pacote. Uma `Assets/YmirLandKit` feita antes continua valendo.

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

1. Ponha uma pasta `textures` ao lado do `city.json` antes de importar os prédios.
2. Dentro dela, crie uma pasta para cada acabamento, como `facade_brick_red`, `window_glass` ou `roof_tiles_clay`.
3. Ponha `albedo.png`, `normal.png`, `ao.png` e `metallic_smoothness.png` em cada pasta.
4. Importe os prédios.

![Unity · PBR](/images/ui/pbrHouse.webp)

| Etiqueta no mapa | O que muda |
| --- | --- |
| `building:material` | as paredes: tijolo, concreto, vidro, metal ou reboco |
| `roof:material` | o telhado: telha, metal ou ardósia |
| `building:colour`, `roof:colour` | o tom do reboco, do concreto, do metal e dos telhados |

Sem `albedo.png`, o acabamento fica com uma cor lisa. Prédios com o mesmo acabamento e uma cor parecida dividem um material. O vidro das janelas é transparente na pipeline padrão e na URP.

### Janelas acesas à noite {#night}

1. Ligue **Tools → YmirLand → Lit Windows (Night)**.
2. Importe os prédios. Cerca de um terço das janelas acende, e as vitrines de loja, com o dobro da chance.

O mesmo `city.json` sempre acende as mesmas janelas. A luz é emissão, então também entra nos lightmaps. Em um script, ponha em `CityImporter.LitWindows` um valor entre 0 e 1.

## Árvores {#trees}

1. Exporte uma árvore em FBX do [AskrGarden](https://forge.sims.dev.br/br/askrgarden/) e arraste para `Assets`. Qualquer prefab de árvore também serve.
2. Selecione a raiz da grade.
3. Escolha **Tools → YmirLand → Import Vegetation**.
4. Arraste as suas árvores para a lista, quantas quiser.
5. Em **Type** (tipo), escolha que árvores do mapa usam cada modelo, e em **How Often** (com que frequência), quanto ele é usado entre os do mesmo tipo.
6. Clique em **Choose city.json and plant** e abra o arquivo.
7. Salve a cena.

![Uma rua com árvores do AskrGarden na Unity](/images/ui/forestUnity.webp)

![AskrGarden · Unity](/images/ui/oakUnity.webp)

### Qual modelo cada árvore recebe {#tree-models}

- O gênero ou a espécie no mapa escolhe a classe. Sem eles, o tipo de folha escolhe.
- Um tipo pode ter quantos modelos você quiser: cada árvore do mapa usa um deles.
- Uma árvore de tipo desconhecido, ou de um tipo sem modelo, usa um modelo do tipo **Any** (qualquer). Sem ele, a árvore fica de fora, e o Console diz quantas foram.
- **Trees**, no [Terrain Builder](unity-builder.md#import), tem a mesma lista e diz quantas árvores de cada tipo o mapa tem.
- Uma fileira de árvores vira uma árvore a cada 8 m.
- Uma árvore sem altura fica com 7 m.
- Importar de novo cria um segundo grupo. Desfaça o primeiro antes de trocar.

### Árvores dentro das matas {#woods}

**Espaçamento na floresta**, em **Mapa real**, acrescenta árvores dentro das matas do mapa. Um espaçamento menor deixa a mata mais densa. Desligado, você recebe só as árvores que alguém mapeou.

- Elas ficam longe de prédios, ruas, água e árvores mapeadas.
- As alturas são estimativas: de 6 a 12 m, e de 10 a 18 m para coníferas.
- A mesma área com os mesmos ajustes sempre dá as mesmas árvores.
- Uma importação acrescenta até 500 delas. Se chegar ao limite, escolha uma área menor.

### Árvores vistas na foto {#photo-trees}

O mapa costuma ter poucas árvores isoladas. Com uma foto aérea, o YmirLand também pode colocar uma árvore em cada copa que vê na imagem.

1. Em **Mapa real**, ligue **Incluir ruas e prédios** e escolha uma foto aérea com pixels de até 1 m, que não seja do Sentinel-2.
2. Ligue **Árvores vistas na foto** (**Trees seen in the photo** na interface em inglês).
3. Clique em **Importar área**, salve o `city.json` e rode **Import Vegetation** na Unity como de costume.

O resultado é uma estimativa, de até 4.000 árvores, começando pelas copas mais largas. A altura vem da largura da copa, a espécie não é conhecida, arbustos e alguns gramados são tomados por árvores e copas vermelhas ou sem folhas ficam de fora. As árvores do mapa têm preferência sobre as da foto, e nenhum tronco fica dentro de prédio, água ou calçada. Use um modelo de árvore que termine em impostor ou seja descartado de longe, porque milhares de árvores detalhadas deixam a cena lenta. Pela linha de comando, acrescente `--photo-trees` ao `extract-area --vectors`; pelo MCP, ponha `photo_trees` em true.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| "Select the terrain exported from the same geographic area" | os dois arquivos vêm de importações diferentes | exporte os dois da mesma importação, sem recorte |
| "No building footprints in this area" | ninguém os mapeou | importe a área de novo com **OpenStreetMap + Overture** |
| Prédios na altura errada ao lado das ruas | eles foram importados antes das ruas | desfaça, importe as ruas e depois os prédios |
| O carro atravessa os prédios | a cidade foi importada sem colisores, ou não há ninguém por perto em **Near Players** | ponha **Physics Focus** no jogador, ou veja [Prédios sólidos](#colliders) |
| O Unity Editor fica lento com muitas árvores | cada árvore é um objeto | plante um prefab com níveis de detalhe, ou uma área menor |

## Relacionados

- [Um lugar real na Unity, passo a passo](../real-place/index.md)
- [Do mapa para a Unity](../tutorials/map-to-unity.md), o vídeo
- [Terreno na Unity](unity-terrain.md)
- [Prédios e ruas de um mapa real](../maps/buildings.md)
