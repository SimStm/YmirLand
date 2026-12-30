# Mundos que carregam por distância

Divida um terreno grande em cenas que carregam em volta do jogador, com as ruas, os prédios e as árvores que ficam em cima delas.

## TL;DR

1. Importe o terreno e depois as ruas e os prédios.
2. Salve a cena e selecione a grade.
3. Escolha **Tools → YmirLand → Stream Terrain Grid**.
4. Aperte **Play** e mova a câmera. Os blocos carregam conforme você chega perto.

## Quando você precisa disto {#when}

Um terreno que cabe na memória não precisa: sem carregar aos poucos, não há nada para esperar. Divida quando a cena demora demais para abrir, quando falta memória, ou quando os prédios de uma cidade inteira são demais para desenhar.

## Dividir a grade {#split}

1. Termine o terreno antes: alturas, texturas, ruas e prédios.
2. Deixe a raiz da grade sem pai, sem rotação e sem escala.
3. Escolha **Tools → YmirLand → Stream Terrain Grid**. O [Terrain Builder](unity-builder.md) tem o mesmo botão, com opções.
4. Deixe as cenas dos blocos na build quando a Unity montar o seu jogo. A ferramenta põe todas na lista para você.

- Cada bloco vira uma cena. O que está em cima dele vai junto, e uma rua vai com o bloco onde está a maior parte dela.
- Uma malha leve com a foto do mapa mostra cada bloco que não está carregado, até o horizonte.
- As ruas do Arcade Road Builder vão junto como peças prontas: veja [Ruas do Arcade Road Builder](#arcade).
- A grade inteira fica em `Source.unity`. Para mudar, escolha **Open Streamed Grid to Edit** e divida de novo.

## Ruas do Arcade Road Builder {#arcade}

Um terreno moldado por esse asset se divide do mesmo jeito, também quando as ruas foram importadas em partes. Os blocos recebem uma cópia das ruas prontas: faixas, calçadas, pontes, objetos de rua, níveis de detalhe e colisores.

- A divisão precisa de uma versão do asset que tenha isso. Uma mais antiga mostra uma mensagem, e nada muda.
- Com um mapa em partes, termine a importação e salve as partes antes. A divisão abre uma depois da outra.
- As ruas são sólidas até 300 m do jogador, como os prédios. Mude em **City Colliders**, no objeto **Arcade Roads** de cada bloco.
- As cópias servem para dirigir. Elas não têm o tráfego do asset nem a luz dos postes, e os semáforos não mudam.
- Para editar as ruas, abra `Source.unity`, ou as partes, e divida de novo. Não ponha as partes na build: os blocos já têm as ruas.
- Lá todas as ruas são uma rede só. Uma rua que cruza a divisa de um bloco é editada como qualquer outra, e a divisão a corta sem fresta nem degrau.
- Divida sempre de novo depois de mudar o chão ou as ruas. Os blocos usam as mesmas alturas de terreno que a `Source.unity`: o chão deles muda na hora, mas as ruas continuam as antigas até lá.

Uma área de 13 × 13 km de Gran Canaria, com 703 ruas, calçadas e objetos de rua, vista da cidade mais densa dela numa build de Windows:

| | Uma cena só | Blocos, **Load Distance** 1000 |
| --- | --- | --- |
| Memória do jogo | 2,3 GB | 1,6 GB |
| Malhas de ruas e horizonte na memória | 685 MB | 340 MB |
| Blocos de terreno na memória | 16 | 3 |

A primeira coluna cresce com o mapa. A segunda depende do que está em volta do jogador.

## Ajustar as distâncias {#settings}

Selecione o objeto com o componente **TerrainStreamer**.

| Campo | O que faz |
| --- | --- |
| **Load Distance** | metros em volta do jogador onde os blocos ficam carregados |
| **Margin** | metros a mais antes de um bloco sair, para ele não ir e voltar na borda |
| **Solid Distance** | metros onde o chão tem colisor |
| **At Once** | blocos que carregam ao mesmo tempo: um é mais suave, mais é mais rápido |
| **Budget** | milissegundos de um quadro para mostrar o que está em cima de um bloco novo |
| **Recentre Distance** | a quantos metros da origem o mundo volta para ela. 0 nunca move |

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
| O jogador cai quando o jogo começa | o chão ainda não tinha carregado | espere `Settled` antes de soltar o jogador |
| Os blocos aparecem tarde em alta velocidade | eles carregam um por um | aumente **Load Distance**, ou **At Once** para 2 |
| Falta um bloco no jogo, mas não no Editor | a cena dele não está na build | acrescente as cenas da pasta ao perfil de build |

## Relacionados

- [Terrain Builder na Unity](unity-builder.md)
- [Ruas, prédios e árvores na Unity](unity-city.md)
- [Regiões grandes](../maps/regions.md)
