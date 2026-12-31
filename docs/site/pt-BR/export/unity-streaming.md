# Mundos que carregam por distância

Divida um terreno grande em blocos que carregam em volta do jogador, com as ruas, os prédios e as árvores que ficam em cima deles.

## TL;DR

1. Salve a cena e escolha **Tools → YmirLand → Terrain Builder**.
2. Em **Import**, clique em **Choose Export…** e escolha `unity/terrain.json`.
3. Escolha as ruas, os prédios e as árvores.
4. Em **When it ends**, escolha **Split into Tiles**.
5. Clique em **Import World**.
6. Aperte **Play** e mova a câmera. Os blocos carregam conforme você chega perto.

## Quando você precisa disto {#when}

Um terreno que cabe na memória não precisa: em uma cena só, não há nada para esperar. Divida quando a cena demora demais para abrir, quando falta memória, ou quando os prédios de uma cidade inteira são demais para desenhar.

Dividir não é o fim do trabalho. Você pode abrir o mundo de novo, inteiro ou só alguns blocos: veja [Editar um mundo dividido](unity-edit-tiles.md).

## Um terreno muito grande com muitas ruas {#large}

Esta ordem gasta pouca memória e deixa você editar uma área pequena depois.

1. Salve uma cena vazia. Os blocos vão para uma pasta ao lado dela.
2. Em **Import**, escolha a exportação. Para mudar as alturas à mão antes, escolha **None** nas ruas, nos prédios e nas árvores, importe e volte aqui.
3. Em **Roads**, escolha **Simple**. Com o Arcade Road Builder no projeto, escolha ele e ligue **In Parts**.
4. Em **Buildings**, escolha **Simple**. **Modular** é para um bairro, não para uma região inteira.
5. Em **When it ends**, escolha **Split into Tiles** e clique em **Import World**.
6. Com **In Parts**, a janela **Import Map** abre. Clique em **Import Roads** nela. Quando terminar, volte e clique em **Import What Is Missing**.
7. Em **World**, ajuste até onde cada grupo [aparece](#groups).

- Uma rede única de ruas só abre inteira. Ruas em partes abrem junto com os blocos onde estão.
- Alturas, emendas e texturas por regras trabalham no chão inteiro. Faça isso antes de dividir, ou abra o mundo inteiro para usar.
- A partir de 50.000 trechos, as ruas simples são juntadas e ficam sem splines para editar.

Medido com 4 × 4 km em volta de Sintra, em 16 blocos, com 2.710 ruas do Arcade Road Builder em 4 partes e 4.101 prédios simples:

| Etapa | Tempo |
| --- | --- |
| Terreno | 4 s |
| Ruas, em 4 partes | 25 s |
| Prédios e divisão | 29 s |
| Abrir 6 blocos para editar | 3 s |
| Atualizar os 7 blocos que uma mudança alcançou | 28 s |

O tamanho do mundo pesa pouco quando você abre poucos blocos: em um mundo inventado de 256 blocos com 25.600 objetos, 4 blocos abriram em menos de um segundo.

## Dividir um terreno que já está na cena {#split}

1. Termine o terreno antes: alturas, texturas, ruas e prédios.
2. Deixe a raiz da grade sem pai, sem rotação e sem escala.
3. No **Terrain Builder**, abra **Tiles** e clique em **Split World into Tiles**. O mesmo comando está em **Tools → YmirLand**.
4. Deixe as cenas dos blocos na build quando a Unity montar o seu jogo. A ferramenta põe todas na lista para você.

| Campo | O que faz |
| --- | --- |
| **Load Distance** | metros em volta do jogador onde os blocos ficam carregados. 0 escolhe pelo tamanho dos blocos |
| **Far Detail** | quadrados em um lado da malha leve de cada bloco. 0 escolhe pela quantidade de blocos |
| **Keep Splines** | mantém no jogo também as splines das ruas simples |

- Cada bloco vira uma cena. O que está em cima dele vai junto, e uma rua vai com o bloco onde está a maior parte dela.
- Uma malha leve com a foto do mapa mostra cada bloco que não está carregado, até o horizonte.
- As ruas do Arcade Road Builder vão junto como peças prontas: veja [Ruas do Arcade Road Builder](#arcade).
- Os seus objetos também vão, quando estão dentro do terreno: veja [Os seus objetos](unity-edit-tiles.md#objects).

## Ruas do Arcade Road Builder {#arcade}

Um terreno moldado por esse asset se divide do mesmo jeito, também quando as ruas foram importadas em partes. Os blocos recebem uma cópia das ruas prontas: faixas, calçadas, pontes, objetos de rua, níveis de detalhe e colisores.

- A divisão precisa de uma versão do asset que tenha isso. Uma mais antiga mostra uma mensagem, e nada muda.
- Com um mapa em partes, termine a importação e salve as partes antes. A divisão abre uma depois da outra.
- As ruas são sólidas até 300 m do jogador, como os prédios. Mude em **City Colliders**, no objeto **Arcade Roads** de cada bloco.
- As cópias servem para dirigir. Elas não têm o tráfego do asset nem a luz dos postes, e os semáforos não mudam.
- Não ponha as partes na build: os blocos já têm as ruas.
- Uma rua que cruza a divisa de um bloco é cortada sem fresta nem degrau.

Uma área de 13 × 13 km de Gran Canaria, com 703 ruas, calçadas e objetos de rua, vista da cidade mais densa dela numa build de Windows:

| | Uma cena só | Blocos, **Load Distance** 1000 |
| --- | --- | --- |
| Memória do jogo | 2,3 GB | 1,6 GB |
| Malhas de ruas e horizonte na memória | 685 MB | 340 MB |
| Blocos de terreno na memória | 16 | 3 |

A primeira coluna cresce com o mapa. A segunda depende do que está em volta do jogador.

## Mostrar cada grupo até a sua distância {#groups}

Uma casa importa de mais longe que uma pedra. Em **World**, embaixo de **Shown up to**, cada pasta do mundo tem uma distância em metros.

![Distâncias dos grupos, no Terrain Builder](/images/ui/unityWorldDistances.webp)

| Grupo | Um bom começo |
| --- | --- |
| Ruas | 0 |
| Prédios | 3000 |
| Árvores | 1000 |
| Pedras e objetos pequenos | 200 |

- 0 mostra o grupo até onde os blocos carregam. Nenhum grupo aparece mais longe que **Load Distance**.
- Uma pasta dentro de outra usa a distância da pasta de fora, até você dar uma só dela.
- Vale na hora, sem atualizar os blocos.
- Por script, também com o jogo rodando: `streamer.SetDistance("YmirLand City", 800)`, por exemplo para uma opção de qualidade.

## Ajustar o carregamento {#settings}

Selecione o objeto com o componente **TerrainStreamer**.

| Campo | O que faz |
| --- | --- |
| **Load Distance** | metros em volta do jogador onde os blocos ficam carregados |
| **Margin** | metros a mais antes de um bloco sair, para ele não ir e voltar na borda |
| **Solid Distance** | metros onde o chão tem colisor |
| **At Once** | blocos que carregam ao mesmo tempo: um é mais suave, mais é mais rápido |
| **Budget** | milissegundos de um quadro para mostrar o que está em cima de um bloco novo |
| **Recentre Distance** | a quantos metros da origem o mundo volta para ela. 0 nunca move |
| **Groups** | até onde cada grupo aparece, igual ao Terrain Builder |

O componente segue a câmera principal e todo objeto com um **PhysicsFocus**. Um servidor sem câmera usa só o segundo.

## Longe da origem {#origin}

Os números perdem precisão longe da origem: depois de uns 10 km, rodas e sombras começam a tremer. Ponha **Recentre Distance** em 5000 e o mundo volta para baixo do jogador quando ele chega tão longe. Um terreno com mais de 60 km já começa com 5000.

- Tudo nas cenas carregadas se move junto. Para mover os seus objetos por conta própria, desligue **Move Everything** e escute `TerrainStreamer.WorldMoved`.
- `Fixed(position)` dá o lugar no mundo como se ele nunca tivesse se movido: use para salvar o jogo e entre computadores.
- Static batching e oclusão pré-calculada não funcionam com um mundo que se move.

## Solução de problemas

| O que você vê | Por quê | Solução |
| --- | --- | --- |
| "Splitting roads of Arcade Road Builder into tiles needs a newer version" | o asset do projeto não sabe entregar as ruas em peças | atualize o asset, ou importe as ruas como ruas simples |
| "Save the scene first" | os blocos vão para uma pasta ao lado da cena | salve a cena e tente de novo |
| O jogador cai quando o jogo começa | o chão ainda não tinha carregado | espere `Settled` antes de soltar o jogador |
| Os blocos aparecem tarde em alta velocidade | eles carregam um por um | aumente **Load Distance**, ou **At Once** para 2 |
| Não há distâncias em **World** | uma versão anterior fez os blocos | clique em **Update Tiles** uma vez |
| Falta um bloco no jogo, mas não no Editor | a cena dele não está na build | acrescente as cenas da pasta ao perfil de build |

## Relacionados

- [Um lugar real na Unity, passo a passo](../real-place/index.md)
- [Editar um mundo dividido](unity-edit-tiles.md)
- [Terrain Builder na Unity](unity-builder.md)
- [Ruas, prédios e árvores na Unity](unity-city.md)
- [Regiões grandes](../maps/regions.md)
