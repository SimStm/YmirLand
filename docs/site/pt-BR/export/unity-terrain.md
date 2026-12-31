# Terreno na Unity

Exporte o terreno como Terrains nativos da Unity que se encaixam, já com cores, colisores e vizinhos.

## TL;DR

1. Em **Propriedades → Saída**, ponha **Blocos Unity** em **2 × 2** ou mais e aperte `Ctrl+E`.
2. Extraia o ZIP inteiro em uma pasta que não vai mudar de lugar.
3. Na Unity, [instale o pacote](#install), pelo GitHub ou pela exportação.
4. Escolha **Tools → YmirLand → Import Terrain Grid** e abra `unity/terrain.json`.
5. Salve a cena. O terreno deve aparecer com as cores.

É preciso a Unity 6 (6000.0) ou mais nova. Uma grade grande diz quanto vai demorar antes de começar, e a barra mostra a etapa e o tempo que falta.

## Instale o pacote {#install}

Instale uma vez por projeto, de um destes dois jeitos.

**Do GitHub**, sem guardar arquivo nenhum:

1. Instale o [Git](https://git-scm.com/downloads) e reinicie a Unity.
2. Abra **Window → Package Manager**, clique em **+** e escolha **Install package from git URL**.
3. Cole este endereço e clique em **Install**:

```text
https://github.com/SimStm/YmirLand.git?path=/engine/unity
```

Para ficar em uma versão, ponha a tag dela no fim, como `#v1.2.0`. Para atualizar, instale de novo pelo mesmo endereço.

**Da exportação**, sem internet: escolha **Install package from disk** e aponte `unity/Package/package.json`. Deixe essa pasta onde está.

O pacote se chama `br.dev.sims.ymirland.importer`. Até a 1.1.0 era `com.simsdev.ymirland`: remova esse antes de instalar o novo. As suas cenas continuam funcionando.

Tudo o que ele cria vai para `Assets/SIMSDEV/YmirLand`, uma pasta para cada importação.

## Conectar vários Terrains na Unity {#unity-grid}

Um terreno grande funciona melhor na Unity como uma grade de blocos.

1. Selecione uma altura ou uma superfície.
2. Na aba **Terreno**, ponha a resolução em 513 e a largura em 2000 m.
3. Na aba **Saída**, ponha **Blocos Unity** em **4 × 4** e use a área inteira.
4. Aperte `Ctrl+E` e extraia o ZIP. Você tem 16 blocos de 500 m.
5. Na Unity, escolha **Tools → YmirLand → Import Terrain Grid** e abra `unity/terrain.json`.
6. Salve a cena.

![Configuração de blocos para Unity](/images/ui/unityTiles.webp)

![Grade conectada após reabrir a cena na Unity](/images/ui/unityGrid.webp)

- Mova a raiz para mover todos os blocos juntos. Mantenha a escala dela em 1.
- **Reconnect Terrains**, no componente **TerrainGrid**, liga os blocos de novo.
- Cada bloco tem um colisor e uma camada com a cor.
- Importar de novo cria outra grade e outra pasta. Desfazer remove os objetos da cena e mantém os arquivos.
- Mais blocos dividem o mesmo detalhe. Eles não acrescentam nenhum.

![Mesmos blocos afastados para inspeção](/images/ui/unitySplit.webp)

Nesta imagem os blocos foram afastados à mão. Vizinhos têm as mesmas alturas e cores na borda.

## Refinar a grade da Unity {#refinement}

1. Ponha a resolução em 513 e **Blocos Unity** em **4 × 4**.
2. Ponha **Amostras por bloco** em 1025. A grade inteira passa a ter 4097 amostras por lado, uma a cada 0,49 m em um terreno de 2000 m.
3. Deixe **Detalhe procedural** em 0 para manter as alturas medidas, só mais suaves. Use 0 para lugares reais.
4. Para um terreno inventado, experimente 42. Ele acrescenta cristas pequenas nas encostas.
5. Exporte e importe como na seção acima.

![Resolução e detalhe procedural por bloco](/images/ui/refinedTiles.webp)

![4097 amostras distribuídas por 16 Terrains na Unity](/images/ui/refinedUnity.webp)

- **Detalhe procedural** aparece quando os blocos têm pelo menos o dobro das amostras do terreno.
- A mesma semente dá o mesmo detalhe.
- Só os blocos da Unity ficam mais finos. Os outros arquivos do ZIP mantêm a resolução do projeto.
- A maior grade tem 65.537 amostras por lado. Teste uma pequena antes: a Unity precisa de memória para todos os blocos. Uma grade de 16.385 por lado, em 4 × 4 blocos de 4097, levou 49 segundos para importar e 655 MB no projeto.
- Um lugar real maior que um bairro vem com o detalhe próprio dele: veja [Regiões grandes](../maps/regions.md).

## Conectar regiões exportadas separadamente {#world}

Faça um mundo maior que um terreno exportando células que se encaixam.

1. Selecione **Cristas** ou **Ruído**.
2. Na aba **Terreno**, ligue **Grade de mundo**.
3. Digite a coluna, a linha e a largura em metros. Aperte **Enter** depois de cada uma.
4. Exporte com **Blocos Unity** em **2 × 2**.
5. Clique na seta para a direita para ir uma coluna a leste.
6. Exporte de novo, sem mudar nenhum outro ajuste.
7. Na Unity, importe o `unity/terrain.json` de cada célula. Elas começam uma em cima da outra.
8. Na Hierarchy, selecione as raízes. Clique por último na que deve ficar parada.
9. Escolha **Tools → YmirLand → Join Selected World Cells**.
10. Salve a cena.

![Coordenadas de mundo no editor](/images/ui/world.webp)

![Três regiões com 12 Terrains na Unity](/images/ui/worldUnity.webp)

- Para acrescentar uma célula depois, selecione também as raízes que já estão unidas.
- O pacote confere se as bordas combinam antes de mover qualquer coisa. Se um filtro ou uma erosão mudou as bordas, exporte o terreno inteiro como uma grade só.
- Uma linha ao sul é o Z negativo na Unity.
- Células unidas não carregam por distância. Para isso, use uma grade só e [divida em cenas](unity-streaming.md).

Para um lugar real, use [Mapa real](../guide/first-map.md): estas colunas e linhas não são coordenadas da Terra.

## Texturas de solo vistas de perto {#ground}

A foto do terreno fica boa de longe e borrada debaixo dos pés do jogador. O pacote pode pôr no lugar dela texturas que se repetem, com normal map, e escolhe onde vai cada uma.

![O mesmo lugar com a foto e com texturas de solo](/images/ui/groundUnity.webp)

1. Selecione a raiz da grade na Hierarchy.
2. Escolha **Tools → YmirLand → Ground Textures → Landscape** para natureza, ou **Town** para cidade.
3. Olhe o terreno de perto. Não gostou? Escolha **Back to the Picture**.
4. Importe ruas, prédios e árvores depois deste passo, não antes.

| Opção | O que ela pinta |
| --- | --- |
| **Landscape** | grama, grama seca, terra, pedras soltas e neve pela cor da foto; rocha onde o chão passa de uns 40° |
| **Town** | concreto, e grama onde a foto é verde |

- O shader **Ymir/Terrain** esconde a repetição das texturas, projeta de lado nos paredões e deixa as pedras aparecerem onde duas camadas se encontram. Funciona em URP, HDRP e no pipeline Built-in da Unity 6. Em URP ou HDRP anterior à 17, as texturas usam o shader de terreno do pipeline, e a repetição aparece.
- O resultado é um terreno comum da Unity: pinte por cima com a ferramenta **Paint Texture**. O material é o `Ground.mat`, na pasta do terreno.
- Um terreno que você pintou com camadas suas não é alterado.
- O HDRP desenha no máximo oito camadas. Esta ferramenta usa até seis.
- Pedras e rocha podem ter profundidade real: ligue o [relevo](unity-surfaces.md#terrain) no material.

Para escolher você mesmo a textura de cada tipo de chão, use o [Terrain Builder](unity-builder.md#textures).

Em um script de editor: `Ground.Dress(grid, Ground.Kind.Landscape)` e `Ground.Restore(grid)`, em `YmirLand.Editor`.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| **Tools → YmirLand** não aparece | o pacote não está instalado, ou o projeto tem erro de compilação | [instale](#install) e confira o Console |
| "Invalid YmirLand terrain.json" ou "needs a newer version" | a exportação é mais nova que o pacote instalado | instale o pacote dessa exportação, `unity/Package/package.json`, ou atualize o do GitHub |
| Linhas entre os blocos | os blocos perderam os vizinhos | clique em **Reconnect Terrains** na grade |
| "The roads already shaped and painted this terrain" | as texturas de solo vêm antes das ruas | desfaça ou apague as ruas, escolha as texturas e importe as ruas de novo |
| "Missing texture in the package", ou falta o shader **Ymir/Terrain** | as exportações do YmirLand 1.0.0 deixaram os shaders e as texturas de solo fora do pacote | instale o pacote de uma exportação mais nova ou da página de releases |
| "GUID conflicts", ou a mesma classe duas vezes | o pacote antigo, `com.simsdev.ymirland`, continua instalado | remova ele no Package Manager |
| "No git executable was found" | falta o Git, ou a Unity estava aberta quando você instalou | instale o Git e reinicie a Unity e o Unity Hub |
| O pacote sumiu | a pasta extraída foi movida ou apagada | mantenha em um lugar fixo fora de `Assets` |

## Relacionados

- [Um lugar real na Unity, passo a passo](../real-place/index.md)
- [Terrain Builder: alturas, texturas e conferência](unity-builder.md)
- [Esconder o encontro entre malhas na Unity](unity-blending.md)
- [Ruas, prédios e árvores na Unity](unity-city.md)
- [Terrenos grandes e a placa de vídeo](../terrain/large-terrains.md)
- [Rocha: paredões com saliência](../terrain/rock.md#cliff)
